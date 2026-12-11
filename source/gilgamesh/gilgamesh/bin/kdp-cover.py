#!/usr/bin/env python3
"""Build the Gilgamesh paperback wrap from a no-bleed interior PDF."""

import argparse
from decimal import Decimal
import os
from pathlib import Path
import re
import subprocess
import tempfile


PROJECT = Path(__file__).resolve().parent.parent
BLEED = Decimal("0.125")
TRIM_BOX = (Decimal(0), Decimal(0), Decimal(504), Decimal(720))
# https://kdp.amazon.com/en_US/help/topic/G201953020
PAPER_THICKNESS = {
    "white": Decimal("0.002252"),
    "cream": Decimal("0.0025"),
    "standard-color": Decimal("0.002252"),
    "premium-color": Decimal("0.002347"),
}
# 7 x 10 paperback limits: https://kdp.amazon.com/en_US/help/topic/G201857950
PAGE_RANGES = {
    "white": (24, 828),
    "cream": (24, 776),
    "standard-color": (72, 600),
    "premium-color": (24, 828),
}


def inspect_pdf(path, require_trim=False):
    info = subprocess.check_output(
        ["pdfinfo", "-f", "1", "-l", "999999", "-box", path],
        text=True, env={**os.environ, "LC_ALL": "C"},
    )
    sizes = re.findall(r"^Page\s+\d+\s+size:\s+(\S+) x (\S+) pts", info, re.M)
    rotations = re.findall(r"^Page\s+\d+\s+rot:\s+(\d+)", info, re.M)
    if not sizes or len(set(sizes)) != 1 or rotations != ["0"] * len(sizes):
        raise ValueError(f"{path} must have uniformly sized, unrotated pages")
    if require_trim:
        boxes = re.findall(
            r"^Page\s+\d+\s+(?:MediaBox|CropBox):\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)", info, re.M,
        )
        if len(boxes) != 2 * len(sizes) or any(tuple(map(Decimal, box)) != TRIM_BOX for box in boxes):
            raise ValueError(f"{path} must have 7 x 10 inch no-bleed MediaBox and CropBox on every page")
    width, height = map(Decimal, sizes[0])
    return len(sizes), width / 72, height / 72


def write_dimensions(out, pages, width, height, paper):
    printed_pages = pages + pages % 2
    minimum, maximum = PAGE_RANGES[paper]
    if not minimum <= printed_pages <= maximum:
        raise ValueError(f"{paper} 7 x 10 paperback requires {minimum} to {maximum} pages, got {printed_pages}")
    spine = printed_pages * PAPER_THICKNESS[paper]
    sheet_width = 2 * (width + BLEED) + spine
    sheet_height = height + 2 * BLEED
    spine_type = max(Decimal(0), spine - 2 * Decimal("0.0625"))
    spine_logo_width = min(spine_type * Decimal("0.85"), Decimal("0.46875"))
    dimensions = {
        "CoverSheetWidth": sheet_width,
        "CoverSheetHeight": sheet_height,
        "CoverBleed": BLEED,
        "CoverPanelWidth": width,
        "CoverFrontLeft": BLEED + width + spine,
        "CoverSpineCenterX": BLEED + width + spine / 2,
        "CoverSpineTextWidth": spine_type,
        "CoverSpineLogoWidth": spine_logo_width,
        "CoverSpineLogoHeight": spine_logo_width * 64 / 50,
    }
    definitions = [rf"\def\{name}{{{value:.8f}in}}" for name, value in dimensions.items()]
    definitions += [
        rf"\def\CoverPanelWidthNumber{{{width:.8f}}}",
        rf"\def\CoverTrimHeight{{{height:.8f}}}",
        rf"\def\CoverBaselineNumber{{{BLEED}}}",
        rf"\def\CoverShowSpine{{{int(printed_pages >= 79)}}}",
    ]
    out.write_text("\n".join(definitions) + "\n", encoding="ascii")
    return printed_pages, spine, sheet_width, sheet_height


def render_cover(interior, output, paper, latex):
    pages, width, height = inspect_pdf(interior, require_trim=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".gilgamesh-cover-", dir=output.parent) as directory:
        work = Path(directory)
        dimensions = work / "dimensions.tex"
        printed_pages, spine, sheet_width, sheet_height = write_dimensions(
            dimensions, pages, width, height, paper,
        )
        log = work / "latex-console.log"
        # TikZ's page anchors are available on the second TeX pass.
        for _ in range(2):
            with log.open("w") as console:
                result = subprocess.run(
                    [latex, "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
                     "-jobname=cover", f"-output-directory={work}",
                     rf"\def\CoverDimensionsFile{{{dimensions}}}\input{{../bin/shared/wrap.tex}}"],
                    cwd=PROJECT, stdout=console, stderr=subprocess.STDOUT,
                )
            if result.returncode:
                raise ValueError(log.read_text())

        outlined = work / "outlined.pdf"
        subprocess.run(
            ["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
             "-dNoOutputFonts", "-dAutoRotatePages=/None", "-sColorConversionStrategy=LeaveColorUnchanged",
             f"-sOutputFile={outlined}", work / "cover.pdf"],
            check=True,
        )
        count, actual_width, actual_height = inspect_pdf(outlined)
        tolerance = Decimal("0.0002")
        if (count != 1 or abs(actual_width - sheet_width) > tolerance
                or abs(actual_height - sheet_height) > tolerance):
            raise ValueError("the cover PDF changed page count or dimensions")
        for command in (["pdffonts", outlined], ["pdfimages", "-list", outlined]):
            if subprocess.check_output(command, text=True).splitlines()[2:]:
                raise ValueError("the cover PDF contains fonts or raster images")
        subprocess.run(["qpdf", "--check", outlined], check=True, stdout=subprocess.DEVNULL)
        outlined.replace(output)

    print(f"Built {output}: {width:g} x {height:g} in trim, {printed_pages} print pages, {spine:g} in spine ({paper}).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("interior", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--paper", choices=PAPER_THICKNESS, default="premium-color")
    parser.add_argument("--latex", default="lualatex")
    args = parser.parse_args()
    try:
        interior = args.interior.resolve(strict=True)
        output = args.output.resolve()
        if interior == output:
            raise ValueError("choose a cover path separate from the interior")
        render_cover(interior, output, args.paper, args.latex)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"kdp-cover: {error}\n")


if __name__ == "__main__":
    main()
