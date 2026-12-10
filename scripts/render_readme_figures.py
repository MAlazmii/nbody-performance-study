"""Render the compact README chart and two earlier views of the Apple M1 timings."""

import argparse
import json
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FONT_FOLDER = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
SIZE = (10, 5.4)


def font(size, bold=False):
    face = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_FOLDER / face), size)


def validate(record):
    for variant in ("supplied", "submitted"):
        values = record["seconds"][variant]
        saved_median = record["median_seconds"][variant]
        if len(values) != 5 or any(not 0 < sample <= 16 for sample in values):
            raise ValueError(f"{variant} must have five positive samples on the published scale")
        if median(values) != saved_median:
            raise ValueError(f"{variant} median does not match the recorded samples")


def render_desktop(data, output):
    paper = "#EEF3E9"
    ink = "#35291F"
    muted = "#705843"
    accent = "#A74823"
    grid = "#E1D3C2"
    fig = plt.figure(figsize=SIZE, dpi=100, facecolor=paper)
    fig.text(.062, .884, "N-body solver", size=32, weight="bold", color=ink)
    fig.text(
        .064, .812,
        f"Apple M1  ·  {data['particles']:,} particles  ·  {data['steps_per_sample']} steps",
        size=15, color=muted,
    )
    fig.lines.append(plt.Line2D([.063, .937], [.758, .758], color=grid, linewidth=1.2))

    ax = fig.add_axes((.217, .240, .713, .453), facecolor=paper)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 17.5)
    ax.set_xticks([0, 4, 8, 12, 16])
    ax.set_ylim(-.57, 1.47)
    ax.set_yticks([1, 0], ["Supplied", "Submitted"])
    ax.tick_params(axis="both", length=0, pad=10, labelsize=14, labelcolor=muted)
    ax.spines[:].set_visible(False)
    ax.spines["bottom"].set_visible(True)
    ax.spines["bottom"].set_color(grid)
    ax.grid(axis="x", color=grid)
    ax.set_xlabel("Runtime per sample (s)", size=14, color=muted, labelpad=12)

    for position, variant in [(1, "supplied"), (0, "submitted")]:
        values = data["seconds"][variant]
        middle = data["median_seconds"][variant]
        # Vertical offsets expose overlapping dots without changing their times.
        ax.scatter(values, position + np.linspace(-.09, .09, len(values)), s=58,
                   color=muted, linewidths=.8, edgecolors=paper, zorder=3)
        ax.scatter(middle, position - .26, marker="D", s=71, color=accent, zorder=4)
        ax.annotate(f"{middle:.2f} s median", (middle, position - .26),
                    xytext=(-12 if position else 12, 0), textcoords="offset points",
                    va="center", ha="right" if position else "left", size=15,
                    weight="bold", color=accent)

    fig.text(.064, .066, "Five fresh processes per build  ·  same input and compiler flags",
             size=13, color=muted)
    fig.savefig(output, format="png", dpi=100, metadata={"Software": "Matplotlib"},
                pil_kwargs={"optimize": True})
    plt.close(fig)


