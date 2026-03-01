from __future__ import annotations

import math

EARTH_RADIUS_KM = 6371.0088


def haversine_km(a_lat: float, a_lon: float, b_lat: float, b_lon: float) -> float:
    lat1 = math.radians(a_lat)
    lon1 = math.radians(a_lon)
    lat2 = math.radians(b_lat)
    lon2 = math.radians(b_lon)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2.0) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def to_unit_vector(lat: float, lon: float) -> tuple[float, float, float]:
    lat_r = math.radians(lat)
    lon_r = math.radians(lon)
    x = math.cos(lat_r) * math.cos(lon_r)
    y = math.cos(lat_r) * math.sin(lon_r)
    z = math.sin(lat_r)
    return (x, y, z)


def dot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(v: tuple[float, float, float]) -> float:
    return math.sqrt(dot(v, v))


def central_angle_rad(a: tuple[float, float], b: tuple[float, float]) -> float:
    av = to_unit_vector(a[0], a[1])
    bv = to_unit_vector(b[0], b[1])
    value = max(-1.0, min(1.0, dot(av, bv)))
    return math.acos(value)


def initial_bearing_rad(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1 = math.radians(a[0])
    lat2 = math.radians(b[0])
    dlon = math.radians(b[1] - a[1])
    y = math.sin(dlon) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    return math.atan2(y, x)


def cross_track_km(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    d13 = central_angle_rad(a, c)
    if d13 == 0.0:
        return 0.0
    theta13 = initial_bearing_rad(a, c)
    theta12 = initial_bearing_rad(a, b)
    xt = math.asin(max(-1.0, min(1.0, math.sin(d13) * math.sin(theta13 - theta12))))
    return abs(xt) * EARTH_RADIUS_KM


def along_track_km(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    d13 = central_angle_rad(a, c)
    if d13 == 0.0:
        return 0.0
    xt = cross_track_km(a, b, c) / EARTH_RADIUS_KM
    denom = math.cos(xt)
    if abs(denom) < 1e-12:
        return float("inf")
    ratio = max(-1.0, min(1.0, math.cos(d13) / denom))
    at = math.acos(ratio)
    theta13 = initial_bearing_rad(a, c)
    theta12 = initial_bearing_rad(a, b)
    sign = 1.0 if math.cos(theta12 - theta13) >= 0 else -1.0
    return sign * at * EARTH_RADIUS_KM


def endpoint_residual_km(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    ab = haversine_km(a[0], a[1], b[0], b[1])
    bc = haversine_km(b[0], b[1], c[0], c[1])
    ac = haversine_km(a[0], a[1], c[0], c[1])
    return abs((ab + bc) - ac)


def is_between_on_segment(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float], tolerance_km: float) -> bool:
    segment_length = haversine_km(a[0], a[1], c[0], c[1])
    along = along_track_km(a, c, b)
    residual = endpoint_residual_km(a, b, c)
    return (-tolerance_km <= along <= segment_length + tolerance_km) and residual <= (tolerance_km * 2.5)


def midpoint_ratio_error(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    left_mid = haversine_km(a[0], a[1], b[0], b[1])
    mid_right = haversine_km(b[0], b[1], c[0], c[1])
    total = left_mid + mid_right
    if total == 0.0:
        return 0.0
    return abs((left_mid / total) - 0.5)
