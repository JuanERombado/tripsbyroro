from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

from .models import Location, Pair, ProblemBundle, SolveConfig, ROOT
from .normalize import canonicalize_location_name, candidate_lookup_keys, normalize_location_name, read_alias_map
from .pair_rules import build_pair_lookup

ENCODINGS = ("utf-8-sig", "utf-8", "cp1252", "latin-1")


def _read_text(path: Path) -> str:
    last_error: Exception | None = None
    for encoding in ENCODINGS:
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    return path.read_text(encoding="utf-8")


def read_tsv_rows(path: Path) -> list[dict[str, str]]:
    text = _read_text(path)
    rows: list[dict[str, str]] = []
    reader = csv.DictReader(text.splitlines(), delimiter="\t")
    for row in reader:
        rows.append({(k or "").strip(): (v or "").strip() for k, v in row.items()})
    return rows


def load_json(path: Path) -> Any:
    return json.loads(_read_text(path))


def load_config(path: Path) -> SolveConfig:
    raw = load_json(path)
    extends = raw.pop("extends", None)
    if extends:
        base_path = (path.parent / extends).resolve()
        base = load_config(base_path).to_dict()
        base.update(raw)
        raw = base
    return SolveConfig.from_mapping(raw)


def load_geocode_lookup(cache_path: Path, aliases: dict[str, str]) -> dict[str, dict[str, Any]]:
    cache = load_json(cache_path) if cache_path.exists() else {}
    lookup: dict[str, dict[str, Any]] = {}
    for raw_key, payload in cache.items():
        for key in candidate_lookup_keys(raw_key, aliases):
            lookup[key] = payload
        display_name = str(payload.get("display_name", "")).strip()
        if display_name:
            for key in candidate_lookup_keys(display_name, aliases):
                lookup.setdefault(key, payload)
    return lookup


def load_overrides(path: Path, aliases: dict[str, str]) -> dict[str, tuple[float, float, str]]:
    if not path.exists():
        return {}
    overrides: dict[str, tuple[float, float, str]] = {}
    for row in read_tsv_rows(path):
        name_norm = canonicalize_location_name(row.get("name_norm", ""), aliases)
        lat = row.get("lat", "")
        lon = row.get("lon", "")
        if not name_norm or not lat or not lon:
            continue
        overrides[name_norm] = (float(lat), float(lon), row.get("source", "override"))
    return overrides


def resolve_coordinates(name: str, aliases: dict[str, str], overrides: dict[str, tuple[float, float, str]], geocode_lookup: dict[str, dict[str, Any]]) -> tuple[float | None, float | None, str | None]:
    for key in candidate_lookup_keys(name, aliases):
        norm_key = canonicalize_location_name(key, aliases)
        if norm_key in overrides:
            lat, lon, source = overrides[norm_key]
            return lat, lon, source
        payload = geocode_lookup.get(key) or geocode_lookup.get(norm_key)
        if payload:
            return float(payload["lat"]), float(payload["lon"]), str(payload.get("display_name") or key)
    return None, None, None


def ensure_symbol_map(path: Path, aliases: dict[str, str]) -> dict[str, str]:
    if not path.exists() or path.stat().st_size == 0:
        rows = read_tsv_rows(ROOT / "memory-bank/parsed/stage1-delfinadap-51.tsv")
        lines = ["name_norm\tsymbol_key\tsource"]
        for row in rows:
            name_norm = canonicalize_location_name(row.get("location", ""), aliases)
            if name_norm:
                lines.append(f"{name_norm}\t\tauto_blank")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    mapping: dict[str, str] = {}
    for row in read_tsv_rows(path):
        name_norm = canonicalize_location_name(row.get("name_norm", ""), aliases)
        symbol = row.get("symbol_key", "").strip().upper()
        if name_norm:
            mapping[name_norm] = symbol[:1] if symbol else ""
    return mapping


