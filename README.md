# Astrology Poster Generator

Generate printable astrology-themed posters from birth date, time, and location data.

## Initial stack

- Python
- Skyfield
- Hipparcos star catalog
- Matplotlib or SVG-based rendering

## Planned flow

1. Collect birth date, time, and location
2. Convert location to latitude and longitude
3. Convert local time to UTC
4. Compute sky positions for that moment
5. Filter visible stars and project them into a circular map
6. Render poster variants in SVG, PNG, and PDF

## Usage

```bash
astrology-poster \
  --birth-date 1993-05-14 \
  --birth-time 23:00 \
  --timezone America/New_York \
  --latitude 43.4516 \
  --longitude -80.4925 \
  --location-label "London, Ontario" \
  --output poster.svg
```

You can change `--output` to `.png` or `.pdf`, and use `--size pocket`, `--size letter`,
`--size poster`, or `--size 18x24`.
