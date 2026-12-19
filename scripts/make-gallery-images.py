"""Generate original illustrative workflow cards for the itch.io galleries.

Deterministic Pillow drawing; not screenshots of the application and not generative-AI images.
Usage: python scripts/make-gallery-images.py
Outputs: assets/itch/gallery-sheetflow-workflows.png, gallery-sheetprompt-workflow.png (1280x720).
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, S = 1280, 720, 2
FONT_DIR = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
SEGOE = str(FONT_DIR / "segoeui.ttf")
SEGOE_SEMI = str(FONT_DIR / "seguisb.ttf")
SEGOE_BOLD = str(FONT_DIR / "segoeuib.ttf")
CONSOLAS_BOLD = str(FONT_DIR / "consolab.ttf")
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "itch"


def sc(v: float) -> int:
    return int(round(v * S))


def rgb(hex_value: str) -> tuple[int, int, int]:
    h = hex_value.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def rgba(hex_value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    return (*rgb(hex_value), alpha)


class Art:
    def __init__(self, top: str, bottom: str, glows: list[tuple[float, float, float, str, float]]):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        t = (0.55 * xx / (W - 1) + 0.45 * yy / (H - 1))[..., None]
        arr = np.array(rgb(top), np.float32) * (1 - t) + np.array(rgb(bottom), np.float32) * t
        for cx, cy, radius, color, strength in glows:
            d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (radius * radius)
            arr = arr + np.array(rgb(color), np.float32) * (np.exp(-d2 * 2.1) * strength)[..., None]
        base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").resize((sc(W), sc(H)), Image.Resampling.BICUBIC).convert("RGBA")
        self.im = base
        self.d = ImageDraw.Draw(self.im)
        self.fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    def font(self, path: str, size: int) -> ImageFont.FreeTypeFont:
        key = (path, size)
        if key not in self.fonts:
            self.fonts[key] = ImageFont.truetype(path, sc(size))
        return self.fonts[key]

    def width(self, txt: str, path: str, size: int) -> float:
        return self.font(path, size).getlength(txt) / S

    def text(self, x: float, y: float, txt: str, path: str, size: int, color: str, anchor: str = "la") -> None:
        self.d.text((sc(x), sc(y)), txt, font=self.font(path, size), fill=rgb(color), anchor=anchor)

    def rr(self, box: tuple[float, float, float, float], radius: float, fill: str, outline: str | None = None, width: float = 1) -> None:
        self.d.rounded_rectangle([sc(v) for v in box], radius=sc(radius), fill=rgb(fill), outline=rgb(outline) if outline else None, width=sc(width))

    def circle(self, cx: float, cy: float, r: float, fill: str) -> None:
        self.d.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)], fill=rgb(fill))

    def line(self, pts: list[tuple[float, float]], color: str, width: float) -> None:
        self.d.line([(sc(x), sc(y)) for x, y in pts], fill=rgb(color), width=sc(width), joint="curve")

    def star(self, cx: float, cy: float, outer: float, inner: float, fill: str) -> None:
        pts = []
        for i in range(8):
            ang = -math.pi / 2 + i * math.pi / 4
            r = outer if i % 2 == 0 else inner
            pts.append((sc(cx + math.cos(ang) * r), sc(cy + math.sin(ang) * r)))
        self.d.polygon(pts, fill=rgb(fill))

    def dots(self, color: str, alpha: int) -> None:
        layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for y in range(30, H, 44):
            for x in range(28, W, 44):
                d.ellipse([sc(x - 1.4), sc(y - 1.4), sc(x + 1.4), sc(y + 1.4)], fill=rgba(color, alpha))
        self.im = Image.alpha_composite(self.im, layer)
        self.d = ImageDraw.Draw(self.im)

    def shadow(self, box: tuple[float, float, float, float], radius: float, blur: float = 15, dy: float = 12, alpha: int = 130) -> None:
        layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        x0, y0, x1, y1 = box
        d.rounded_rectangle([sc(x0), sc(y0 + dy), sc(x1), sc(y1 + dy)], radius=sc(radius), fill=(0, 0, 0, alpha))
        self.im = Image.alpha_composite(self.im, layer.filter(ImageFilter.GaussianBlur(sc(blur))))
        self.d = ImageDraw.Draw(self.im)

    def pill(self, x: float, y: float, txt: str, path: str, size: int, fg: str, bg: str, outline: str | None = None, pad_x: float = 20, height: float = 46) -> float:
        w = self.width(txt, path, size) + 2 * pad_x
        self.rr((x, y, x + w, y + height), height / 2, bg, outline, 1.6)
        self.text(x + w / 2, y + height / 2, txt, path, size, fg, anchor="mm")
        return w

    def wrap(self, txt: str, path: str, size: int, maxw: float) -> list[str]:
        words, lines, cur = txt.split(), [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.width(trial, path, size) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        target = OUT_DIR / name
        self.im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS).save(target, "PNG", optimize=True)
        return target


def card(a: Art, x: float, y: float, w: float, h: float, num: str, title: str, accent: str, bullets: list[str], badge: str = "") -> None:
    a.shadow((x, y, x + w, y + h), 26, blur=16, dy=12, alpha=145)
    a.rr((x, y, x + w, y + h), 26, "#0C2435", "#2A4F65", 1.8)
    a.rr((x, y + 0.5, x + w, y + 5), 2.5, accent)
    a.circle(x + 46, y + 50, 23, accent)
    a.text(x + 46, y + 49.5, num, SEGOE_BOLD, 27, "#071A2B", anchor="mm")
    a.text(x + 84, y + 35, title, SEGOE_SEMI, 37, "#F8FAFC")
    if badge:
        bx = x + 84 + a.width(title, SEGOE_SEMI, 37) + 14
        a.pill(bx, y + 36, badge, SEGOE_BOLD, 20, "#17200A", accent, height=35, pad_x=15)
    a.line([(x + 26, y + 91), (x + w - 26, y + 91)], "#22445A", 1.2)
    yy = y + 113
    for item in bullets:
        lines = a.wrap(item, SEGOE, 23, w - 72)
        a.circle(x + 34, yy + 14, 5, accent)
        for ln in lines:
            a.text(x + 52, yy, ln, SEGOE, 23, "#D8E8F0")
            yy += 30
        yy += 10


def header(a: Art, brand: str, accent: str, title_parts: list[tuple[str, str]], subtitle: str, tag: str) -> None:
    if brand == "SheetPrompt":
        a.rr((60, 49, 106, 95), 13, accent)
        a.rr((68, 62, 98, 86), 5, "#1E1B4B")
        a.rr((72, 68, 91, 75), 2.5, "#67E8F9")
        a.line([(72, 81), (95, 81)], "#67E8F9", 2)
        a.star(101, 54, 10, 2.8, "#FDE68A")
        a.text(122, 72, "SHEETPROMPT LOCAL", SEGOE_SEMI, 23, "#C4B5FD", anchor="lm")
    else:
        a.rr((60, 49, 106, 95), 13, accent)
        a.rr((69, 60, 97, 86), 5, "#083344")
        a.line([(72, 68), (94, 68)], accent, 2)
        a.line([(72, 78), (94, 78)], accent, 2)
        a.line([(79, 63), (79, 83)], accent, 2)
        a.line([(88, 63), (88, 83)], accent, 2)
        a.text(122, 72, "SHEETFLOW LOCAL", SEGOE_SEMI, 23, "#99F6E4", anchor="lm")
    tw = a.width(tag, SEGOE_SEMI, 20) + 36
    a.pill(W - 60 - tw, 52, tag, SEGOE_SEMI, 20, accent, "#0B1B2B", accent, pad_x=18, height=40)
    x = 60
    for segment, color in title_parts:
        a.text(x, 119, segment, SEGOE_BOLD, 62, color)
        x += a.width(segment, SEGOE_BOLD, 62)
    a.text(62, 205, subtitle, SEGOE, 28, "#B8C9D9" if brand == "SheetFlow" else "#C9BCE8")


def footer(a: Art, right: str, accent: str) -> None:
    a.line([(60, 648), (W - 60, 648)], "#29455A", 1)
    a.text(60, 678, "Illustrative workflow diagram — not an in-app screenshot.", SEGOE, 20, "#8EADBF", anchor="lm")
    a.text(W - 60, 678, right, SEGOE_SEMI, 21, accent, anchor="rm")


def make_sheetflow() -> Art:
    a = Art("#071A2B", "#10384B", [(1080, 85, 430, "#1AA6A0", 0.42), (140, 680, 430, "#1D65A6", 0.28)])
    a.dots("#B8E9F2", 13)
    header(a, "SheetFlow", "#2DD4BF", [("Merge. Split. ", "#F8FAFC"), ("Reconcile.", "#5EEAD4")], "Three everyday spreadsheet workflows — processed locally on your Windows PC.", "WORKFLOW OVERVIEW")
    w, gap, y, h = 372, 22, 270, 360
    card(a, 60, y, w, h, "1", "Merge", "#2DD4BF", ["Align files by header name, not column position", "CSV / TSV / XLSX with encoding detection", "Output: merged file + mapping/failure report"])
    card(a, 60 + w + gap, y, w, h, "2", "Split", "#38BDF8", ["Group rows by site, region, date and more", "Preview groups and file names before writing", "Output: child files + manifest; no overwrite"])
    card(a, 60 + 2 * (w + gap), y, w, h, "3", "Reconcile", "#FBBF24", ["Match two tables on key columns", "Lists only-left, only-right, changed and duplicate rows", "Output: difference detail + summary report"], badge="PRO")
    footer(a, "Lite free  ·  Pro early-bird on the listing", "#5EEAD4")
    return a


def make_sheetprompt() -> Art:
    a = Art("#150D2F", "#2A1450", [(1090, 80, 450, "#8B4DD9", 0.42), (170, 680, 470, "#168CAD", 0.26)])
    a.dots("#DED3FF", 12)
    header(a, "SheetPrompt", "#8B5CF6", [("Prompt in. ", "#FAF5FF"), ("New column out.", "#67E8F9")], "Batch-process CSV/XLSX rows with any OpenAI-compatible endpoint you configure.", "HOW IT WORKS")
    w, gap, y, h = 372, 22, 270, 360
    x = 60
    for i in range(3):
        a.shadow((x, y, x + w, y + h), 26, blur=16, dy=12, alpha=140)
        a.rr((x, y, x + w, y + h), 26, "#18143D", "#51438C", 1.8)
        a.rr((x, y + 0.5, x + w, y + 5), 2.5, ["#A78BFA", "#67E8F9", "#F472B6"][i])
        a.circle(x + 46, y + 50, 23, ["#A78BFA", "#67E8F9", "#F472B6"][i])
        a.text(x + 46, y + 49.5, str(i + 1), SEGOE_BOLD, 27, "#150D2F", anchor="mm")
        a.text(x + 84, y + 35, ["Template", "Preview", "Run"][i], SEGOE_SEMI, 37, "#FAF5FF")
        a.line([(x + 26, y + 91), (x + w - 26, y + 91)], "#3F3475", 1.2)
        yy = y + 113
        if i == 0:
            a.rr((x + 27, y + 108, x + w - 27, y + 212), 16, "#100D2B", "#6D5BC7", 1.6)
            a.star(x + 51, y + 134, 9, 2.8, "#FDE68A")
            a.text(x + 69, y + 132, "Prompt template", SEGOE_SEMI, 20, "#A5B4FC", anchor="lm")
            a.text(x + 46, y + 158, "Classify as positive or negative:", CONSOLAS_BOLD, 19, "#ECFEFF", anchor="lm")
            a.text(x + 46, y + 186, "{{review}}", CONSOLAS_BOLD, 21, "#FDE68A", anchor="lm")
            yy = y + 228
            bullets = ["Use any column as a variable", "Bring Ollama, LM Studio, vLLM or your endpoint"]
        elif i == 1:
            bullets = ["Test the endpoint connection", "Preview the rendered prompts", "Dry-run the first 5 rows before a full run"]
        else:
            bullets = ["Progress, cancel, retries", "Failed rows marked in ai_error", "Pro: concurrency + resume", "Output: original columns + ai_result and ai_error"]
        for item in bullets:
            lines = a.wrap(item, SEGOE, 23, w - 72)
            a.circle(x + 34, yy + 14, 5, ["#A78BFA", "#67E8F9", "#F472B6"][i])
            for ln in lines:
                a.text(x + 52, yy, ln, SEGOE, 23, "#E5E0F7")
                yy += 30
            yy += 10
        x += w + gap
    footer(a, "Lite free  ·  Pro early-bird on the listing", "#A5B4FC")
    return a


if __name__ == "__main__":
    for name, factory in [("gallery-sheetflow-workflows.png", make_sheetflow), ("gallery-sheetprompt-workflow.png", make_sheetprompt)]:
        target = factory().save(name)
        print(f"{target} {Image.open(target).size} {target.stat().st_size} bytes")
