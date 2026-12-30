#!/usr/bin/env python3
"""Validate this theme add-on without LangPlayer.

Checks the manifest shape core expects, that the package holds colours
and a font only (no code, no icons, no markup), that every colour is a
plain hex value readable against the theme background, and that the
font and its licence are present. Run: python3 test_plugin.py
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TOKENS = {
    "bg", "panel", "panel2", "raised", "border", "cyan", "green", "accent",
    "amber", "red", "text", "muted", "activeRow", "overlayText",
    "overlayMuted", "cueSegment", "cueActive", "hoverWash", "glass",
    "glassStrong", "cinemaPill", "translation", "translationOverlay",
    "tooltipBg", "tooltipText",
}
# Same minimum contrast core applies (see docs/PLUGINS.md in LangPlayer).
MINIMUM = {"muted": 3.5, "accent": 3.0, "translation": 3.0, "cueActive": 3.0,
           "cyan": 2.5, "green": 2.5, "amber": 2.5, "red": 2.5}
HEX = re.compile(r"^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$")
ALLOWED_SUFFIXES = {".ttf", ".otf", ".md", ".txt"}


def luminance(hex_color):
    digits = hex_color[1:]
    if len(digits) == 8:
        digits = digits[2:]
    channels = []
    for at in (0, 2, 4):
        c = int(digits[at:at + 2], 16) / 255.0
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def composite(front, back):
    def channels(hex_color):
        digits = hex_color[1:]
        alpha = 255
        if len(digits) == 8:
            alpha = int(digits[:2], 16)
            digits = digits[2:]
        return alpha, [int(digits[i:i + 2], 16) for i in (0, 2, 4)]
    alpha, f = channels(front)
    _, b = channels(back)
    return "#" + "".join("%02x" % round(f[i] * alpha / 255 + b[i] * (255 - alpha) / 255)
                         for i in range(3))


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def main():
    with open(os.path.join(ROOT, "plugin.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    assert manifest["type"] == "theme", "type must be theme"
    assert "entry" not in manifest, "a theme must not declare code to run"
    assert not manifest.get("permissions"), "a theme needs no permissions"
    assert not manifest.get("hosts"), "a theme claims no sites"

    theme = manifest["theme"]
    variants = theme["variants"]
    assert 1 <= len(variants) <= 8
    ids = [v["id"] for v in variants]
    assert len(set(ids)) == len(ids), "variant ids must be unique"

    # The variant choice setting must offer exactly the variants.
    setting = next(s for s in manifest["settings"] if s["key"] == "variant")
    assert [o["value"] for o in setting["options"]] == ids
    assert setting["default"] in ids

    for variant in variants:
        assert variant["mode"] in ("dark", "light")
        colors = variant["colors"]
        assert set(colors) <= TOKENS, "unknown colour token in %s" % variant["id"]
        for token, value in colors.items():
            assert HEX.match(value), "%s %s is not a plain hex colour" % (variant["id"], token)
        # Glass surfaces are translucent: check text over them as
        # composited on the background and on the accent-tinted wash.
        backgrounds = [colors["bg"]]
        for surface in ("panel", "panel2", "activeRow"):
            if surface in colors:
                backgrounds.append(composite(colors[surface], colors["bg"]))
                if variant.get("glass"):
                    tint = "#38" + colors["accent"][1:]
                    backgrounds.append(composite(colors[surface],
                                                 composite(tint, colors["bg"])))
        if variant.get("glass"):
            for surface in ("panel", "panel2", "raised", "activeRow", "border"):
                value = colors[surface]
                assert len(value) == 9 and int(value[1:3], 16) >= 0x59, \
                    "%s %s must stay readable glass" % (variant["id"], surface)
            # Cinema pill floats over the picture: readable over a
            # white frame and a black one.
            for frame in ("#ffffff", "#000000"):
                assert contrast(colors["text"],
                                composite(colors["cinemaPill"], frame)) >= 4.0, \
                    "%s cinema pill unreadable over %s" % (variant["id"], frame)
        for back in backgrounds:
            assert contrast(colors["text"], back) >= 4.5, "%s text unreadable" % variant["id"]
            for token, least in MINIMUM.items():
                if token in colors:
                    assert contrast(colors[token], back) >= least, \
                        "%s %s contrast %.2f < %.1f" % (variant["id"], token, contrast(colors[token], back), least)
        assert contrast(colors["overlayText"], "#000000") >= 4.5
        assert contrast(colors["translationOverlay"], "#000000") >= 3.0
        assert contrast(colors["tooltipBg"], colors["tooltipText"]) >= 4.5

    font = theme["font"]
    font_path = os.path.join(ROOT, font["file"])
    assert font["file"].lower().endswith((".ttf", ".otf"))
    assert ".." not in font["file"].split("/")
    size = os.path.getsize(font_path)
    assert 1024 <= size <= 8 * 1024 * 1024, "font size out of range"
    with open(os.path.join(ROOT, "FONT-LICENSE.txt"), encoding="utf-8") as fh:
        assert "SIL OPEN FONT LICENSE" in fh.read().upper()

    # Package contents: colours and font only. No code, icons, or markup
    # may ride along, matching what core accepts at install time.
    import make_release
    for name in make_release.PACKAGE_FILES:
        suffix = os.path.splitext(name)[1].lower()
        assert name == "plugin.json" or suffix in ALLOWED_SUFFIXES or os.path.basename(name).lower().startswith(("license", "licence", "copying", "notice", "readme", "changelog")), "disallowed package file %s" % name
        assert os.path.exists(os.path.join(ROOT, name)), "missing package file %s" % name

    print("ok: %s %s, %d variants, font %d bytes" % (manifest["name"], manifest["version"], len(variants), size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
