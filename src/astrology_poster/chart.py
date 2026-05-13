from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib.pyplot as plt
from skyfield.api import Star, load, wgs84
from skyfield.data import hipparcos, stellarium


SIZE_PRESETS = {
    "pocket": (4.0, 6.0),
    "letter": (8.5, 11.0),
    "poster": (18.0, 24.0),
    "square": (12.0, 12.0),
}


@dataclass(frozen=True)
class PosterSpec:
    birth_datetime: datetime
    latitude: float
    longitude: float
    location_label: str
    title: str
    subtitle: str
    size: tuple[float, float]
    output_path: Path
    max_stars: int = 250
    star_magnitude_limit: float = 7.0


def parse_size(value: str) -> tuple[float, float]:
    preset = SIZE_PRESETS.get(value.lower())
    if preset:
        return preset

    try:
        width, height = value.lower().split("x", 1)
        return float(width), float(height)
    except ValueError as exc:
        raise ValueError(
            f"Unknown size '{value}'. Use one of {', '.join(SIZE_PRESETS)} or WxH."
        ) from exc


def _load_stars():
    with load.open(hipparcos.URL) as handle:
        stars = hipparcos.load_dataframe(handle)
    return stars.dropna(subset=["ra_degrees", "dec_degrees", "magnitude"])


def _load_constellation_edges():
    url = (
        "https://raw.githubusercontent.com/Stellarium/stellarium/"
        "eb47095a9282cf6b981f6e37fe1ea3a3ae0fd167/"
        "skycultures/modern_st/constellationship.fab"
    )
    with load.open(url) as handle:
        constellations = stellarium.parse_constellations(handle)
    return [edge for _, edges in constellations for edge in edges]


def render_poster(spec: PosterSpec) -> Path:
    ts = load.timescale()
    t = ts.from_datetime(spec.birth_datetime.astimezone(ZoneInfo("UTC")))
    eph = load("de421.bsp")
    earth = eph["earth"]
    observer = earth + wgs84.latlon(
        latitude_degrees=spec.latitude,
        longitude_degrees=spec.longitude,
    )

    stars = _load_stars().sort_values("magnitude")
    stars = stars[stars["magnitude"] <= spec.star_magnitude_limit].head(spec.max_stars)
    star_positions = observer.at(t).observe(Star.from_dataframe(stars))
    alt, az, _ = star_positions.apparent().altaz()

    visible = alt.degrees > 0
    stars = stars.loc[visible].copy()
    stars["altitude"] = alt.degrees[visible]
    stars["azimuth"] = az.degrees[visible]
    stars["theta"] = (360.0 - stars["azimuth"]) % 360.0
    stars["radius"] = 90.0 - stars["altitude"]

    constellation_edges = _load_constellation_edges()
    edge_rows = []
    for hip1, hip2 in constellation_edges:
        if hip1 in stars.index and hip2 in stars.index:
            edge_rows.append(
                (
                    stars.at[hip1, "theta"],
                    stars.at[hip1, "radius"],
                    stars.at[hip2, "theta"],
                    stars.at[hip2, "radius"],
                )
            )

    fig, ax = plt.subplots(
        figsize=spec.size,
        subplot_kw={"projection": "polar"},
        constrained_layout=True,
    )
    fig.patch.set_facecolor("#0b1020")
    ax.set_facecolor("#0b1020")

    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_rlim(90, 0)
    ax.set_rticks([0, 30, 60, 90])
    ax.set_yticklabels(["zenith", "", "", "horizon"])
    ax.set_xticklabels([])
    ax.grid(color="#44506a", alpha=0.35, linewidth=0.8)

    if edge_rows:
        for t1, r1, t2, r2 in edge_rows:
            ax.plot([t1 * 3.141592653589793 / 180.0, t2 * 3.141592653589793 / 180.0], [r1, r2], color="#8da3d9", linewidth=0.6, alpha=0.25)

    ax.plot(
        [i * 3.141592653589793 / 180.0 for i in range(361)],
        [90.0] * 361,
        color="#8ca0c9",
        linewidth=1.3,
        alpha=0.9,
    )

    sizes = (8.0 - stars["magnitude"].clip(0, 8.0)) ** 2
    ax.scatter(
        stars["theta"].to_numpy() * (3.141592653589793 / 180.0),
        stars["radius"].to_numpy(),
        s=sizes.to_numpy(),
        c="#f8fbff",
        alpha=0.95,
        linewidths=0,
    )

    brightest = stars.nsmallest(18, "magnitude")
    for hip, row in brightest.iterrows():
        ax.text(
            row["theta"] * (3.141592653589793 / 180.0),
            row["radius"] + 2.0,
            f"HIP {hip}",
            color="#d8e1ff",
            fontsize=7,
            ha="center",
            va="center",
        )

    observed = spec.birth_datetime.strftime("%Y-%m-%d %H:%M")
    fig.suptitle(spec.title, color="#ffffff", fontsize=18, y=0.98)
    fig.text(0.5, 0.955, spec.subtitle or spec.location_label, color="#c7d0ea", ha="center", fontsize=10)
    fig.text(0.5, 0.035, f"{observed} local time  |  {spec.location_label}", color="#c7d0ea", ha="center", fontsize=9)

    suffix = spec.output_path.suffix.lower()
    if suffix == ".png":
        fig.savefig(spec.output_path, dpi=300, facecolor=fig.get_facecolor(), bbox_inches="tight")
    elif suffix in {".pdf", ".svg"}:
        fig.savefig(spec.output_path, facecolor=fig.get_facecolor(), bbox_inches="tight")
    else:
        raise ValueError("Output file must end in .png, .pdf, or .svg")

    plt.close(fig)
    return spec.output_path
