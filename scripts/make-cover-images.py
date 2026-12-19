"""Generate original itch.io cover artwork for SheetFlow Local and SheetPrompt Local.

Deterministic Pillow drawing only (no generative-AI image content).
Usage: python scripts/make-cover-images.py
Outputs: assets/itch/cover-sheetflow.png, assets/itch/cover-sheetprompt.png (1260x1000).
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, S = 1260, 1000, 2
FONT_DIR = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
SEGOE = str(FONT_DIR / "segoeui.ttf")
SEGOE_SEMI = str(FONT_DIR / "seguisb.ttf")
SEGOE_BOLD = str(FONT_DIR / "segoeuib.ttf")
CONSOLAS = str(FONT_DIR / "consola.ttf")
CONSOLAS_BOLD = str(FONT_DIR / "consolab.ttf")
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "itch"


def sc(v: float) -> int:
    return int(round(v * S))


def rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def rgba(value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    return (*rgb(value), alpha)


def make_gradient(top: str, bottom: str, glows: list[tuple[float, float, float, str, float]]) -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (0.55 * xx / (W - 1) + 0.45 * yy / (H - 1))[..., None]
    a = np.array(rgb(top), dtype=np.float32)
    b = np.array(rgb(bottom), dtype=np.float32)
    arr = a * (1.0 - t) + b * t
    for cx, cy, radius, color, strength in glows:
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (radius * radius)
        g = np.exp(-d2 * 2.1) * strength
        arr = arr + np.array(rgb(color), dtype=np.float32) * g[..., None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").resize((sc(W), sc(H)), Image.Resampling.BICUBIC).convert("RGBA")


class Cover:
    def __init__(self, image: Image.Image):
        self.im = image
        self.d = ImageDraw.Draw(self.im)
        self.fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    def font(self, path: str, size: int) -> ImageFont.FreeTypeFont:
        key = (path, size)
        if key not in self.fonts:
            self.fonts[key] = ImageFont.truetype(path, sc(size))
        return self.fonts[key]

    def text(self, x: float, y: float, txt: str, path: str, size: int, color: str, anchor: str = "la") -> None:
        self.d.text((sc(x), sc(y)), txt, font=self.font(path, size), fill=rgb(color), anchor=anchor)

    def width(self, txt: str, path: str, size: int) -> float:
        return self.font(path, size).getlength(txt) / S

    def rr(self, box: tuple[float, float, float, float], radius: float, fill: str | None, outline: str | None = None, width: int = 1) -> None:
        self.d.rounded_rectangle([sc(v) for v in box], radius=sc(radius), fill=rgb(fill) if fill else None, outline=rgb(outline) if outline else None, width=sc(width))

    def rect(self, box: tuple[float, float, float, float], fill: str) -> None:
        self.d.rectangle([sc(v) for v in box], fill=rgb(fill))

    def circle(self, cx: float, cy: float, radius: float, fill: str) -> None:
        self.d.ellipse([sc(cx - radius), sc(cy - radius), sc(cx + radius), sc(cy + radius)], fill=rgb(fill))

    def line(self, points: list[tuple[float, float]], fill: str, width: float) -> None:
        self.d.line([(sc(x), sc(y)) for x, y in points], fill=rgb(fill), width=sc(width), joint="curve")

    def polygon(self, points: list[tuple[float, float]], fill: str) -> None:
        self.d.polygon([(sc(x), sc(y)) for x, y in points], fill=rgb(fill))

    def shadow(self, box: tuple[float, float, float, float], radius: float, blur: float = 16, dy: float = 14, alpha: int = 150) -> None:
        layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        x0, y0, x1, y1 = box
        d.rounded_rectangle([sc(x0), sc(y0 + dy), sc(x1), sc(y1 + dy)], radius=sc(radius), fill=(0, 0, 0, alpha))
        layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
        self.im = Image.alpha_composite(self.im, layer)
        self.d = ImageDraw.Draw(self.im)

    def dots(self, color: str, alpha: int, step: int = 48, radius: float = 1.6) -> None:
        layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for y in range(36, H, step):
            for x in range(30, W, step):
                d.ellipse([sc(x - radius), sc(y - radius), sc(x + radius), sc(y + radius)], fill=rgba(color, alpha))
        self.im = Image.alpha_composite(self.im, layer)
        self.d = ImageDraw.Draw(self.im)

    def pill(self, x: float, y: float, txt: str, path: str, size: int, fg: str, bg: str, outline: str | None = None, pad_x: float = 22, height: float = 54, radius: float | None = None, width: float = 2) -> float:
        w = self.width(txt, path, size) + 2 * pad_x
        r = height / 2 if radius is None else radius
        self.rr((x, y, x + w, y + height), r, bg, outline, width)
        self.text(x + w / 2, y + height / 2, txt, path, size, fg, anchor="mm")
        return w

    def finish(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        out = self.im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        out.save(path, "PNG", optimize=True)


def draw_glow_arrow(c: Cover, p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], color: str, width: float = 6) -> None:
    def bez(t: float) -> tuple[float, float]:
        u = 1 - t
        return (
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        )

    pts = [bez(i / 36) for i in range(37)]
    glow = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.line([(sc(x), sc(y)) for x, y in pts], fill=rgba(color, 120), width=sc(width + 8), joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(sc(9)))
    c.im = Image.alpha_composite(c.im, glow)
    c.d = ImageDraw.Draw(c.im)
    c.line(pts, color, width)
    tx, ty = p3[0] - pts[-2][0], p3[1] - pts[-2][1]
    length = math.hypot(tx, ty)
    ux, uy = tx / length, ty / length
    px, py = -uy, ux
    head = 24.0
    tip = (p3[0] + ux * 2, p3[1] + uy * 2)
    base = (tip[0] - ux * head, tip[1] - uy * head)
    c.polygon([tip, (base[0] + px * head * 0.58, base[1] + py * head * 0.58), (base[0] - px * head * 0.58, base[1] - py * head * 0.58)], color)


def star(c: Cover, cx: float, cy: float, outer: float, inner: float, fill: str, points: int = 4) -> None:
    pts: list[tuple[float, float]] = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        r = outer if i % 2 == 0 else inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    c.polygon(pts, fill)


def source_card(c: Cover, x: float, y: float, header: str, badge: str, bars: str, dim: str, border: str, widths: list[list[float]]) -> None:
    w, h, radius, header_h = 300, 202, 24, 46
    c.shadow((x, y, x + w, y + h), radius, blur=15, dy=12, alpha=135)
    c.rr((x, y, x + w, y + h), radius, "#0C2435", border, 2)
    c.rr((x + 3, y + 3, x + w - 3, y + header_h), radius - 2, header)
    c.rect((x + 3, y + header_h - 14, x + w - 3, y + header_h), header)
    c.line([(x + 12, y + header_h), (x + w - 12, y + header_h)], border, 1)
    # Header dots + small bars: an abstract column header, not a real screenshot.
    for i, col in enumerate([badge, bars, dim, bars]):
        cx = x + 28 + i * 68
        c.circle(cx, y + 24, 4.5, col)
        c.rr((cx + 12, y + 20, cx + 12 + (26 if i != 1 else 34), y + 28), 4, col)
    col_fracs = [0.29, 0.24, 0.21, 0.26]
    left = x + 16
    usable = w - 32
    row_top = y + header_h + 12
    row_h = (h - header_h - 20) / 4
    for r, row in enumerate(widths):
        cy = row_top + r * row_h + row_h / 2 - 5
        cx_cell = left
        for j, frac in enumerate(col_fracs):
            cell_w = usable * frac
            bw = max(18, (cell_w - 14) * row[j])
            color = badge if j == 0 else (bars if j == 2 else dim)
            c.rr((cx_cell, cy, cx_cell + bw, cy + 9), 4.5, color)
            cx_cell += cell_w
        if r < 3:
            yy = row_top + (r + 1) * row_h - 5
            c.line([(x + 16, yy), (x + w - 16, yy)], "#18384B", 1)


def draw_sheetflow() -> Cover:
    c = Cover(make_gradient("#071A2B", "#10384B", [(1050, 100, 460, "#1AA6A0", 0.50), (110, 880, 430, "#1D65A6", 0.38), (650, 520, 520, "#12A594", 0.10)]))
    c.dots("#B8E9F2", 16)
    # Brand mark: rounded spreadsheet grid.
    c.shadow((74, 74, 148, 148), 19, blur=12, dy=8, alpha=110)
    c.rr((74, 74, 148, 148), 19, "#2DD4BF")
    c.rr((88, 89, 134, 135), 8, "#083344")
    for yy in (106, 120):
        c.line([(91, yy), (131, yy)], "#2DD4BF", 2.5)
    for xx in (103, 118):
        c.line([(xx, 92), (xx, 132)], "#2DD4BF", 2.5)
    c.text(168, 110, "LOCAL-FIRST SPREADSHEET TOOL", SEGOE_SEMI, 24, "#99F6E4", anchor="lm")
    # Headline.
    x, y, size = 74, 152, 134
    c.text(x, y, "Sheet", SEGOE_BOLD, size, "#F8FAFC")
    wx = c.width("Sheet", SEGOE_BOLD, size)
    c.text(x + wx, y, "Flow", SEGOE_BOLD, size, "#5EEAD4")
    wx2 = c.width("SheetFlow", SEGOE_BOLD, size)
    c.pill(x + wx2 + 24, y + 42, "LOCAL", SEGOE_BOLD, 27, "#062A33", "#2DD4BF", pad_x=21, height=52)
    c.text(78, 316, "Merge · Split · Reconcile", SEGOE_SEMI, 55, "#E2E8F0")
    c.text(80, 394, "Spreadsheet work that stays on your PC.", SEGOE, 33, "#A9BED0")
    # Source tables.
    source_card(c, 70, 502, "#155E75", "#67E8F9", "#38BDF8", "#3D8EA8", "#2A6178", [[0.9, 0.7, 0.8, 0.7], [0.7, 0.9, 0.6, 0.9], [0.85, 0.6, 0.9, 0.55], [0.65, 0.85, 0.7, 0.8]])
    source_card(c, 104, 648, "#6B4A16", "#FDE68A", "#FBBF24", "#C29242", "#6D4D20", [[0.8, 0.9, 0.75, 0.8], [0.94, 0.6, 0.8, 0.65], [0.68, 0.8, 0.9, 0.85], [0.8, 0.72, 0.62, 0.9]])
    # Arrows and merged result table.
    draw_glow_arrow(c, (378, 601), (505, 601), (606, 652), (752, 652), "#2DD4BF", 6)
    draw_glow_arrow(c, (412, 748), (528, 748), (612, 710), (752, 710), "#5EEAD4", 6)
    x0, y0, w, h, radius = 766, 512, 430, 338, 26
    c.shadow((x0, y0, x0 + w, y0 + h), radius, blur=18, dy=15, alpha=155)
    c.rr((x0, y0, x0 + w, y0 + h), radius, "#0B2634", "#2DD4BF", 2.5)
    c.rr((x0 + 3, y0 + 3, x0 + w - 3, y0 + 56), radius - 2, "#0F766E")
    c.rect((x0 + 3, y0 + 34, x0 + w - 3, y0 + 56), "#0F766E")
    cols = [0.285, 0.24, 0.215, 0.26]
    headers = ["order_id", "amount", "status", "source"]
    left = x0 + 20
    usable = w - 40
    xs: list[float] = []
    cur = left
    for frac in cols:
        xs.append(cur)
        cur += usable * frac
    for i, label in enumerate(headers):
        c.text(xs[i] + 2, y0 + 30, label, CONSOLAS_BOLD, 21, "#D1FAE5", anchor="lm")
    rows = [("A-1042", "$128.00", "paid", "store"), ("A-1043", "$64.50", "paid", "web"), ("A-1044", "$210.00", "paid", "store"), ("A-1045", "$39.90", "paid", "pos"), ("A-1046", "$92.00", "paid", "web")]
    top = y0 + 66
    bottom = y0 + h - 12
    row_h = (bottom - top) / len(rows)
    for i, row in enumerate(rows):
        cy = top + i * row_h + row_h / 2
        if i:
            c.line([(x0 + 18, top + i * row_h), (x0 + w - 18, top + i * row_h)], "#1B4050", 1)
        c.text(xs[0] + 2, cy, row[0], CONSOLAS_BOLD, 21, "#ECFEFF", anchor="lm")
        c.text(xs[1] + 2, cy, row[1], CONSOLAS_BOLD, 21, "#FBBF24" if i == 2 else "#E2F7F5", anchor="lm")
        pw = c.width(row[2], CONSOLAS_BOLD, 19) + 28
        c.rr((xs[2] - 2, cy - 16, xs[2] - 2 + pw, cy + 16), 16, "#065F46", "#34D399", 1.2)
        c.text(xs[2] - 2 + pw / 2, cy - 1, row[2], CONSOLAS_BOLD, 19, "#A7F3D0", anchor="mm")
        c.text(xs[3] + 2, cy, row[3], CONSOLAS, 21, "#A5D8E8", anchor="lm")
    # Footer chips.
    chips = [("CSV / XLSX", True), ("Local-first processing", False), ("Windows x64", False)]
    widths = [c.width(t, SEGOE_SEMI, 25) + 44 for t, _ in chips]
    gap = 16
    x = (W - (sum(widths) + gap * (len(chips) - 1))) / 2
    for (label, accent), w_chip in zip(chips, widths):
        c.pill(x, 898, label, SEGOE_SEMI, 25, "#042F2E" if accent else "#CFFAFE", "#2DD4BF" if accent else "#0D2B3D", None if accent else "#2B6379", pad_x=22, height=54)
        x += w_chip + gap
    c.text(W / 2, 970, "Lite free  ·  Pro unlocks reconcile, rules & higher limits", SEGOE, 22, "#8FB9C9", anchor="mm")
    return c


def draw_sheetprompt() -> Cover:
    c = Cover(make_gradient("#150D2F", "#2A1450", [(1060, 95, 470, "#8B4DD9", 0.42), (170, 860, 470, "#168CAD", 0.30), (650, 540, 600, "#6D38B5", 0.11)]))
    c.dots("#DED3FF", 15)
    # Brand mark: table + sparkle.
    c.shadow((74, 74, 148, 148), 19, blur=12, dy=8, alpha=115)
    c.rr((74, 74, 148, 148), 19, "#8B5CF6")
    c.rr((86, 92, 136, 136), 8, "#1E1B4B")
    c.rr((91, 103, 124, 119), 4, "#22D3EE")
    c.line([(91, 130), (131, 130)], "#67E8F9", 2.5)
    star(c, 137, 83, 16, 4.4, "#FDE68A")
    c.text(168, 110, "BATCH AI FOR SPREADSHEETS", SEGOE_SEMI, 24, "#C4B5FD", anchor="lm")
    # Headline.
    x, y, size = 74, 152, 134
    c.text(x, y, "Sheet", SEGOE_BOLD, size, "#FAF5FF")
    wx = c.width("Sheet", SEGOE_BOLD, size)
    c.text(x + wx, y, "Prompt", SEGOE_BOLD, size, "#C4B5FD")
    wx2 = c.width("SheetPrompt", SEGOE_BOLD, size)
    c.pill(x + wx2 + 24, y + 42, "LOCAL", SEGOE_BOLD, 27, "#062A33", "#67E8F9", pad_x=21, height=52)
    c.text(78, 316, "Batch-process rows with your LLM.", SEGOE_SEMI, 54, "#F5F3FF")
    c.text(80, 394, "Bring your own OpenAI-compatible endpoint. CSV & XLSX in, new column out.", SEGOE, 29, "#C4B5FD")
    # Spreadsheet panel with a prompt bubble.
    x0, y0, w, h, radius = 70, 512, 1120, 352, 28
    c.shadow((x0, y0, x0 + w, y0 + h), radius, blur=19, dy=15, alpha=150)
    c.rr((x0, y0, x0 + w, y0 + h), radius, "#151235", "#6553A8", 2)
    c.rr((x0 + 3, y0 + 3, x0 + w - 3, y0 + 60), radius - 2, "#2B2163")
    c.rect((x0 + 3, y0 + 36, x0 + w - 3, y0 + 60), "#2B2163")
    c.line([(x0 + 18, y0 + 60), (x0 + w - 18, y0 + 60)], "#4C4088", 1)
    cols = [530, 290, 300]
    xs = [x0 + 26, x0 + 530 + 20, x0 + 820 + 22]
    c.text(xs[0], y0 + 32, "review", CONSOLAS_BOLD, 24, "#DDD6FE", anchor="lm")
    c.text(xs[1], y0 + 32, "ai_result", CONSOLAS_BOLD, 24, "#67E8F9", anchor="lm")
    c.text(xs[2], y0 + 32, "ai_error", CONSOLAS_BOLD, 24, "#FDE68A", anchor="lm")
    rows = [("Battery lasts all day", "positive", "#065F46", "#34D399", "#A7F3D0"), ("Shipping was slow", "negative", "#7F1D1D", "#FB7185", "#FECACA"), ("Works as described", "positive", "#065F46", "#34D399", "#A7F3D0"), ("Too expensive for me", "negative", "#7F1D1D", "#FB7185", "#FECACA")]
    top = y0 + 70
    row_h, gap = 61, 6
    for i, (review, result, bg, border, fg) in enumerate(rows):
        ry = top + i * (row_h + gap)
        c.rr((x0 + 12, ry, x0 + w - 12, ry + row_h), 15, "#1C1742" if i % 2 == 0 else "#211A4B")
        cy = ry + row_h / 2 - 1
        c.text(xs[0], cy, review, SEGOE, 27, "#EDE9FE", anchor="lm")
        pw = c.width(result, SEGOE_SEMI, 24) + 44
        c.rr((xs[1] - 4, cy - 19, xs[1] - 4 + pw, cy + 19), 19, bg, border, 1.4)
        c.text(xs[1] - 4 + pw / 2, cy - 1, result, SEGOE_SEMI, 24, fg, anchor="mm")
        c.text(xs[2] + 4, cy - 2, "—", SEGOE, 27, "#857CB0", anchor="lm")
    # Prompt template bubble overlapping the top of the panel.
    prompt = "Classify as positive or negative: {{review}}"
    tw = c.width(prompt, CONSOLAS_BOLD, 25)
    bx, by, bh = 104, 452, 68
    bw = 64 + tw + 28
    c.shadow((bx, by, bx + bw, by + bh), 20, blur=14, dy=9, alpha=130)
    c.rr((bx, by, bx + bw, by + bh), 20, "#312E81", "#A78BFA", 2)
    star(c, bx + 35, by + bh / 2, 14, 4, "#FDE68A")
    c.text(bx + 62, by + bh / 2 - 1, prompt, CONSOLAS_BOLD, 25, "#F5F3FF", anchor="lm")
    # Footer chips.
    chips = [("BYO endpoint", True), ("CSV / XLSX", False), ("Retries & resume", False), ("Windows x64", False)]
    widths = [c.width(t, SEGOE_SEMI, 24) + 42 for t, _ in chips]
    gap = 14
    x = (W - (sum(widths) + gap * (len(chips) - 1))) / 2
    for (label, accent), w_chip in zip(chips, widths):
        c.pill(x, 898, label, SEGOE_SEMI, 24, "#1E1B4B" if accent else "#EDE9FE", "#A78BFA" if accent else "#1B1747", None if accent else "#4D448D", pad_x=21, height=54)
        x += w_chip + gap
    c.text(W / 2, 970, "Lite free  ·  Pro unlocks higher limits and resume", SEGOE, 22, "#A99BD4", anchor="mm")
    return c


if __name__ == "__main__":
    for name, maker in [("cover-sheetflow.png", draw_sheetflow), ("cover-sheetprompt.png", draw_sheetprompt)]:
        cover = maker()
        target = OUT_DIR / name
        cover.finish(target)
        print(f"{target} {Image.open(target).size} {target.stat().st_size} bytes")