def render_mobile(record):
    paper = "#F8F9F4"
    ink = "#202B24"
    muted = "#4A5A50"
    image = Image.new("RGB", (720, 518), paper)
    draw = ImageDraw.Draw(image)
    draw.text((38, 29), "N-body solver", font=font(46, True), fill=ink, anchor="lt")
    subtitle = f"Apple M1 · {record['particles']:,} particles · {record['steps_per_sample']} steps"
    draw.text((40, 92), subtitle, font=font(28), fill=muted, anchor="lt")
    draw.line((40, 139, 680, 139), fill="#CFD7CB", width=2)

    graph_left, graph_right, maximum = 48, 672, 16

    def x(seconds):
        return graph_left + (seconds / maximum) * (graph_right - graph_left)

    for tick in (0, 4, 8, 12, 16):
        draw.line((x(tick), 207, x(tick), 404), fill="#DEE4DA", width=2)
        draw.text((x(tick), 418), str(tick), font=font(27), fill=muted, anchor="mt")

    groups = (
        ("supplied", "Supplied solver", "#895139", 163, 232),
        ("submitted", "Revised solver", "#245C4B", 286, 355),
    )
    for key, label, pigment, label_y, row_y in groups:
        samples = record["seconds"][key]
        middle = record["median_seconds"][key]
        draw.rectangle((38, label_y - 7, 682, label_y + 41), fill=paper)
        draw.text((40, label_y), label, font=font(31, True), fill=ink, anchor="lt")
        draw.text((680, label_y - 2), f"{middle:.2f} s median", font=font(32, True), fill=pigment, anchor="rt")
        draw.line((graph_left, row_y, graph_right, row_y), fill="#CFD7CB", width=2)
        draw.line((x(min(samples)), row_y, x(max(samples)), row_y), fill=pigment, width=4)
        for sample, y_offset in zip(sorted(samples), (-16, -9, 0, 9, 16)):
            cx, cy = x(sample), row_y + y_offset
            draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=pigment, outline=paper, width=1)
        center_x, center_y = x(middle), row_y + 25
        draw.polygon(((center_x, center_y - 8), (center_x + 8, center_y),
                      (center_x, center_y + 8), (center_x - 8, center_y)), fill=pigment)

    draw.text((360, 470), "Runtime per sample (s)", font=font(29), fill=ink, anchor="mt")
    return image


def render_compact(record):
    paper = "#FAFBF7"
    ink = "#202B24"
    muted = "#4A5A50"
    grid = "#DCE2D7"
    image = Image.new("RGB", (768, 590), paper)
    draw = ImageDraw.Draw(image)
    draw.text((39, 28), "Apple M1 runtime", font=font(43, True), fill=ink, anchor="lt")
    context = f"{record['particles']:,} particles · {record['steps_per_sample']} steps · 5 runs per solver"
    draw.text((41, 83), context, font=font(25), fill=muted, anchor="lt")

    left, right, top, bottom, maximum = 232, 714, 153, 464, 16

    def x(seconds):
        return round(left + seconds / maximum * (right - left))

    for tick in range(0, maximum + 1, 4):
        draw.line((x(tick), top, x(tick), bottom), fill=grid, width=2)
        draw.text((x(tick), 487), str(tick), font=font(27), fill=muted, anchor="mt")
    draw.line((left, bottom, right, bottom), fill=grid, width=2)
    for key, label, color, y in (
        ("supplied", "Supplied", "#8D4D33", 221),
        ("submitted", "Revised", "#1F6959", 370),
    ):
        samples = sorted(record["seconds"][key])
        middle = record["median_seconds"][key]
        draw.text((41, y - 23), label, font=font(32, True), fill=ink, anchor="lt")
        draw.text((41, y + 21), f"{middle:.2f} s median", font=font(23), fill=color, anchor="lt")
        draw.line((left, y, right, y), fill=grid, width=2)
        draw.line((x(samples[0]), y, x(samples[-1]), y), fill=color, width=4)
        # Jitter only vertically to preserve the exact linear-scale times.
        for sample, offset in zip(samples, (-34, -17, 0, 17, 34)):
            cx, cy = x(sample), y + offset
            draw.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=color, outline=paper, width=1)
        cx, cy = x(middle), y + 53
        draw.polygon(((cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)), fill=color)

    draw.text(((left + right) // 2, 536), "Runtime per sample (s)", font=font(27), fill=ink, anchor="mt")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path, help="new directory for the three PNG files")
    directory = parser.parse_args().output_directory
    if directory.exists() or directory.is_symlink():
        parser.error("choose an output directory that does not exist")

    record = json.loads((ROOT / "data/local-comparison.json").read_text(encoding="utf-8"))
    validate(record)
    plt.rcParams["font.family"] = "DejaVu Sans"

    # Reserve a fresh directory before opening any output file.
    directory.mkdir(parents=True)
    with (directory / "m1-solver-timings.png").open("xb") as output:
        render_desktop(record, output)
    with (directory / "m1-solver-timings-mobile.png").open("xb") as output:
        render_mobile(record).save(output, format="PNG", optimize=True)
    with (directory / "nbody-readme.png").open("xb") as output:
        render_compact(record).save(output, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
