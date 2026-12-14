"""GPS_and_Maps (light by design): coordinates, distances, one noisy point.

Stdlib only. A synthetic track is generated with a fixed seed (labelled synthetic —
swap in a real .gpx via read_gpx() when you have one). Deliberately NOT advanced:
no projections, routing, or GIS layers. Run: .venv/bin/python GPS_and_Maps/gps_tracks.py
"""
from __future__ import annotations

import math
import random
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent


@dataclass
class Fix:
    lat: float
    lon: float
    t: float  # seconds


def haversine_m(a: Fix, b: Fix) -> float:
    r = 6_371_000
    p1, p2 = math.radians(a.lat), math.radians(b.lat)
    dp = math.radians(b.lat - a.lat)
    dl = math.radians(b.lon - a.lon)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def synthetic_track(n: int = 40, seed: int = 7) -> list[Fix]:
    rng = random.Random(seed)
    lat, lon, pts = 51.5007, -0.1246, []  # start near Westminster, London
    for i in range(n):
        lat += rng.uniform(-0.0004, 0.0009) + 0.0006
        lon += rng.uniform(-0.0006, 0.0006) + 0.0003
        pts.append(Fix(round(lat, 6), round(lon, 6), i * 5))
    print(f"[gps] synthetic track: {len(pts)} fixes, every 5s (labelled synthetic, seed={seed})")
    return pts


def track_distance_m(pts: list[Fix]) -> float:
    return sum(haversine_m(a, b) for a, b in zip(pts, pts[1:]))


def speeds_kmh(pts: list[Fix]) -> list[float]:
    return [haversine_m(a, b) / max(1, b.t - a.t) * 3.6 for a, b in zip(pts, pts[1:])]


def filter_outliers(pts: list[Fix], max_jump_m: float = 300) -> tuple[list[Fix], list[Fix]]:
    """Drop single-point jumps (classic GPS glitch): a fix far from BOTH neighbours."""
    kept, dropped = [pts[0]], []
    for i in range(1, len(pts) - 1):
        if haversine_m(pts[i - 1], pts[i]) > max_jump_m and haversine_m(pts[i], pts[i + 1]) > max_jump_m:
            dropped.append(pts[i])
        else:
            kept.append(pts[i])
    kept.append(pts[-1])
    return kept, dropped


def write_gpx(pts: list[Fix], path: Path) -> None:
    trk = ET.Element("trk"); seg = ET.SubElement(trk, "trkseg")
    for p in pts:
        ET.SubElement(seg, "trkpt", {"lat": str(p.lat), "lon": str(p.lon)})
    ET.ElementTree(ET.Element("gpx", {"version": "1.1"})).write(path)
    # write properly with the tree attached:
    root = ET.Element("gpx", {"version": "1.1"}); root.append(trk)
    ET.ElementTree(root).write(path)
    print(f"[gps] wrote {path}")


def read_gpx(path: Path) -> list[Fix]:
    root = ET.parse(path).getroot()
    pts = []
    for i, pt in enumerate(root.iter("trkpt")):
        pts.append(Fix(float(pt.get("lat")), float(pt.get("lon")), i * 5))
    print(f"[gps] read {len(pts)} fixes from {path}")
    return pts


if __name__ == "__main__":
    pts = synthetic_track()
    print(f"[gps] start=({pts[0].lat},{pts[0].lon}) end=({pts[-1].lat},{pts[-1].lon})")
    print(f"[gps] clean distance={track_distance_m(pts):.0f} m  mean speed={sum(speeds_kmh(pts))/len(speeds_kmh(pts)):.1f} km/h")
    glitched = pts.copy()
    glitched[20] = Fix(pts[20].lat + 0.05, pts[20].lon + 0.05, pts[20].t)  # ~7km jump glitch
    print(f"[gps] with 1 glitch point distance={track_distance_m(glitched):.0f} m  <- ruined total")
    kept, dropped = filter_outliers(glitched)
    print(f"[gps] after filter: distance={track_distance_m(kept):.0f} m dropped={len(dropped)} point(s)")
    write_gpx(pts, HERE / "sample_track.gpx")
    assert len(read_gpx(HERE / "sample_track.gpx")) == len(pts)
    print("[gps] GPX round-trip ok")
