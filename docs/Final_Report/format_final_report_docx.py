#!/usr/bin/env python3
"""Apply the final-report Word styles to a Pandoc-generated DOCX."""

from __future__ import annotations

import argparse
import shutil
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"
ET.register_namespace("w", W_NS)
ET.register_namespace(
    "r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
)


def child(parent: ET.Element, tag: str) -> ET.Element:
    element = parent.find(f"{W}{tag}")
    if element is None:
        element = ET.SubElement(parent, f"{W}{tag}")
    return element


def set_font(run_properties: ET.Element, size: int | None = None) -> None:
    fonts = child(run_properties, "rFonts")
    for attr in list(fonts.attrib):
        if attr.endswith("Theme"):
            del fonts.attrib[attr]
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(f"{W}{attr}", "Arial")

    if size is not None:
        child(run_properties, "sz").set(f"{W}val", str(size))
        child(run_properties, "szCs").set(f"{W}val", str(size))


def set_body_paragraph(paragraph_properties: ET.Element) -> None:
    spacing = child(paragraph_properties, "spacing")
    spacing.set(f"{W}line", "360")
    spacing.set(f"{W}lineRule", "auto")
    spacing.set(f"{W}after", "0")
    child(paragraph_properties, "jc").set(f"{W}val", "both")


def format_styles(styles_path: Path) -> None:
    tree = ET.parse(styles_path)
    root = tree.getroot()

    defaults = child(root, "docDefaults")
    run_defaults = child(child(defaults, "rPrDefault"), "rPr")
    set_font(run_defaults, 24)
    set_body_paragraph(child(child(defaults, "pPrDefault"), "pPr"))

    body_styles = {"Normal", "BodyText", "FirstParagraph", "Compact"}
    centred_styles = {"Title", "Subtitle", "Author", "Date", "ImageCaption"}

    for style in root.findall(f"{W}style"):
        style_id = style.get(f"{W}styleId", "")
        style_type = style.get(f"{W}type", "")

        run_properties = child(style, "rPr")
        explicit_size = None
        if style_type in {"paragraph", "character"} and not (
            style_id.startswith("Heading") or style_id in centred_styles
        ):
            explicit_size = 24
        set_font(run_properties, explicit_size)

        if style_id in body_styles:
            set_body_paragraph(child(style, "pPr"))
        elif style_id in centred_styles:
            child(child(style, "pPr"), "jc").set(f"{W}val", "center")

    tree.write(styles_path, encoding="UTF-8", xml_declaration=True)


def rebuild_docx(source: Path, destination: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="ardermx-docx-") as temp_dir:
        unpacked = Path(temp_dir) / "unpacked"
        unpacked.mkdir()
        with zipfile.ZipFile(source) as archive:
            archive.extractall(unpacked)

        format_styles(unpacked / "word" / "styles.xml")

        output = Path(temp_dir) / "formatted.docx"
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(unpacked.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(unpacked))
        shutil.copyfile(output, destination)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    rebuild_docx(args.source, args.destination)


if __name__ == "__main__":
    main()
