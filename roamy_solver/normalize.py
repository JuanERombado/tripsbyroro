from __future__ import annotations

import re
import unicodedata
from pathlib import Path


def ascii_fold(value: str) -> str:
    return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")


def normalize_location_name(value: str) -> str:
    text = ascii_fold(value or "")
    text = text.upper()
    text = text.replace("'", "")
    text = re.sub(r"[^A-Z0-9]+", "", text)
    return text


def normalize_token_text(value: str) -> str:
    text = ascii_fold(value or "")
    text = text.upper().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def read_alias_map(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return {}
    aliases: dict[str, str] = {}
    for line in lines[1:]:
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        raw_key = normalize_location_name(parts[0])
        norm_value = normalize_location_name(parts[1])
        if raw_key:
            aliases[raw_key] = norm_value
    return aliases


def canonicalize_location_name(value: str, aliases: dict[str, str] | None = None) -> str:
    key = normalize_location_name(value)
    if aliases:
        return aliases.get(key, key)
    return key


def candidate_lookup_keys(value: str, aliases: dict[str, str] | None = None) -> list[str]:
    folded = ascii_fold(value or "")
    base = normalize_location_name(folded)
    candidates = [base]
    if aliases and base in aliases:
        candidates.append(aliases[base])
    display = normalize_token_text(folded)
    candidates.append(display)
    if "," in folded:
        first_segment = normalize_location_name(folded.split(",", 1)[0])
        if first_segment:
            candidates.append(first_segment)
        no_comma = normalize_token_text(folded.replace(",", " "))
        candidates.append(no_comma)
    seen: set[str] = set()
    ordered: list[str] = []
    for item in candidates:
        key = item.strip()
        if key and key not in seen:
            seen.add(key)
            ordered.append(key)
    return ordered
