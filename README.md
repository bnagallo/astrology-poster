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

