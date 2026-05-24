import json
import os
from pathlib import Path

from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

BASE = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("OPS_ASSETS_DATA_DIR", str(BASE / "data")))
OUTPUT_DIR = Path(os.environ.get("OPS_ASSETS_OUTPUT_DIR", str(BASE / "output")))


def ensure_output_dir(path: str | os.PathLike | None = None) -> Path:
    out = Path(path) if path else OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    return out


def load_pricing() -> dict:
    with open(DATA_DIR / "pricing.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_risks() -> dict:
    with open(DATA_DIR / "risks.json", "r", encoding="utf-8") as f:
        return json.load(f)


def register_cn_font() -> str:
    font_name = "STSong-Light"
    if font_name not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont(font_name))
    return font_name


def cn_styles():
    font = register_cn_font()
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="CNTitle",
            parent=styles["Title"],
            fontName=font,
            fontSize=20,
            leading=26,
            spaceAfter=16,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CNHeading",
            parent=styles["Heading2"],
            fontName=font,
            fontSize=14,
            leading=18,
            spaceBefore=12,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CNBody",
            parent=styles["BodyText"],
            fontName=font,
            fontSize=10.5,
            leading=16,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CNFootnote",
            parent=styles["BodyText"],
            fontName=font,
            fontSize=8.5,
            leading=12,
            textColor="#666666",
        )
    )
    return styles
