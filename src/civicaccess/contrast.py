"""WCAG 2.2 relative luminance and contrast ratio calculations."""

from __future__ import annotations

import re

HEX_COLOR_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def parse_hex_color(value: str) -> tuple[int, int, int]:
    """Parses #RGB or #RRGGBB into an (R, G, B) 0-255 tuple."""
    match = HEX_COLOR_RE.match(value.strip())
    if not match:
        raise ValueError(f"Unsupported hex color: {value!r}")
    raw = match.group(1)
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


def _linearize_channel(channel_8bit: int) -> float:
    srgb = channel_8bit / 255.0
    if srgb <= 0.04045:
        return srgb / 12.92
    return ((srgb + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    """Computes WCAG 2.2 relative luminance in [0.0, 1.0]."""
    r, g, b = (_linearize_channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Computes WCAG 2.2 contrast ratio between foreground and background hex colors."""
    l1 = relative_luminance(parse_hex_color(fg_hex))
    l2 = relative_luminance(parse_hex_color(bg_hex))
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def meets_wcag_aa(fg_hex: str, bg_hex: str, *, large_text: bool = False) -> tuple[bool, float]:
    """Checks WCAG 2.2 AA threshold (4.5:1 normal text, 3.0:1 large text)."""
    ratio = contrast_ratio(fg_hex, bg_hex)
    threshold = 3.0 if large_text else 4.5
    return ratio >= threshold, ratio


def meets_wcag_aaa(fg_hex: str, bg_hex: str, *, large_text: bool = False) -> tuple[bool, float]:
    """Checks WCAG 2.2 AAA threshold (7.0:1 normal text, 4.5:1 large text)."""
    ratio = contrast_ratio(fg_hex, bg_hex)
    threshold = 4.5 if large_text else 7.0
    return ratio >= threshold, ratio
