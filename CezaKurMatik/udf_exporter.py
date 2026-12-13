#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
UDF export helper.

Notes on authorship and interoperability:
- This implementation is written from scratch for this project.
- UDF field names and XML attributes are compatibility requirements of the
  target format, not copied expressive code.
"""

import os
import re
import tempfile
import shutil
import zipfile
from datetime import datetime
from xml.etree import ElementTree as ET

from html_ir_parser import ParagraphUnit, StyledToken, TokenStyle, parse_html_to_paragraph_units
from udf_schema import (
    UDF_DEFAULT_NUMBER_TYPE,
    UDF_PAGE_FORMAT,
    UDF_RESOLVER_NAME,
    UDF_STYLE_BODY,
    UDF_STYLE_DEFAULT,
    UDF_TEMPLATE_VERSION,
)


TEMP_UDF_DIR_NAME = "CezaKurMatikTemp"
UDF_DEFAULT_TAB_SET = "35.0:0:0"


def get_udf_temp_dir() -> str:
    temp_dir = os.path.join(tempfile.gettempdir(), TEMP_UDF_DIR_NAME)
    os.makedirs(temp_dir, exist_ok=True)
    return temp_dir


def cleanup_udf_temp_dir() -> None:
    temp_dir = os.path.join(tempfile.gettempdir(), TEMP_UDF_DIR_NAME)
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir, ignore_errors=True)


def _safe_cdata(text: str) -> str:
    return text.replace("]]>", "]]]]><![CDATA[>")


def _normalize_filename(stem: str) -> str:
    sanitized = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in (stem or ""))
    sanitized = sanitized.strip("_")
    return sanitized or "hukum"


def _serialize_units_for_udf(units: list[ParagraphUnit]) -> tuple[str, list[dict]]:
    merged_text = ""
    serialized_paragraphs: list[dict] = []

    for unit in units:
        chunks = []
        if not unit.tokens:
            continue

        for idx, token in enumerate(unit.tokens):
            piece = token.text or ""
            if idx == len(unit.tokens) - 1 and not piece.endswith("\n"):
                piece += "\n"

            start = len(merged_text)
            merged_text += piece

            chunks.append(
                {
                    "start": start,
                    "length": len(piece),
                    "size": token.style.font_size,
                    "bold": token.style.bold,
                    "italic": token.style.italic,
                    "underline": token.style.underline,
                    "foreground": token.style.foreground,
                }
            )

        serialized_paragraphs.append({"layout": unit.layout, "chunks": chunks})

    return merged_text, serialized_paragraphs


def _split_units_on_newlines(units: list[ParagraphUnit]) -> list[ParagraphUnit]:
    new_units: list[ParagraphUnit] = []
    for unit in units:
        if not unit.tokens:
            continue
        current: list[StyledToken] = []
        for token in unit.tokens:
            text = token.text or ""
            if "\n" not in text:
                current.append(token)
                continue
            parts = text.split("\n")
            for idx, part in enumerate(parts):
                if part:
                    current.append(StyledToken(text=part, style=token.style))
                if idx < len(parts) - 1:
                    if current:
                        new_units.append(ParagraphUnit(layout=unit.layout, tokens=current))
                    current = []
        if current:
            new_units.append(ParagraphUnit(layout=unit.layout, tokens=current))
    # Boş/boşluk satırları çıkar
    filtered: list[ParagraphUnit] = []
    for unit in new_units:
        plain = "".join((t.text or "") for t in unit.tokens)
        if plain.strip():
            filtered.append(unit)
    return filtered


def _tabify_units(units: list[ParagraphUnit]) -> list[ParagraphUnit]:
    number_re = re.compile(r"^(\s*)(\d+[\.\)](?:\s*[A-Za-z]\))?|[A-Za-z]\))(\s*)")
    for idx, unit in enumerate(units):
        if not unit.tokens:
            continue
        plain_text = "".join((t.text or "") for t in unit.tokens).strip()
        # Başlık satırında (örn. HÜKÜM) tab istenmiyor.
        if idx == 0 and plain_text.upper() in {"HÜKÜM", "HUKUM"}:
            continue
        first_style = unit.tokens[0].style if unit.tokens else TokenStyle()
        tab_style = TokenStyle(
            font_size=first_style.font_size,
            bold=False,
            italic=False,
            underline=False,
            foreground=None,
        )
        new_tokens: list[StyledToken] = [StyledToken(text="\t", style=tab_style)]

        # Bold numaralandırma (1., 2), a), b) vb.)
        first_done = False
        for token in unit.tokens:
            text = token.text or ""
            if not text:
                continue
            if not first_done:
                text = text.lstrip()
                if not text:
                    continue
                m = number_re.match(text)
                if m:
                    _lead, prefix, trail = m.groups()
                    rest = text[m.end():]
                    bold_style = TokenStyle(
                        font_size=token.style.font_size,
                        bold=True,
                        italic=token.style.italic,
                        underline=token.style.underline,
                        foreground=token.style.foreground,
                    )
                    new_tokens.append(StyledToken(text=prefix, style=bold_style))
                    if trail:
                        new_tokens.append(StyledToken(text=trail, style=token.style))
                    if rest:
                        new_tokens.append(StyledToken(text=rest, style=token.style))
                    first_done = True
                    continue
                first_done = True
            new_tokens.append(StyledToken(text=text, style=token.style))

        unit.tokens = new_tokens
    return units


def build_udf_content_from_html(html_content: str, tabify: bool = False) -> str:
    paragraph_units = parse_html_to_paragraph_units(html_content)
    if tabify:
        paragraph_units = _split_units_on_newlines(paragraph_units)
        paragraph_units = _tabify_units(paragraph_units)
    text_body, serialized = _serialize_units_for_udf(paragraph_units)

    root = ET.Element("template", {"format_id": UDF_TEMPLATE_VERSION})

    content = ET.SubElement(root, "content")
    content.text = f"<![CDATA[{_safe_cdata(text_body)}]]>"

    props = ET.SubElement(root, "properties")
    ET.SubElement(props, "pageFormat", dict(UDF_PAGE_FORMAT))

    elements = ET.SubElement(root, "elements", {"resolver": UDF_RESOLVER_NAME})
    for item in serialized:
        layout = item["layout"]
        paragraph_attrs = {
            "Alignment": layout.align_code,
            "LeftIndent": "0.0" if tabify else f"{layout.left_indent:.1f}",
        }
        if tabify:
            paragraph_attrs["TabSet"] = UDF_DEFAULT_TAB_SET
        if layout.numbered:
            paragraph_attrs.update(
                {
                    "Numbered": "true",
                    "NumberType": UDF_DEFAULT_NUMBER_TYPE,
                    "ListLevel": str(layout.list_level),
                    "ListId": str(layout.list_id),
                }
            )

        para = ET.SubElement(elements, "paragraph", paragraph_attrs)
        for c in item["chunks"]:
            attrs = {
                "size": str(c["size"]),
                "startOffset": str(c["start"]),
                "length": str(c["length"]),
            }
            if c["bold"]:
                attrs["bold"] = "true"
            if c["italic"]:
                attrs["italic"] = "true"
            if c["underline"]:
                attrs["underline"] = "true"
            if isinstance(c["foreground"], int):
                attrs["foreground"] = str(c["foreground"])
            ET.SubElement(para, "content", attrs)

    styles = ET.SubElement(root, "styles")
    ET.SubElement(styles, "style", dict(UDF_STYLE_DEFAULT))
    ET.SubElement(styles, "style", dict(UDF_STYLE_BODY))

    xml_raw = ET.tostring(root, encoding="utf-8", method="xml").decode("utf-8")
    xml_raw = xml_raw.replace("&lt;![CDATA[", "<![CDATA[").replace("]]&gt;", "]]>")
    return '<?xml version="1.0" encoding="UTF-8" ?>\n' + xml_raw + "\n"


def export_html_to_temp_udf(html_content: str, base_name: str = "hukum", tabify: bool = False) -> str:
    content_xml = build_udf_content_from_html(html_content, tabify=tabify)

    file_stem = _normalize_filename(base_name)
    file_name = f"{file_stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.udf"
    output_path = os.path.join(get_udf_temp_dir(), file_name)

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("content.xml", content_xml.encode("utf-8"))

    return output_path
