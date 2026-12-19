#!/usr/bin/env python3
"""Validate Realistic-mode kart, track and surface manifests.

This dependency-free validator is intentionally strict. Actual kart and track
IDs are populated only after auditing the pinned official asset archive.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
from typing import Iterable

KART_COUNT = 42
TRACK_COUNT = 8
CONDITIONS = ("normal", "wet", "rainy")
SURFACES = ("asphalt", "concrete", "dirt", "gravel", "grass", "neutral")
PHYSICS_RANGES = {
    "mass": (0.1, 5000.0),
    "center-of-mass-y": (-10.0, 10.0),
    "suspension-stiffness": (0.001, 10000.0),
    "suspension-damping": (0.0, 10000.0),
    "suspension-travel": (0.001, 10.0),
    "torque": (0.001, 1000000.0),
    "redline-rpm": (1.0, 1000000.0),
    "brake-balance": (0.0, 1.0),
    "tire-grip": (0.001, 10.0),
    "front-torque-split": (0.0, 1.0),
}
VALID_ID = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def _parse_xml(path: Path, errors: list[str]) -> ET.Element | None:
    try:
        return ET.parse(path).getroot()
    except ET.ParseError as exc:
        errors.append(f"{path.name}: invalid XML: {exc}")
    except OSError as exc:
        errors.append(f"{path.name}: cannot read file: {exc}")
    return None


def _check_root(root: ET.Element, expected: str, path: Path, errors: list[str]) -> bool:
    if root.tag != expected:
        errors.append(f"{path.name}: expected root <{expected}>, got <{root.tag}>")
        return False
    if root.get("version") != "1":
        errors.append(f"{path.name}: expected version=\"1\"")
        return False
    return True


def _check_id(value: str | None, kind: str, context: str, errors: list[str]) -> bool:
    if not value:
        errors.append(f"{context}: missing {kind} id")
        return False
    if not VALID_ID.fullmatch(value):
        errors.append(f"{context}: invalid {kind} id {value!r}; use lowercase letters, digits, '-' or '_'")
        return False
    return True


def _check_asset_path(raw: str | None, asset_root: Path, context: str, errors: list[str]) -> None:
    if not raw:
        errors.append(f"{context}: missing asset path")
        return
    path = PurePosixPath(raw)
    if path.is_absolute() or ".." in path.parts or "\\" in raw or not path.parts:
        errors.append(f"{context}: unsafe asset path {raw!r}")
        return
    full_path = (asset_root / Path(*path.parts)).resolve()
    try:
        full_path.relative_to(asset_root.resolve())
    except ValueError:
        errors.append(f"{context}: unsafe asset path {raw!r}")
        return
    if not full_path.exists():
        errors.append(f"{context}: asset path does not exist: {raw}")


def _number(raw: str | None, name: str, context: str,
            bounds: tuple[float, float], errors: list[str]) -> float | None:
    if raw is None:
        errors.append(f"{context}: missing required physics attribute '{name}'")
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        errors.append(f"{context}: physics attribute '{name}' must be numeric")
        return None
    if not math.isfinite(value) or not bounds[0] <= value <= bounds[1]:
        errors.append(f"{context}: physics attribute '{name}' must be between {bounds[0]} and {bounds[1]}")
        return None
    return value


def _validate_karts(path: Path, asset_root: Path, errors: list[str]) -> None:
    root = _parse_xml(path, errors)
    if root is None or not _check_root(root, "realistic-karts", path, errors):
        return
    rows = root.findall("kart")
    if len(rows) != KART_COUNT:
        errors.append(f"kart_profiles.xml: expected exactly {KART_COUNT} kart entries, found {len(rows)}")

    seen: set[str] = set()
    for index, kart in enumerate(rows, 1):
        kart_id = kart.get("id")
        context = f"kart entry {index} ({kart_id or 'no id'})"
        if _check_id(kart_id, "kart", context, errors):
            if kart_id in seen:
                errors.append(f"{context}: duplicate kart id '{kart_id}'")
            seen.add(kart_id)
        if not kart.get("class"):
            errors.append(f"{context}: missing class")
        _check_asset_path(kart.get("asset"), asset_root, context, errors)

        physics = kart.find("physics")
        if physics is None:
            errors.append(f"{context}: missing <physics> element")
            continue
        values = {}
        for attr, bounds in PHYSICS_RANGES.items():
            value = _number(physics.get(attr), attr, context, bounds, errors)
            if value is not None:
                values[attr] = value
        drivetrain = physics.get("drivetrain")
        if drivetrain not in {"fwd", "rwd", "4wd"}:
            errors.append(f"{context}: drivetrain must be one of fwd, rwd or 4wd")
        split = values.get("front-torque-split")
        if drivetrain == "fwd" and split is not None and abs(split - 1.0) > 1e-6:
            errors.append(f"{context}: fwd drivetrain requires front-torque-split=1.0")
        if drivetrain == "rwd" and split is not None and abs(split) > 1e-6:
            errors.append(f"{context}: rwd drivetrain requires front-torque-split=0.0")


def _validate_tracks(path: Path, asset_root: Path, errors: list[str]) -> None:
    root = _parse_xml(path, errors)
    if root is None or not _check_root(root, "realistic-tracks", path, errors):
        return
    rows = root.findall("track")
    if len(rows) != TRACK_COUNT:
        errors.append(f"track_profiles.xml: expected exactly {TRACK_COUNT} track entries, found {len(rows)}")

    seen: set[str] = set()
    for index, track in enumerate(rows, 1):
        track_id = track.get("id")
        context = f"track entry {index} ({track_id or 'no id'})"
        if _check_id(track_id, "track", context, errors):
            if track_id in seen:
                errors.append(f"{context}: duplicate track id '{track_id}'")
            seen.add(track_id)
        _check_asset_path(track.get("asset"), asset_root, context, errors)

        by_id: dict[str, ET.Element] = {}
        for condition in track.findall("condition"):
            condition_id = condition.get("id")
            if not condition_id:
                errors.append(f"{context}: condition missing id")
            elif condition_id in by_id:
                errors.append(f"{context}: duplicate condition '{condition_id}'")
            else:
                by_id[condition_id] = condition
        for condition_id in CONDITIONS:
            if condition_id not in by_id:
                errors.append(f"{context}: missing condition '{condition_id}'")

        normal = by_id.get("normal")
        if normal is not None:
            wetness = _number(normal.get("wetness"), "wetness", f"{context} normal", (0.0, 1.0), errors)
            if wetness is not None and wetness != 0.0:
                errors.append(f"{context}: normal condition must have wetness=0")
            if normal.get("active-rain") != "false":
                errors.append(f"{context}: normal condition must have active-rain=\"false\"")

        wet = by_id.get("wet")
        if wet is not None:
            wetness = _number(wet.get("wetness"), "wetness", f"{context} wet", (0.001, 1.0), errors)
            if wetness is not None and wetness <= 0.0:
                errors.append(f"{context}: wet condition must have wetness above zero")
            if wet.get("active-rain") != "false":
                errors.append(f"{context}: wet condition must have active-rain=\"false\"")

        rainy = by_id.get("rainy")
        if rainy is not None:
            _number(rainy.get("wetness"), "wetness", f"{context} rainy", (0.0, 1.0), errors)
            if rainy.get("active-rain") != "true":
                errors.append(f"{context}: rainy condition must have active-rain=\"true\"")
            _number(rainy.get("wetness-rate"), "wetness-rate", f"{context} rainy", (0.000001, 1.0), errors)


def _validate_surfaces(path: Path, errors: list[str]) -> None:
    root = _parse_xml(path, errors)
    if root is None or not _check_root(root, "surface-profiles", path, errors):
        return
    seen: set[str] = set()
    for index, surface in enumerate(root.findall("surface"), 1):
        surface_id = surface.get("id")
        context = f"surface entry {index} ({surface_id or 'no id'})"
        if _check_id(surface_id, "surface", context, errors):
            if surface_id in seen:
                errors.append(f"{context}: duplicate surface id '{surface_id}'")
            seen.add(surface_id)
        _number(surface.get("grip"), "grip", context, (0.001, 10.0), errors)
    for required in SURFACES:
        if required not in seen:
            errors.append(f"surface_profiles.xml: missing required surface '{required}'")


def validate_content(data_dir: Path, asset_root: Path, allow_missing: bool = False) -> list[str]:
    """Return validation errors; an empty list means all manifests are valid."""
    data_dir = Path(data_dir)
    asset_root = Path(asset_root)
    names = ("kart_profiles.xml", "track_profiles.xml", "surface_profiles.xml")
    paths = [data_dir / name for name in names]
    present = [path.is_file() for path in paths]
    if not any(present) and allow_missing:
        return []

    errors: list[str] = []
    if not asset_root.is_dir():
        errors.append(f"asset root does not exist or is not a directory: {asset_root}")
    for path, exists in zip(paths, present):
        if not exists:
            errors.append(f"missing required manifest: {path}")
    if errors:
        return errors
    _validate_karts(paths[0], asset_root, errors)
    _validate_tracks(paths[1], asset_root, errors)
    _validate_surfaces(paths[2], errors)
    return errors


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True,
                        help="Directory containing the Realistic-mode XML manifests")
    parser.add_argument("--asset-root", type=Path, required=True,
                        help="Extracted asset root containing karts/ and tracks/")
    parser.add_argument("--allow-missing", action="store_true",
                        help="Allow all manifests to be absent during the baseline build; partial manifests still fail")
    args = parser.parse_args(argv)

    errors = validate_content(args.data_dir, args.asset_root, allow_missing=args.allow_missing)
    if errors:
        print("Realistic content validation failed:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    manifests_present = all((args.data_dir / name).is_file() for name in (
        "kart_profiles.xml", "track_profiles.xml", "surface_profiles.xml"
    ))
    if not manifests_present:
        print("Realistic content manifests not present yet; baseline build may continue.")
    else:
        print("Realistic content validated: 42 kart profiles, 8 tracks, 24 track-condition combinations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
