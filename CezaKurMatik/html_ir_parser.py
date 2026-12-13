#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""HTML to intermediate rich-text representation parser."""

import re
from dataclasses import dataclass
from html.parser import HTMLParser


@dataclass
class TokenStyle:
    font_size: int = 12
    bold: bool = False
    italic: bool = False
    underline: bool = False
    foreground: int | None = None


@dataclass
class StyledToken:
    text: str
    style: TokenStyle


@dataclass
class ParagraphLayout:
    align_code: str = "3"
    left_indent: float = 3.0
    numbered: bool = False
    list_level: int = 1
    list_id: int = 1


@dataclass
class ParagraphUnit:
    layout: ParagraphLayout
    tokens: list[StyledToken]


def _style_key(style: TokenStyle) -> tuple:
    return (style.font_size, style.bold, style.italic, style.underline, style.foreground)


def _parse_css(style_text: str) -> dict[str, str]:
    result = {}
    if not style_text:
        return result
    for item in style_text.split(";"):
        if ":" not in item:
            continue
        key, value = item.split(":", 1)
        result[key.strip().lower()] = value.strip()
    return result


def _parse_color_to_signed_argb(raw: str | None) -> int | None:
    if not raw:
        return None
    value = raw.strip().lower()

    hex_match = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", value)
    if hex_match:
        hex_value = hex_match.group(1)
        if len(hex_value) == 3:
            hex_value = "".join(ch * 2 for ch in hex_value)
        rgb = int(hex_value, 16)
        argb = (255 << 24) | rgb
        return argb - (1 << 32) if argb >= (1 << 31) else argb

    rgb_match = re.fullmatch(r"rgba?\((\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*[0-9.]+)?\)", value)
    if rgb_match:
        r = max(0, min(255, int(rgb_match.group(1))))
        g = max(0, min(255, int(rgb_match.group(2))))
        b = max(0, min(255, int(rgb_match.group(3))))
        argb = (255 << 24) | (r << 16) | (g << 8) | b
        return argb - (1 << 32) if argb >= (1 << 31) else argb

    return None


def _parse_font_size_pt(raw: str | None) -> int | None:
    if not raw:
        return None
    m = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*(pt|px)?\s*", raw.lower())
    if not m:
        return None
    number = float(m.group(1))
    if number <= 0:
        return None
    unit = m.group(2) or "px"
    if unit == "pt":
        return max(1, round(number))
    return max(1, round(number * 0.75))


def _align_to_code(raw: str | None) -> str:
    if not raw:
        return "3"
    value = raw.strip().lower()
    if value == "center":
        return "1"
    if value == "right":
        return "2"
    if value in {"justify", "both"}:
        return "3"
    return "3"


def _is_block_tag(tag: str) -> bool:
    return tag in {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "li"}


class MiniRichTextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[ParagraphUnit] = []
        self.current: ParagraphUnit | None = None
        self.style_stack: list[TokenStyle] = [TokenStyle()]
        self.inline_depth: list[str] = []
        self.list_stack: list[dict] = []
        self._ignored_tag_depth = 0

    def _current_style(self) -> TokenStyle:
        return self.style_stack[-1]

    def _push_style(self, tag: str, attrs: dict[str, str]) -> None:
        base = self._current_style()
        css = _parse_css(attrs.get("style", ""))
        next_style = TokenStyle(
            font_size=base.font_size,
            bold=base.bold,
            italic=base.italic,
            underline=base.underline,
            foreground=base.foreground,
        )

        if tag in {"b", "strong"}:
            next_style.bold = True
        if tag in {"i", "em"}:
            next_style.italic = True
        if tag == "u":
            next_style.underline = True

        fw = css.get("font-weight", "").lower()
        if fw == "bold":
            next_style.bold = True
        elif fw.isdigit() and int(fw) >= 600:
            next_style.bold = True

        fs = css.get("font-style", "").lower()
        if fs in {"italic", "oblique"}:
            next_style.italic = True

        td = css.get("text-decoration", "").lower()
        if "underline" in td:
            next_style.underline = True

        color = _parse_color_to_signed_argb(css.get("color") or attrs.get("color"))
        if color is not None:
            next_style.foreground = color

        font_size = _parse_font_size_pt(css.get("font-size"))
        if font_size is not None:
            next_style.font_size = font_size

        self.style_stack.append(next_style)
        self.inline_depth.append(tag)

    def _pop_style(self, tag: str) -> None:
        if self.inline_depth and self.inline_depth[-1] == tag:
            self.inline_depth.pop()
            if len(self.style_stack) > 1:
                self.style_stack.pop()

    def _start_paragraph(self, layout: ParagraphLayout | None = None) -> None:
        if self.current is not None:
            self._finish_paragraph()
        self.current = ParagraphUnit(layout=layout or ParagraphLayout(), tokens=[])

    def _finish_paragraph(self) -> None:
        if self.current is None:
            return
        if not self.current.tokens:
            self.current.tokens.append(StyledToken(text="", style=TokenStyle()))

        merged: list[StyledToken] = []
        for token in self.current.tokens:
            if not token.text:
                continue
            if merged and _style_key(merged[-1].style) == _style_key(token.style):
                merged[-1].text += token.text
            else:
                merged.append(token)

        self.current.tokens = merged if merged else [StyledToken(text="", style=TokenStyle())]
        self.paragraphs.append(self.current)
        self.current = None

    def _append_text(self, text: str) -> None:
        if text is None or text == "":
            return
        if self.current is None:
            self._start_paragraph()
        self.current.tokens.append(StyledToken(text=text, style=self._current_style()))

    def _layout_for_tag(self, tag: str, attrs: dict[str, str]) -> ParagraphLayout:
        css = _parse_css(attrs.get("style", ""))
        align = _align_to_code(css.get("text-align") or attrs.get("align"))

        indent = 3.0
        margin_left = css.get("margin-left") or css.get("padding-left")
        if margin_left:
            size = _parse_font_size_pt(margin_left)
            if size is not None:
                indent = max(3.0, float(size))

        if tag == "li" and self.list_stack:
            info = self.list_stack[-1]
            numbered = bool(info.get("ordered", False))
            level = int(info.get("level", 1))
            indent = max(25.0 if numbered else 3.0, indent)
            return ParagraphLayout(
                align_code=align,
                left_indent=indent,
                numbered=numbered,
                list_level=max(1, level),
                list_id=1,
            )

        return ParagraphLayout(align_code=align, left_indent=max(3.0, indent))

    def handle_starttag(self, tag: str, attrs_list):
        attrs = {k.lower(): (v or "") for k, v in attrs_list}
        tag = tag.lower()

        if tag in {"style", "script", "head", "title"}:
            self._ignored_tag_depth += 1
            return

        if tag in {"ol", "ul"}:
            self.list_stack.append({"ordered": tag == "ol", "level": len(self.list_stack) + 1})
            return

        if tag == "br":
            self._append_text("\n")
            return

        if _is_block_tag(tag):
            self._start_paragraph(self._layout_for_tag(tag, attrs))

        self._push_style(tag, attrs)

    def handle_endtag(self, tag: str):
        tag = tag.lower()

        if tag in {"style", "script", "head", "title"}:
            if self._ignored_tag_depth > 0:
                self._ignored_tag_depth -= 1
            return

        self._pop_style(tag)

        if tag in {"ol", "ul"}:
            if self.list_stack:
                self.list_stack.pop()
            return

        if _is_block_tag(tag):
            self._finish_paragraph()

    def handle_data(self, data: str):
        if self._ignored_tag_depth > 0:
            return
        self._append_text(data)

    def close(self):
        super().close()
        if self.current is not None:
            self._finish_paragraph()


def parse_html_to_paragraph_units(html_content: str) -> list[ParagraphUnit]:
    parser = MiniRichTextParser()
    parser.feed(html_content or "")
    parser.close()
    if not parser.paragraphs:
        return [ParagraphUnit(layout=ParagraphLayout(), tokens=[StyledToken(text="", style=TokenStyle())])]
    return parser.paragraphs
