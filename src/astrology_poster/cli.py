from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .chart import PosterSpec, parse_size, render_poster


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an astrology sky poster.")
    parser.add_argument("--birth-date", required=True, help="Birth date in YYYY-MM-DD format")
    parser.add_argument("--birth-time", required=True, help="Birth time in HH:MM or HH:MM:SS")
    parser.add_argument("--timezone", required=True, help="IANA timezone, e.g. America/New_York")
    parser.add_argument("--latitude", type=float, required=True, help="Latitude in decimal degrees")
    parser.add_argument("--longitude", type=float, required=True, help="Longitude in decimal degrees")
    parser.add_argument("--location-label", default="Unknown location", help="Display label for the poster")
    parser.add_argument("--title", default="Astrology Poster", help="Poster title")
    parser.add_argument("--subtitle", default="", help="Optional subtitle")
    parser.add_argument("--output", required=True, help="Output path ending in .svg, .png, or .pdf")
    parser.add_argument("--size", default="poster", help="Preset size or WxH in inches, e.g. 18x24")
    parser.add_argument("--max-stars", type=int, default=250, help="Maximum visible stars to draw")
    parser.add_argument("--magnitude-limit", type=float, default=7.0, help="Star magnitude limit")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    birth_date = datetime.fromisoformat(args.birth_date)
    birth_time = datetime.strptime(args.birth_time, "%H:%M").time() if len(args.birth_time) == 5 else datetime.strptime(args.birth_time, "%H:%M:%S").time()
    birth_dt = datetime.combine(birth_date.date(), birth_time, tzinfo=ZoneInfo(args.timezone))

    spec = PosterSpec(
        birth_datetime=birth_dt,
        latitude=args.latitude,
        longitude=args.longitude,
        location_label=args.location_label,
        title=args.title,
        subtitle=args.subtitle,
        size=parse_size(args.size),
        output_path=Path(args.output),
        max_stars=args.max_stars,
        star_magnitude_limit=args.magnitude_limit,
    )
    render_poster(spec)
    return 0