def _collect_registry_entries(aliases: dict[str, str], overrides: dict[str, tuple[float, float, str]], geocode_lookup: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    entries: dict[str, dict[str, Any]] = {}

    def add(name: str, source_family: str, mode: str | None = None) -> None:
        name_norm = canonicalize_location_name(name, aliases)
        if not name_norm:
            return
        lat, lon, cache_key = resolve_coordinates(name, aliases, overrides, geocode_lookup)
        entry = entries.setdefault(
            name_norm,
            {
                "name_norm": name_norm,
                "example_name": name,
                "source_families": set(),
                "modes": set(),
                "lat": lat,
                "lon": lon,
                "cache_key": cache_key or "",
                "status": "resolved" if lat is not None and lon is not None else "missing",
            },
        )
        entry["source_families"].add(source_family)
        if mode:
            entry["modes"].add(mode)
        if entry["lat"] is None and lat is not None:
            entry["lat"] = lat
            entry["lon"] = lon
            entry["cache_key"] = cache_key or ""
            entry["status"] = "resolved"

    for row in read_tsv_rows(ROOT / "memory-bank/parsed/stage1-delfinadap-51.tsv"):
        add(row.get("location", ""), "stage1_delfinadap_51")
    for row in read_tsv_rows(ROOT / "memory-bank/parsed/stage1-huntthebeast-locations.tsv"):
        add(row.get("location", ""), "stage1_huntthebeast")
    for row in read_tsv_rows(ROOT / "memory-bank/parsed/stage2-delfinadap-locations.tsv"):
        add(row.get("location_strong", ""), "stage2_delfinadap_40", row.get("mode", ""))
    for row in read_tsv_rows(ROOT / "memory-bank/analysis/stage1-answer-pairs.tsv"):
        add(row.get("left_location_raw", ""), "stage1_pairs")
        add(row.get("right_location_raw", ""), "stage1_pairs")
    return entries


def ensure_location_registry(path: Path, aliases: dict[str, str], overrides: dict[str, tuple[float, float, str]], geocode_lookup: dict[str, dict[str, Any]]) -> None:
    entries = _collect_registry_entries(aliases, overrides, geocode_lookup)
    header = "name_norm\texample_name\tsource_families\tmodes\tlat\tlon\tcache_key\tstatus"
    lines = [header]
    for name_norm in sorted(entries):
        entry = entries[name_norm]
        lines.append(
            "\t".join(
                [
                    entry["name_norm"],
                    str(entry["example_name"]),
                    ",".join(sorted(entry["source_families"])),
                    ",".join(sorted(entry["modes"])),
                    "" if entry["lat"] is None else f"{float(entry['lat']):.8f}",
                    "" if entry["lon"] is None else f"{float(entry['lon']):.8f}",
                    str(entry["cache_key"]),
                    str(entry["status"]),
                ]
            )
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_stage1_locations(config: SolveConfig, aliases: dict[str, str], symbol_map: dict[str, str], overrides: dict[str, tuple[float, float, str]], geocode_lookup: dict[str, dict[str, Any]]) -> tuple[dict[str, Location], list[str]]:
    locations: dict[str, Location] = {}
    missing: list[str] = []

    if config.node_universe == "stage1_huntthebeast":
        rows = read_tsv_rows(ROOT / "memory-bank/parsed/stage1-huntthebeast-locations.tsv")
        for row in rows:
            name_raw = row.get("location", "")
            name_norm = canonicalize_location_name(name_raw, aliases)
            lat, lon, _ = resolve_coordinates(name_raw, aliases, overrides, geocode_lookup)
            if lat is None or lon is None:
                missing.append(name_norm)
                continue
            location_id = f"S1H::{row.get('id', name_norm)}::{name_norm}"
            locations[location_id] = Location(location_id, name_raw, name_norm, "stage1_huntthebeast", None, lat, lon, symbol_map.get(name_norm) or None)
    elif config.node_universe == "combined_stage1":
        first, missing_first = load_stage1_locations(SolveConfig.from_mapping({**config.to_dict(), "node_universe": "stage1_delfinadap_51"}), aliases, symbol_map, overrides, geocode_lookup)
        second, missing_second = load_stage1_locations(SolveConfig.from_mapping({**config.to_dict(), "node_universe": "stage1_huntthebeast"}), aliases, symbol_map, overrides, geocode_lookup)
        locations.update(first)
        locations.update(second)
        missing.extend(missing_first)
        missing.extend(missing_second)
    else:
        rows = read_tsv_rows(ROOT / "memory-bank/parsed/stage1-delfinadap-51.tsv")
        for row in rows:
            name_raw = row.get("location", "")
            name_norm = canonicalize_location_name(name_raw, aliases)
            lat, lon, _ = resolve_coordinates(name_raw, aliases, overrides, geocode_lookup)
            if lat is None or lon is None:
                missing.append(name_norm)
                continue
            location_id = f"S1D::{row.get('index', name_norm)}::{name_norm}"
            locations[location_id] = Location(location_id, name_raw, name_norm, "stage1_delfinadap_51", None, lat, lon, symbol_map.get(name_norm) or None)
    return locations, sorted(set(missing))


def load_stage2_locations(aliases: dict[str, str], overrides: dict[str, tuple[float, float, str]], geocode_lookup: dict[str, dict[str, Any]]) -> tuple[dict[str, Location], list[str]]:
    rows = read_tsv_rows(ROOT / "memory-bank/parsed/stage2-delfinadap-locations.tsv")
    locations: dict[str, Location] = {}
    missing: list[str] = []
    for index, row in enumerate(rows, start=1):
        name_raw = row.get("location_strong", "")
        name_norm = canonicalize_location_name(name_raw, aliases)
        lat, lon, _ = resolve_coordinates(name_raw, aliases, overrides, geocode_lookup)
        if lat is None or lon is None:
            missing.append(name_norm)
            continue
        mode = row.get("mode", "").strip().lower() or None
        location_id = f"S2::{index:02d}::{name_norm}"
        locations[location_id] = Location(location_id, name_raw, name_norm, "stage2_delfinadap_40", mode, lat, lon, None)
    return locations, sorted(set(missing))


def load_pairs(stage1_locations: dict[str, Location], aliases: dict[str, str]) -> list[Pair]:
    name_to_ids: defaultdict[str, list[str]] = defaultdict(list)
    for location_id, location in stage1_locations.items():
        name_to_ids[location.name_norm].append(location_id)
    pairs: list[Pair] = []
    for row in read_tsv_rows(ROOT / "memory-bank/analysis/stage1-answer-pairs.tsv"):
        left_norm = canonicalize_location_name(row.get("left_location_norm", row.get("left_location_raw", "")), aliases)
        right_norm = canonicalize_location_name(row.get("right_location_norm", row.get("right_location_raw", "")), aliases)
        left_id = name_to_ids[left_norm][0] if left_norm in name_to_ids else None
        right_id = name_to_ids[right_norm][0] if right_norm in name_to_ids else None
        pairs.append(
            Pair(
                pair_id=row.get("pair_id", ""),
                left_id=left_id,
                right_id=right_id,
                left_name_norm=left_norm or None,
                right_name_norm=right_norm or None,
                pair_kind=row.get("pair_kind", "unknown") or "unknown",
            )
        )
    return pairs


def load_problem(config: SolveConfig) -> ProblemBundle:
    aliases_path = ROOT / "data/solver/location_aliases.tsv"
    overrides_path = ROOT / "data/solver/location_overrides.tsv"
    symbol_map_path = ROOT / "data/solver/stage1_symbol_map.tsv"
    registry_path = ROOT / "data/solver/location_registry.tsv"
    geocode_path = ROOT / "memory-bank/analysis/geocode_cache_nominatim.json"

    aliases = read_alias_map(aliases_path)
    geocode_lookup = load_geocode_lookup(geocode_path, aliases)
    overrides = load_overrides(overrides_path, aliases)
    symbol_map = ensure_symbol_map(symbol_map_path, aliases)
    ensure_location_registry(registry_path, aliases, overrides, geocode_lookup)

    stage1_locations, stage1_missing = load_stage1_locations(config, aliases, symbol_map, overrides, geocode_lookup)
    stage2_locations, stage2_missing = load_stage2_locations(aliases, overrides, geocode_lookup)
    pairs = load_pairs(stage1_locations, aliases) if config.pair_source == "stage1_answer_pairs" else []
    pair_lookup = build_pair_lookup(pairs)

    metadata = {
        "root": str(ROOT),
        "registry_path": str(registry_path),
        "symbol_map_path": str(symbol_map_path),
        "stage1_count": len(stage1_locations),
        "stage2_count": len(stage2_locations),
        "pair_count": len(pairs),
        "stage2_mode_counts": _count_by_mode(stage2_locations.values()),
    }
    missing = tuple(sorted(set(stage1_missing + stage2_missing)))
    return ProblemBundle(config, stage1_locations, stage2_locations, pairs, pair_lookup, missing, metadata)


def _count_by_mode(locations: Iterable[Location]) -> dict[str, int]:
    counts: defaultdict[str, int] = defaultdict(int)
    for location in locations:
        counts[location.mode or "unknown"] += 1
    return dict(sorted(counts.items()))
