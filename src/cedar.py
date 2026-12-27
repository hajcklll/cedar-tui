#!/usr/bin/env python3
"""
NO.25 · Cedar — Monochrome Pixel Winter Terminal Game & Screensaver
Inspired by NO_25-cedar.html, rendered with 2x-vertical TrueColor Unicode half-blocks.

Zero external dependencies (Python 3 stdlib only).
Supports interactive keyboard + SGR mouse play, idle auto-screensaver,
pure screensaver mode (`cedar -s`), and a beautified articulated snow fox intro.
"""

from __future__ import annotations

import argparse
import datetime
import math
import os
import random
import re
import select
import shutil
import signal
import sys
import termios
import time
import tty
import unicodedata

VERSION = '1.2.0'

# ---------------------------------------------------------------------------
# Palettes (exact monochrome tones from NO_25-cedar.html)
# ---------------------------------------------------------------------------


def hex_rgb(h: str) -> tuple[int, int, int]:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


PALETTE_INK = [
    hex_rgb('#0c0c0b'),  # 0 bg
    hex_rgb('#151513'),  # 1 outline / deepest shadow
    hex_rgb('#23221f'),  # 2 dark evergreen
    hex_rgb('#393832'),  # 3 mid-dark evergreen
    hex_rgb('#57554d'),  # 4 flat mid evergreen
    hex_rgb('#7c7970'),  # 5 lit evergreen
    hex_rgb('#a7a399'),  # 6 bright edge
    hex_rgb('#d2cdc3'),  # 7 soft snow / highlight
    hex_rgb('#f2eee6'),  # 8 pure alabaster snow / stars
]

PALETTE_PAPER = [
    hex_rgb('#f1eee8'),  # 0 bg
    hex_rgb('#e4e0d8'),  # 1 faint recess
    hex_rgb('#d2cec4'),  # 2 light shading
    hex_rgb('#b8b3a8'),  # 3 mid-light
    hex_rgb('#928e84'),  # 4 mid
    hex_rgb('#6c6961'),  # 5 mid-dark
    hex_rgb('#47453f'),  # 6 dark bough
    hex_rgb('#292824'),  # 7 deep ink
    hex_rgb('#141311'),  # 8 pure ink / accent
]

SCENE_COLORS = [
    {
        'mount': hex_rgb('#1a1a18'),
        'cap': hex_rgb('#46453f'),
        'hill': hex_rgb('#252521'),
        'pine': hex_rgb('#36352e'),
        'window': hex_rgb('#e2d9c3'),
    },
    {
        'mount': hex_rgb('#e2ded5'),
        'cap': hex_rgb('#faf8f4'),
        'hill': hex_rgb('#d8d4cb'),
        'pine': hex_rgb('#c2bdb2'),
        'window': hex_rgb('#5c5950'),
    },
]

FOX_COLORS = [
    {
        'o': hex_rgb('#1b1a18'),
        'w': hex_rgb('#ebe7de'),
        'h': hex_rgb('#fffdf8'),
        's': hex_rgb('#aba79d'),
        'g': hex_rgb('#6e6b62'),
        'k': hex_rgb('#11100f'),
        'p': hex_rgb('#c9bfb3'),
        'e': hex_rgb('#e2dcd2'),
    },
    {
        'o': hex_rgb('#292824'),
        'w': hex_rgb('#fbf9f4'),
        'h': hex_rgb('#ffffff'),
        's': hex_rgb('#cfcac0'),
        'g': hex_rgb('#78746b'),
        'k': hex_rgb('#141311'),
        'p': hex_rgb('#b8b0a3'),
        'e': hex_rgb('#edeae2'),
    },
]

BAYER = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)

MODES = ('Pixel', 'Woodcut', 'Wire')

FONT_3X5 = {
    'M': ('1.1', '111', '1.1', '1.1', '1.1'),
    'E': ('111', '1..', '11.', '1..', '111'),
    'R': ('11.', '1.1', '11.', '1.1', '1.1'),
    'Y': ('1.1', '1.1', '.1.', '.1.', '.1.'),
    'C': ('.11', '1..', '1..', '1..', '.11'),
    'H': ('1.1', '1.1', '111', '1.1', '1.1'),
    'I': ('111', '.1.', '.1.', '.1.', '111'),
    'S': ('.11', '1..', '.1.', '..1', '11.'),
    'T': ('111', '.1.', '.1.', '.1.', '.1.'),
    'A': ('.1.', '1.1', '111', '1.1', '1.1'),
    'N': ('1.1', '111', '111', '111', '1.1'),
    'O': ('.1.', '1.1', '1.1', '1.1', '.1.'),
    '2': ('11.', '..1', '.1.', '1..', '111'),
    '5': ('111', '1..', '11.', '..1', '11.'),
    '0': ('111', '1.1', '1.1', '1.1', '111'),
    '1': ('.1.', '11.', '.1.', '.1.', '111'),
    '3': ('111', '..1', '.11', '..1', '111'),
    '4': ('1.1', '1.1', '111', '..1', '..1'),
    '6': ('.11', '1..', '111', '1.1', '111'),
    '7': ('111', '..1', '.1.', '.1.', '.1.'),
    '8': ('111', '1.1', '111', '1.1', '111'),
    '9': ('111', '1.1', '111', '..1', '11.'),
    ':': ('...', '.1.', '...', '.1.', '...'),
    '.': ('...', '...', '...', '...', '.1.'),
    ' ': ('...', '...', '...', '...', '...'),
}

SPRITES = {
    'bauble': (
        '..7..',
        '.678.',
        '56771',
        '44541',
        '.111.',
    ),
    'prism': (
        '.1.',
        '687',
        '141',
        '.1.',
    ),
    'star': (
        '..8..',
        '.171.',
        '87878',
        '.171.',
        '..8..',
    ),
    'topperStar': (
        '...8...',
        '..181..',
        '..787..',
        '1878871',
        '.18881.',
        '..7.7..',
        '.1...1.',
    ),
    'bow': (
        '.1.1.',
        '67876',
        '.161.',
        '1...1',
    ),
    'bell': (
        '.7.',
        '181',
        '676',
        '111',
        '.8.',
    ),
    'snowflake': (
        '..8..',
        '8.7.8',
        '.787.',
        '8.7.8',
        '..8..',
    ),
    'ribbonL': (
        '11...',
        '781..',
        '.671.',
        '..11.',
    ),
    'ribbonR': (
        '.11.',
        '1781',
        '1671',
        '.11.',
    ),
    'giftLarge': (
        '..8.8..',
        '.11711.',
        '1568651',
        '1888881',
        '1348431',
        '1111111',
    ),
    'giftSmall': (
        '.8.8.',
        '11711',
        '45854',
        '77877',
        '11111',
    ),
    'giftTall': (
        '.8.8.',
        '11711',
        '15851',
        '14841',
        '17871',
        '13831',
        '11111',
    ),
    'lantern': (
        '.111.',
        '16761',
        '15851',
        '14841',
        '11511',
        '11111',
    ),
    'lanternOff': (
        '.111.',
        '14441',
        '12221',
        '12221',
        '11211',
        '11111',
    ),
    'pinecone': (
        '.11.',
        '1531',
        '4643',
        '.13.',
    ),
}

# ---------------------------------------------------------------------------
# Color helpers & half-block terminal canvas
# ---------------------------------------------------------------------------


def rgb_to_256(r: int, g: int, b: int) -> int:
    # Prefer the 24-step grayscale ramp when near monochrome
    if abs(r - g) < 12 and abs(g - b) < 12:
        lum = (r + g + b) // 3
        if lum < 8:
            return 16
        if lum > 246:
            return 231
        return 232 + round((lum - 8) / 247 * 23)
    return 16 + 36 * round(r / 255 * 5) + 6 * round(g / 255 * 5) + round(b / 255 * 5)


def char_width(ch: str) -> int:
    w = unicodedata.east_asian_width(ch)
    return 2 if w in ('W', 'F') else 1


def str_display_width(s: str) -> int:
    return sum(char_width(ch) for ch in s)


class PixelCanvas:
    """2x vertical resolution framebuffer using Unicode upper/lower half blocks."""

    def __init__(self, cols: int, rows: int, color_mode: str = 'truecolor'):
        self.cols = max(20, cols)
        self.rows = max(10, rows)
        self.w = self.cols
        self.h = self.rows * 2
        self.color_mode = color_mode  # 'truecolor' | '256' | 'mono'
        self.pixels: list[tuple[int, int, int]] = [(12, 12, 11)] * (self.w * self.h)
        self.overlays: dict[tuple[int, int], tuple[str, tuple[int, int, int], tuple[int, int, int] | None]] = {}

    def resize(self, cols: int, rows: int) -> None:
        self.cols = max(20, cols)
        self.rows = max(10, rows)
        self.w = self.cols
        self.h = self.rows * 2
        self.pixels = [(12, 12, 11)] * (self.w * self.h)
        self.overlays.clear()

    def clear(self, col: tuple[int, int, int]) -> None:
        self.pixels = [col] * (self.w * self.h)
        self.overlays.clear()

    def px(self, x: float, y: float, col: tuple[int, int, int]) -> None:
        ix = int(round(x))
        iy = int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.pixels[iy * self.w + ix] = col

    def pxi(self, ix: int, iy: int, col: tuple[int, int, int]) -> None:
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.pixels[iy * self.w + ix] = col

    def blend_px(self, x: float, y: float, col: tuple[int, int, int], alpha: float) -> None:
        ix = int(round(x))
        iy = int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            idx = iy * self.w + ix
            br, bg, bb = self.pixels[idx]
            cr, cg, cb = col
            a = max(0.0, min(1.0, alpha))
            self.pixels[idx] = (
                int(br + (cr - br) * a),
                int(bg + (cg - bg) * a),
                int(bb + (cb - bb) * a),
            )

    def disc(self, cx: float, cy: float, r: float, col: tuple[int, int, int]) -> None:
        ri = int(math.ceil(r))
        r2 = r * r
        icx = int(round(cx))
        icy = int(round(cy))
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r2:
                    self.pxi(icx + dx, icy + dy, col)

    def line(self, x0: float, y0: float, x1: float, y1: float, col: tuple[int, int, int], thick: float = 1.0) -> None:
        steps = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)) * 1.4)))
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            if thick <= 1.05:
                self.px(x, y, col)
            else:
                self.disc(x, y, thick * 0.5, col)

    def rect(self, x: int, y: int, w: int, h: int, col: tuple[int, int, int]) -> None:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.pxi(xx, yy, col)

    def sprite(self, pattern: tuple[str, ...], cx: float, cy: float, pal: list[tuple[int, int, int]],
               dim: int = 0, shadow: bool = False) -> None:
        h = len(pattern)
        w = len(pattern[0])
        ox = int(round(cx - w * 0.5))
        oy = int(round(cy - h * 0.5))
        if shadow:
            for r in range(h):
                row = pattern[r]
                for c in range(w):
                    if row[c] != '.':
                        self.pxi(ox + c + 1, oy + r + 1, pal[1])
        for r in range(h):
            row = pattern[r]
            for c in range(w):
                ch = row[c]
                if ch == '.':
                    continue
                idx = max(1, min(8, ord(ch) - 48 - dim))
                self.pxi(ox + c, oy + r, pal[idx])

    def put_text(self, row: int, col: int, text: str, fg: tuple[int, int, int],
                 bg: tuple[int, int, int] | None = None) -> None:
        if not (0 <= row < self.rows):
            return
        x = col
        for ch in text:
            w = char_width(ch)
            if x + w > self.cols:
                break
            if x >= 0:
                self.overlays[(row, x)] = (ch, fg, bg)
                if w == 2:
                    self.overlays[(row, x + 1)] = ('', fg, bg)
            x += w

    def put_text_center(self, row: int, text: str, fg: tuple[int, int, int],
                        bg: tuple[int, int, int] | None = None) -> None:
        tw = str_display_width(text)
        self.put_text(row, (self.cols - tw) // 2, text, fg, bg)

    def _sgr(self, fg: tuple[int, int, int], bg: tuple[int, int, int]) -> str:
        if self.color_mode == 'truecolor':
            return f'\x1b[38;2;{fg[0]};{fg[1]};{fg[2]};48;2;{bg[0]};{bg[1]};{bg[2]}m'
        if self.color_mode == '256':
            return f'\x1b[38;5;{rgb_to_256(*fg)};48;5;{rgb_to_256(*bg)}m'
        return ''

    def _ascii_char(self, top: tuple[int, int, int], bot: tuple[int, int, int]) -> str:
        ramp = ' .:-=+*#%@'
        lum = ((top[0] + top[1] + top[2]) + (bot[0] + bot[1] + bot[2])) / 6.0
        idx = int(lum / 256.0 * (len(ramp) - 1))
        return ramp[max(0, min(len(ramp) - 1, idx))]

    def render_ansi(self) -> bytes:
        out: list[str] = ['\x1b[H']
        w = self.w
        px = self.pixels
        ov = self.overlays
        mono = self.color_mode == 'mono'
        last_fg: tuple[int, int, int] | None = None
        last_bg: tuple[int, int, int] | None = None

        for row in range(self.rows):
            y_top = row * 2
            y_bot = y_top + 1
            base_top = y_top * w
            base_bot = y_bot * w
            for col in range(self.cols):
                if (row, col) in ov:
                    ch, fg, bg = ov[(row, col)]
                    if ch == '':
                        continue
                    if bg is None:
                        tcol = px[base_top + col]
                        bcol = px[base_bot + col]
                        bg = ((tcol[0] + bcol[0]) // 2, (tcol[1] + bcol[1]) // 2, (tcol[2] + bcol[2]) // 2)
                    if not mono and (fg != last_fg or bg != last_bg):
                        out.append(self._sgr(fg, bg))
                        last_fg, last_bg = fg, bg
                    out.append(ch)
                    continue

                top = px[base_top + col]
                bot = px[base_bot + col]
                if mono:
                    out.append(self._ascii_char(top, bot))
                    continue
                if top == bot:
                    # Full cell solid background space (much faster & cleaner in terminals!)
                    fg = last_fg if last_fg is not None else top
                    if top != last_bg:
                        out.append(self._sgr(fg, top))
                        last_fg, last_bg = fg, top
                    out.append(' ')
                else:
                    if top != last_fg or bot != last_bg:
                        out.append(self._sgr(top, bot))
                        last_fg, last_bg = top, bot
                    out.append('▀')
            if row < self.rows - 1:
                out.append('\r\n')
        out.append('\x1b[0m')
        return ''.join(out).encode('utf-8')


# ---------------------------------------------------------------------------
# Articulated Snow Fox Renderer (beautified gait, ears, tail, look-back!)
# ---------------------------------------------------------------------------


def draw_articulated_fox(
    cv: PixelCanvas,
    cx: float,
    ground_y: float,
    scale: float,
    facing: int,
    *,
    is_paper: bool = False,
    pose: str = 'idle',          # 'run' | 'walk' | 'brake' | 'sit' | 'crouch' | 'leap' | 'hide' | 'happy' | 'bonk'
    gait_phase: float = 0.0,
    tail_phase: float = 0.0,
    head_turn: int = 0,          # 0=forward, -1=look back over shoulder
    eye_mode: str = 'open',      # 'open' | 'blink' | 'happy' | 'bonk' | 'sleepy'
    ear_perk: float = 0.0,       # -1 flat back, 0 neutral, +1 alert forward
    body_pitch: float = 0.0,     # radians, positive = nose up
    lift: float = 0.0,           # vertical pixels above ground
    speed_norm: float = 0.0,     # 0..1 controls tail stream & body stretch
    breath: float = 0.0,         # -1..1 gentle breathing chest bob
    heart_y: float | None = None,
    shadow_col: tuple[int, int, int] | None = None,
) -> None:
    """Draws a smooth, articulated snow fox with 4-phase gallop, wavy 3-segment tail,
    bouncing ears, look-back head turn, and natural sit/wrap pose."""
    col = FOX_COLORS[1 if is_paper else 0]
    s = scale
    d = 1 if facing >= 0 else -1

    def pt(lx: float, ly: float) -> tuple[float, float]:
        return cx + lx * s * d, ground_y - lift + ly * s

    def seg(x0: float, y0: float, x1: float, y1: float, r: float, c: tuple[int, int, int]) -> None:
        p0 = pt(x0, y0)
        p1 = pt(x1, y1)
        cv.line(p0[0], p0[1], p1[0], p1[1], c, max(1.0, r * s))

    def blob(lx: float, ly: float, r: float, c: tuple[int, int, int]) -> None:
        p = pt(lx, ly)
        cv.disc(p[0], p[1], max(0.6, r * s), c)

    def dot(lx: float, ly: float, c: tuple[int, int, int]) -> None:
        p = pt(lx, ly)
        cv.px(p[0], p[1], c)

    # Soft ground contact shadow (shrinks when jumping!)
    if shadow_col is not None:
        sh_scale = max(0.35, 1.0 - lift / max(6.0, 12.0 * s))
        sh_half = (8.5 if pose not in ('sit', 'hide') else 6.8) * s * sh_scale
        ix0 = int(round(cx - sh_half))
        ix1 = int(round(cx + sh_half))
        sy = int(round(ground_y + 0.5))
        for xx in range(ix0, ix1 + 1):
            if (xx & 1) == 0 or sh_scale > 0.72:
                cv.blend_px(xx, sy, shadow_col, 0.55 * sh_scale)

    def draw_head(hx: float, hy: float, hd: int, pitch: float = 0.0) -> None:
        """Expressive fox head with outline, cheek fluff, pink-tinted ears & snout."""
        def hp(lx: float, ly: float) -> tuple[float, float]:
            # rotate gently by pitch around head pivot
            cp, sp = math.cos(pitch), math.sin(pitch)
            rx = lx * cp - ly * sp
            ry = lx * sp + ly * cp
            return pt(hx + rx * hd, hy + ry)

        def hdisc(lx: float, ly: float, r: float, c: tuple[int, int, int]) -> None:
            p = hp(lx, ly)
            cv.disc(p[0], p[1], max(0.6, r * s), c)

        def hline(x0: float, y0: float, x1: float, y1: float, r: float, c: tuple[int, int, int]) -> None:
            p0, p1 = hp(x0, y0), hp(x1, y1)
            cv.line(p0[0], p0[1], p1[0], p1[1], c, max(1.0, r * s))

        # Ear swing from ear_perk (-1 swept back while sprinting, +1 alert forward)
        eb = -ear_perk * 1.45
        eh = 3.2 + max(0.0, ear_perk) * 0.45

        # Back ear (attached firmly to cranium)
        ear_b_tip = (0.2 + eb * 0.85, -eh - 0.35)
        hline(-0.5, -0.7, ear_b_tip[0], ear_b_tip[1], 1.75, col['o'])
        hline(-0.35, -0.75, ear_b_tip[0] * 0.9, ear_b_tip[1] + 0.55, 0.95, col['s'])
        hline(0.0, -0.95, ear_b_tip[0] * 0.85, ear_b_tip[1] + 0.85, 0.55, col['p'])

        # Cranium + cheek fluff outline pass
        hdisc(0.0, 0.0, 2.75, col['o'])
        hdisc(-0.85, 0.45, 2.15, col['o'])
        hline(1.4, 0.25, 3.85, 0.9, 1.85, col['o'])  # snout

        # Front ear (crisp white outer with dark tip + soft inner ear)
        ear_f_tip = (-1.65 + eb, -eh - 0.8)
        hline(-2.0, -0.9, ear_f_tip[0], ear_f_tip[1], 2.0, col['o'])
        hline(-1.9, -0.95, ear_f_tip[0] * 0.95, ear_f_tip[1] + 0.65, 1.15, col['h'])
        hline(-1.55, -1.1, ear_f_tip[0] * 0.82, ear_f_tip[1] + 1.0, 0.65, col['p'])
        p_tip_f = hp(ear_f_tip[0], ear_f_tip[1])
        p_tip_b = hp(ear_b_tip[0], ear_b_tip[1])
        cv.px(p_tip_f[0], p_tip_f[1], col['k'])
        cv.px(p_tip_b[0], p_tip_b[1], col['k'])

        # Soft snow fur fills
        hdisc(0.0, 0.0, 2.2, col['w'])
        hdisc(-0.75, 0.35, 1.7, col['w'])
        hdisc(-0.15, -0.8, 1.55, col['h'])  # forehead highlight
        hdisc(-0.55, 0.95, 1.25, col['e'])  # lower cheek shadow
        hline(1.2, 0.3, 3.45, 0.9, 1.25, col['h'])  # snout bridge
        hdisc(1.2, 1.05, 0.9, col['s'])

        # Cute dark button nose
        pn = hp(3.85, 0.85)
        cv.disc(pn[0], pn[1], max(0.55, 0.52 * s), col['k'])

        # Expressive eyes
        if eye_mode == 'bonk':
            for ox, oy in ((-0.2, -0.45), (0.9, -0.45), (0.35, 0.05), (-0.2, 0.5), (0.9, 0.5)):
                pe = hp(ox, oy)
                cv.px(pe[0], pe[1], col['k'])
        elif eye_mode == 'happy':
            for ox, oy in ((-0.1, 0.15), (0.45, -0.35), (1.05, 0.15)):
                pe = hp(ox, oy)
                cv.px(pe[0], pe[1], col['k'])
        elif eye_mode in ('blink', 'sleepy'):
            hline(-0.25, 0.1, 1.15, 0.1, 0.65, col['k'])
        else:
            pe = hp(0.65, -0.15)
            cv.disc(pe[0], pe[1], max(0.5, 0.55 * s), col['k'])
            pe_hi = hp(0.45, -0.45)
            if s >= 0.85:
                cv.px(pe_hi[0], pe_hi[1], col['h'])

    def draw_tail(tx: float, ty: float, wrapped: bool = False) -> None:
        """3-segment articulated fluffy plume with smooth trailing wave & white tip."""
        if wrapped:
            # Cozy curled tail tucked neatly in front of paws
            wiggle = math.sin(tail_phase) * 0.45
            seg(tx, ty, tx - 3.6, ty + 1.0 + wiggle * 0.3, 3.6, col['o'])
            seg(tx - 3.6, ty + 1.0 + wiggle * 0.3, tx - 1.2, ty + 2.2 - wiggle * 0.4, 3.9, col['o'])
            seg(tx - 1.2, ty + 2.2 - wiggle * 0.4, tx + 2.6, ty + 2.1 + wiggle * 0.25, 3.1, col['o'])
            seg(tx, ty, tx - 3.3, ty + 0.9 + wiggle * 0.3, 2.7, col['w'])
            seg(tx - 3.3, ty + 0.9 + wiggle * 0.3, tx - 1.0, ty + 2.0 - wiggle * 0.4, 3.0, col['w'])
            seg(tx - 1.0, ty + 2.0 - wiggle * 0.4, tx + 2.3, ty + 1.9 + wiggle * 0.25, 2.2, col['h'])
            seg(tx - 3.0, ty + 1.4, tx + 0.2, ty + 2.3, 1.3, col['s'])
            return

        # Flowing dynamic plume attached snugly at hip
        wave1 = math.sin(tail_phase) * (0.75 + speed_norm * 0.7)
        wave2 = math.sin(tail_phase - 0.95) * (1.2 + speed_norm * 0.95)
        wave3 = math.sin(tail_phase - 1.85) * (1.6 + speed_norm * 1.05)
        base_angle = -0.32 + speed_norm * 0.28  # streams straighter backward at high speed

        j0 = (tx + 0.9, ty + 0.2)
        j1 = (tx - 2.3 * math.cos(base_angle), ty - 2.4 * math.sin(base_angle) + wave1 * 0.5)
        j2 = (j1[0] - 2.9 * math.cos(base_angle * 0.7), j1[1] - 1.9 * math.sin(base_angle) + wave2 * 0.6)
        j3 = (j2[0] - 2.5, j2[1] - 0.7 * math.sin(base_angle) + wave3 * 0.55)

        # Outline pass
        seg(*j0, *j1, 3.3, col['o'])
        seg(*j1, *j2, 4.2, col['o'])
        seg(*j2, *j3, 3.1, col['o'])
        blob(*j3, 1.5, col['o'])
        # Mid soft underside shadow
        seg(j0[0], j0[1] + 0.55, j1[0], j1[1] + 0.6, 2.3, col['s'])
        seg(j1[0], j1[1] + 0.6, j2[0], j2[1] + 0.7, 2.9, col['s'])
        # Fluffy main fur
        seg(*j0, *j1, 2.4, col['w'])
        seg(*j1, *j2, 3.2, col['h'])
        seg(*j2, *j3, 2.3, col['h'])
        blob(*j3, 1.15, col['h'])

    def draw_leg(hip_x: float, hip_y: float, paw_x: float, paw_y: float,
                 knee_bend: float, c_fur: tuple[int, int, int]) -> None:
        mx = (hip_x + paw_x) * 0.5 + knee_bend
        my = (hip_y + paw_y) * 0.5 - abs(knee_bend) * 0.25
        seg(hip_x, hip_y, mx, my, 2.0, col['o'])
        seg(mx, my, paw_x, paw_y, 1.65, col['o'])
        seg(hip_x, hip_y, mx, my, 1.15, c_fur)
        seg(mx, my, paw_x, paw_y, 0.95, c_fur)
        # Cute dark stocking paw tip
        blob(paw_x, paw_y, 0.78, col['k'])

    # --- Pose branches ---
    if pose == 'hide':
        shiver = math.sin(tail_phase * 5.0) * 0.35
        cx_s = cx + shiver
        def hpt(lx: float, ly: float) -> tuple[float, float]:
            return cx_s + lx * s * d, ground_y - lift + ly * s
        # Curled sleepy ball tucked beneath the tree
        cv.line(*hpt(-5.2, -2.1), *hpt(3.5, -2.1), col['o'], max(1.0, 5.4 * s))
        cv.line(*hpt(-4.8, -2.2), *hpt(3.2, -2.2), col['w'], max(1.0, 4.3 * s))
        cv.line(*hpt(-3.5, -3.1), *hpt(1.8, -3.1), col['h'], max(1.0, 2.6 * s))
        draw_tail(-2.8, -1.8, wrapped=True)
        draw_head(3.8, -3.4 + breath * 0.25, 1, pitch=-0.22)
    elif pose in ('sit', 'happy'):
        bob = breath * 0.32
        # Hind haunch & neat seated chest
        blob(-2.2, -2.3, 3.1, col['o'])
        seg(-1.2, -3.2, 1.8, -6.0 + bob, 4.6, col['o'])
        blob(1.4, -5.8 + bob, 2.7, col['o'])
        # Fills
        blob(-2.1, -2.4, 2.4, col['s'])
        seg(-1.0, -3.3, 1.8, -5.9 + bob, 3.7, col['w'])
        seg(-0.1, -4.6 + bob * 0.5, 2.2, -6.0 + bob, 2.2, col['h'])  # fluffy chest ruff
        # Neat tucked front paws
        draw_leg(1.4, -3.2, 2.1, -0.4, 0.3, col['w'])
        draw_leg(2.7, -3.2, 3.4, -0.4, 0.2, col['e'])
        # Tail wrapped gracefully when calm, wagging upright when happy!
        if pose == 'happy':
            draw_tail(-3.5, -2.8, wrapped=False)
        else:
            draw_tail(-3.2, -2.4, wrapped=True)
        # Expressive head + fluffy neck bridge (zero gap when turning back!)
        hd = -1 if head_turn < 0 else 1
        h_pitch = -0.10 if head_turn < 0 else (0.04 + breath * 0.05)
        hx = 1.4 if hd > 0 else 0.9
        hy = -8.2 + bob
        seg(1.3, -5.8 + bob, hx, hy + 1.0, 4.0, col['o'])
        seg(1.3, -5.8 + bob, hx, hy + 1.0, 3.0, col['w'])
        draw_head(hx, hy, hd, pitch=h_pitch)
    elif pose == 'crouch':
        # Playful anticipation crouch right before leaping!
        draw_leg(-3.6, -2.6, -5.1, -0.4, -0.9, col['s'])
        draw_leg(3.4, -2.3, 5.2, -0.4, 0.8, col['s'])
        draw_tail(-3.8, -3.5, wrapped=False)
        seg(-4.2, -3.3, 3.4, -2.6, 4.5, col['o'])
        seg(-4.0, -3.4, 3.2, -2.7, 3.5, col['w'])
        seg(0.0, -3.8, 3.4, -3.0, 2.2, col['h'])
        seg(2.4, -3.0, 4.3, -4.4, 3.4, col['o'])
        seg(2.4, -3.0, 4.3, -4.4, 2.4, col['w'])
        draw_leg(-2.8, -2.5, -4.3, -0.4, -0.7, col['w'])
        draw_leg(2.2, -2.3, 4.4, -0.4, 0.6, col['w'])
        draw_head(4.6, -4.7, 1, pitch=0.12)
    elif pose == 'brake':
        # Cute skid-stop leaning back on front paws!
        draw_leg(-3.6, -2.8, -5.2, -0.3, -0.8, col['s'])
        draw_leg(3.0, -2.8, 5.6, -0.3, 0.9, col['s'])
        draw_tail(-3.9, -3.9, wrapped=False)
        seg(-4.1, -3.2, 2.8, -4.6, 4.4, col['o'])
        seg(-3.9, -3.3, 2.6, -4.7, 3.4, col['w'])
        seg(-0.5, -4.1, 2.9, -5.2, 2.1, col['h'])
        seg(2.0, -4.8, 3.9, -6.9, 3.6, col['o'])
        seg(2.0, -4.8, 3.9, -6.9, 2.6, col['h'])
        draw_leg(-2.6, -2.6, -4.0, -0.3, -0.5, col['w'])
        draw_leg(2.0, -3.2, 4.7, -0.3, 0.8, col['w'])
        draw_head(4.2, -7.2, 1, pitch=-0.16)
    else:
        # Dynamic 4-phase run / walk / leap cycle!
        p = gait_phase
        if pose == 'leap':
            stretch = 1.65
            arch = -0.35
            f_near = (5.8, -2.2)
            f_far = (4.6, -1.3)
            h_near = (-6.2, -1.8)
            h_far = (-4.8, -1.0)
            pitch = body_pitch
        elif pose == 'walk':
            stretch = 0.0
            arch = math.sin(p * 2.0) * 0.25
            h_near = (-3.6 + math.sin(p) * 2.2, -0.4 - max(0.0, math.cos(p)) * 1.1)
            h_far = (-3.0 + math.sin(p + math.pi) * 2.2, -0.4 - max(0.0, math.cos(p + math.pi)) * 1.1)
            f_near = (3.4 + math.sin(p + math.pi * 0.8) * 2.2, -0.4 - max(0.0, math.cos(p + math.pi * 0.8)) * 1.1)
            f_far = (2.8 + math.sin(p - math.pi * 0.2) * 2.2, -0.4 - max(0.0, math.cos(p - math.pi * 0.2)) * 1.1)
            pitch = body_pitch + math.sin(p * 2.0) * 0.04
        else:
            # Lively fox bounding gallop! (gather -> push -> air stretch -> land)
            stretch = math.sin(p - 0.5) * 1.45 * max(0.45, speed_norm)
            arch = -math.sin(p - 0.5) * 0.75 * max(0.4, speed_norm)
            pitch = body_pitch + math.cos(p) * 0.14 * max(0.4, speed_norm)
            h_near = (-3.8 - stretch * 0.8 + math.sin(p) * 2.8, -0.5 - max(0.0, math.cos(p)) * 1.8)
            h_far = (-3.0 - stretch * 0.7 + math.sin(p + 0.65) * 2.6, -0.5 - max(0.0, math.cos(p + 0.65)) * 1.6)
            f_near = (3.5 + stretch * 0.8 + math.sin(p + 2.55) * 2.9, -0.5 - max(0.0, math.cos(p + 2.55)) * 1.9)
            f_far = (2.7 + stretch * 0.7 + math.sin(p + 3.2) * 2.7, -0.5 - max(0.0, math.cos(p + 3.2)) * 1.6)

        hip_x = -3.8 - stretch * 0.55
        hip_y = -4.2 - math.sin(pitch) * 1.8
        sh_x = 3.2 + stretch * 0.55
        sh_y = -4.5 + math.sin(pitch) * 1.8
        mid_x = (hip_x + sh_x) * 0.5
        mid_y = (hip_y + sh_y) * 0.5 - arch

        # Far legs behind body
        draw_leg(hip_x + 0.6, hip_y + 0.6, h_far[0], h_far[1], -0.9, col['s'])
        draw_leg(sh_x - 0.4, sh_y + 0.6, f_far[0], f_far[1], 0.9, col['s'])

        # Flowing articulated tail attached right at hip
        draw_tail(hip_x - 0.4, hip_y - 0.4, wrapped=False)

        # Spine & fluffy torso (outline pass then layered snow fur)
        seg(hip_x, hip_y, mid_x, mid_y, 4.4, col['o'])
        seg(mid_x, mid_y, sh_x, sh_y, 4.6, col['o'])
        seg(hip_x, hip_y + 0.5, mid_x, mid_y + 0.55, 3.3, col['s'])
        seg(mid_x, mid_y + 0.55, sh_x, sh_y + 0.45, 3.5, col['s'])
        seg(hip_x, hip_y - 0.1, mid_x, mid_y - 0.15, 3.2, col['w'])
        seg(mid_x, mid_y - 0.15, sh_x, sh_y - 0.1, 3.4, col['w'])
        seg(mid_x, mid_y - 0.85, sh_x + 0.2, sh_y - 0.75, 2.0, col['h'])  # sunlit back highlight

        # Near legs in foreground
        draw_leg(hip_x, hip_y + 0.5, h_near[0], h_near[1], -1.0, col['w'])
        draw_leg(sh_x, sh_y + 0.5, f_near[0], f_near[1], 1.0, col['w'])

        # Expressive head bobbing slightly out of phase with body + soft neck bridge
        head_bob = math.sin(p * 2.0 - 0.7) * 0.35 if pose != 'leap' else -0.3
        seg(sh_x - 0.5, sh_y - 0.2, sh_x + 1.8, sh_y - 1.9 + head_bob, 3.5, col['o'])
        seg(sh_x - 0.5, sh_y - 0.2, sh_x + 1.8, sh_y - 1.9 + head_bob, 2.6, col['h'])
        draw_head(sh_x + 2.0, sh_y - 2.3 + head_bob, 1, pitch=pitch * 0.55)

    # Floating pixel heart when petted!
    if heart_y is not None:
        hx = int(round(cx + d * 1.5 * s))
        hy = int(round(heart_y))
        heart_col = (242, 238, 230) if not is_paper else (20, 19, 17)
        for r, row in enumerate(('##.##', '#####', '.###.', '..#..')):
            for c, ch in enumerate(row):
                if ch == '#':
                    cv.pxi(hx - 2 + c, hy + r, heart_col)


# ---------------------------------------------------------------------------
# Beautified Fox Intro Screen
# ---------------------------------------------------------------------------


class FoxIntro:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.t = 0.0
        self.title = 'NO.25  Cedar'
        self.typed_n = 0
        self.type_timer = 0.0
        self.phase = 'type'  # type -> run_in -> brake -> look_back -> crouch -> leap_out -> done
        self.phase_t = 0.0
        self.fox_x = -18.0
        self.fox_y_lift = 0.0
        self.fox_vy = 0.0
        self.fox_vx = 0.0
        self.gait = 0.0
        self.tail = 0.0
        self.puff_t = 0.0
        self.paw_t = 0.0
        self.breath_t = 0.0
        self.puffs: list[dict] = []
        self.prints: list[dict] = []
        self.breaths: list[dict] = []
        self.flakes = [
            [random.uniform(0, w), random.uniform(0, h), random.uniform(5.0, 16.0), random.uniform(0, 6.28),
             random.random() < 0.25]
            for _ in range(max(45, w))
        ]
        self.stars = [
            (random.uniform(0, w), random.uniform(1, h * 0.48), random.uniform(0, 6.28))
            for _ in range(max(18, w // 3))
        ]

    def resize(self, w: int, h: int) -> None:
        self.w, self.h = w, h

    @property
    def done(self) -> bool:
        return self.phase == 'done'

    def _spawn_puff(self, x: float, y: float, vx: float, vy: float, big: bool = False) -> None:
        self.puffs.append({'x': x, 'y': y, 'vx': vx, 'vy': vy, 'life': random.uniform(0.38, 0.72), 'big': big})

    def update(self, dt: float) -> None:
        self.t += dt
        self.phase_t += dt
        self.tail += dt * 7.5
        w, h = self.w, self.h
        ground_y = min(h - 6, int(h * 0.76))
        scale = max(0.9, min(1.55, w / 86.0))
        target_x = w * 0.50

        # Falling parallax snow
        for f in self.flakes:
            f[1] += f[2] * dt
            f[0] += math.sin(self.t * 1.1 + f[3]) * 2.2 * dt
            if f[0] < 0:
                f[0] += w
            elif f[0] >= w:
                f[0] -= w
            if f[1] >= h:
                f[1] = -1
                f[0] = random.uniform(0, w)

        # Phase state machine
        if self.phase == 'type':
            self.type_timer += dt
            if self.type_timer >= 0.085:
                self.type_timer = 0.0
                if self.typed_n < len(self.title):
                    self.typed_n += 1
                elif self.phase_t > 0.35:
                    self.phase = 'run_in'
                    self.phase_t = 0.0
                    self.fox_x = -14.0 * scale
                    self.fox_vx = max(38.0, w * 0.44)
        elif self.phase == 'run_in':
            dist = target_x - self.fox_x
            # Smooth ease-out deceleration as fox approaches the center!
            desired_v = max(16.0, min(max(44.0, w * 0.48), dist * 1.9 + 10.0))
            self.fox_vx += (desired_v - self.fox_vx) * min(1.0, dt * 6.5)
            self.fox_x += self.fox_vx * dt
            speed_n = min(1.0, self.fox_vx / max(32.0, w * 0.38))
            self.gait += dt * (8.5 + speed_n * 8.5)
            self.fox_y_lift = max(0.0, math.sin(self.gait - 0.5)) * (2.6 * scale * speed_n)

            self.puff_t -= dt
            if self.puff_t <= 0 and self.fox_y_lift < 1.2 * scale:
                self._spawn_puff(self.fox_x - 4.2 * scale, ground_y - 0.5, -10 - random.uniform(0, 12),
                                 -6 - random.uniform(0, 8), random.random() < 0.3)
                self.puff_t = 0.09
            self.paw_t -= dt
            if self.paw_t <= 0 and 4 < self.fox_x < w - 4:
                self.prints.append({'x': self.fox_x - 2.0 * scale, 'y': ground_y + 1, 'life': 4.5})
                self.paw_t = 0.14

            if dist <= 6.5 * scale:
                self.phase = 'brake'
                self.phase_t = 0.0
                self.fox_y_lift = 0.0
                # Burst of snow spray from front paws braking!
                for _ in range(9):
                    self._spawn_puff(
                        self.fox_x + 4.5 * scale + random.uniform(-2, 2),
                        ground_y - 0.8,
                        random.uniform(6, 22),
                        random.uniform(-16, -5),
                        random.random() < 0.4,
                    )
        elif self.phase == 'brake':
            self.fox_vx *= math.exp(-dt * 7.0)
            self.fox_x += self.fox_vx * dt
            self.tail += dt * 4.0
            if self.phase_t > 0.36:
                self.phase = 'look_back'
                self.phase_t = 0.0
        elif self.phase == 'look_back':
            # Calmly sits, wraps tail, looks back over shoulder, blinks twice, gentle warm breath!
            self.breath_t -= dt
            if self.breath_t <= 0 and 0.25 < self.phase_t < 1.75:
                self.breaths.append({
                    'x': self.fox_x - 2.6 * scale,
                    'y': ground_y - 8.2 * scale,
                    'vx': -2.5 + random.uniform(-1.0, 1.0),
                    'vy': -5.0 - random.uniform(0, 2.0),
                    'life': 0.9,
                })
                self.breath_t = 0.72
            if self.phase_t > 2.05:
                self.phase = 'crouch'
                self.phase_t = 0.0
        elif self.phase == 'crouch':
            # Joyful anticipation crouch + quick tail wag before springing off!
            self.tail += dt * 11.0
            if self.phase_t > 0.30:
                self.phase = 'leap_out'
                self.phase_t = 0.0
                self.fox_vx = max(46.0, w * 0.50)
                self.fox_vy = 22.0 * scale
                self.fox_y_lift = 0.8
                for _ in range(11):
                    self._spawn_puff(
                        self.fox_x - 2.0 * scale + random.uniform(-4, 4),
                        ground_y - 0.5,
                        random.uniform(-22, -4),
                        random.uniform(-18, -6),
                        random.random() < 0.45,
                    )
        elif self.phase == 'leap_out':
            self.fox_x += self.fox_vx * dt
            self.fox_vy -= 62.0 * scale * dt
            self.fox_y_lift += self.fox_vy * dt
            if self.fox_y_lift <= 0:
                self.fox_y_lift = 0.0
                if self.fox_vy < -6.0:
                    # Smooth follow-up bounding hop right off the screen!
                    self.fox_vy = 18.0 * scale
                    for _ in range(5):
                        self._spawn_puff(self.fox_x - 3 * scale, ground_y - 0.5,
                                         random.uniform(-16, -6), random.uniform(-12, -5))
                    self.prints.append({'x': self.fox_x, 'y': ground_y + 1, 'life': 3.5})
            self.gait += dt * 15.0
            if self.fox_x > w + 18 * scale:
                self.phase = 'done'

        # Update puffs, breath & pawprints
        for p in self.puffs[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['vy'] += 28.0 * dt
            p['vx'] *= math.exp(-dt * 2.2)
            p['life'] -= dt
            if p['life'] <= 0:
                self.puffs.remove(p)

        for b in self.breaths[:]:
            b['x'] += b['vx'] * dt
            b['y'] += b['vy'] * dt
            b['life'] -= dt
            if b['life'] <= 0:
                self.breaths.remove(b)

        for pr in self.prints[:]:
            pr['life'] -= dt
            if pr['life'] <= 0:
                self.prints.remove(pr)

    def render(self, cv: PixelCanvas, is_paper: bool = False) -> None:
        pal = PALETTE_PAPER if is_paper else PALETTE_INK
        w, h = self.w, self.h
        ground_y = min(h - 6, int(h * 0.76))
        scale = max(0.9, min(1.55, w / 86.0))

        # Subtle night sky gradient
        for y in range(h):
            if is_paper:
                c = pal[0] if y < ground_y - 12 else pal[1]
            else:
                t = y / max(1, h - 1)
                c = (int(9 + t * 18), int(10 + t * 17), int(12 + t * 16))
            base = y * w
            for x in range(w):
                cv.pixels[base + x] = c

        # Twinkling stars
        for sx, sy, sp in self.stars:
            tw = 0.5 + 0.5 * math.sin(self.t * 1.6 + sp)
            if tw > 0.35:
                cv.px(sx, sy, pal[5 if tw > 0.82 else 2])

        # Soft snow horizon ridge
        for x in range(w):
            ridge = ground_y + math.sin(x * 0.08) * 1.2 + math.cos(x * 0.21) * 0.6
            ir = int(round(ridge))
            for y in range(ir, h):
                if y == ir:
                    cv.pxi(x, y, pal[7])
                elif y == ir + 1:
                    cv.pxi(x, y, pal[5])
                else:
                    cv.pxi(x, y, pal[2 if ((x * 5 + y * 17) % 13 == 0) else 1])

        # Fading fox pawprints stamped into snowdrift
        for pr in self.prints:
            a = min(1.0, pr['life'] / 2.2)
            cv.blend_px(pr['x'], pr['y'], pal[3], a * 0.85)
            cv.blend_px(pr['x'] + 2, pr['y'], pal[3], a * 0.65)

        # Parallax falling snow (background layer)
        for sx, sy, sv, sp, big in self.flakes:
            if not big:
                cv.px(sx, sy, pal[5 if sv > 10 else 3])

        # Small crisp cedar emblem above the title!
        emblem_cx = w // 2
        emblem_top = max(3, int(h * 0.14))
        star_tw = 0.5 + 0.5 * math.sin(self.t * 3.0)
        cv.pxi(emblem_cx, emblem_top - 2, pal[8 if star_tw > 0.35 else 6])
        cv.pxi(emblem_cx - 1, emblem_top - 1, pal[7])
        cv.pxi(emblem_cx, emblem_top - 1, pal[8])
        cv.pxi(emblem_cx + 1, emblem_top - 1, pal[7])
        for top, th, half in ((0, 5, 3), (4, 6, 5), (8, 7, 8)):
            for i in range(th):
                hw = int(round(1 + (half - 1) * i / max(1, th - 1)))
                yy = emblem_top + top + i
                for dx in range(-hw, 0):
                    cv.pxi(emblem_cx + dx, yy, pal[5])
                for dx in range(0, hw + 1):
                    cv.pxi(emblem_cx + dx, yy, pal[4])
                if i == th - 1:
                    for dx in range(-hw, hw + 1, 2):
                        cv.pxi(emblem_cx + dx, yy, pal[8])
        cv.rect(emblem_cx - 1, emblem_top + 15, 3, 2, pal[2])
        for dx in range(-6, 7):
            cv.pxi(emblem_cx + dx, emblem_top + 17, pal[7])

        # Articulated snow fox!
        if self.phase != 'type' and self.phase != 'done':
            speed_n = min(1.0, self.fox_vx / max(32.0, w * 0.38))
            if self.phase == 'run_in':
                pose, head_turn, eye, perk, pitch = 'run', 0, 'open', -0.65, 0.0
            elif self.phase == 'brake':
                pose, head_turn, eye, perk, pitch = 'brake', 0, 'open', 0.85, 0.0
            elif self.phase == 'look_back':
                # Turn head back after a tiny beat, blink softly, ear twitch!
                turning = self.phase_t > 0.22
                blinking = (0.72 < self.phase_t < 0.86) or (1.42 < self.phase_t < 1.54)
                ear_twitch = 0.25 if (1.05 < self.phase_t < 1.22) else 0.0
                pose = 'sit'
                head_turn = -1 if turning else 0
                eye = 'blink' if blinking else 'open'
                perk = 0.75 + ear_twitch
                pitch = 0.0
            elif self.phase == 'crouch':
                pose, head_turn, eye, perk, pitch = 'crouch', 0, 'happy', 0.9, 0.0
            else:
                pose = 'leap' if self.fox_y_lift > 1.2 * scale else 'run'
                head_turn, eye, perk = 0, 'open', -0.5
                pitch = max(-0.28, min(0.32, self.fox_vy / (28.0 * scale) * 0.28))

            draw_articulated_fox(
                cv,
                self.fox_x,
                ground_y,
                scale,
                1,
                is_paper=is_paper,
                pose=pose,
                gait_phase=self.gait,
                tail_phase=self.tail,
                head_turn=head_turn,
                eye_mode=eye,
                ear_perk=perk,
                body_pitch=pitch,
                lift=self.fox_y_lift,
                speed_norm=speed_n,
                breath=math.sin(self.t * 3.1),
                shadow_col=pal[3],
            )

        # Warm cold-night breath puffs
        for b in self.breaths:
            a = max(0.0, b['life'] / 0.9) * 0.72
            cv.blend_px(b['x'], b['y'], pal[8], a)
            if b['life'] < 0.55:
                cv.blend_px(b['x'] - 1, b['y'] - 1, pal[7], a * 0.6)

        # Kicked snow puffs
        for p in self.puffs:
            cv.px(p['x'], p['y'], pal[8 if p['life'] > 0.28 else 6])
            if p['big'] and p['life'] > 0.22:
                cv.px(p['x'] + 1, p['y'], pal[7])

        # Foreground bright snow flakes
        for sx, sy, sv, sp, big in self.flakes:
            if big:
                cv.px(sx, sy, pal[8])

        # Crisp typewriter title + subtle skip hint
        title_row = max(2, min(cv.rows - 4, (emblem_top + 22) // 2))
        cursor = '█' if int(self.t * 2.5) % 2 == 0 else ' '
        text = self.title[:self.typed_n] + cursor
        cv.put_text_center(title_row, text, pal[8], pal[0] if not is_paper else pal[1])
        hint_row = cv.rows - 1
        cv.put_text_center(hint_row, 'press any key to skip', pal[4], pal[1])


# ---------------------------------------------------------------------------
# Main Interactive Cedar Winter World
# ---------------------------------------------------------------------------


class CedarGame:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        cols, rows = shutil.get_terminal_size((100, 32))
        color_mode = self._detect_color_mode()
        self.cv = PixelCanvas(cols, rows, color_mode=color_mode)

        # Core visual state
        mode_map = {'pixel': 0, 'bayer': 1, 'wire': 2}
        self.mode_idx = mode_map.get(args.mode, 0)
        self.is_paper = bool(args.paper)
        self.theme_t = -1.0
        self.auto_spin = bool(args.screensaver)
        self.show_orbit = False
        self.show_scan = False
        self.show_clock = bool(args.clock)
        self.show_help = False
        self.screensaver_mode = bool(args.screensaver)
        self.idle_screensaver = False
        self.idle_time = 0.0
        self.hud_hide_at = 0.0

        # Tree kinematics
        self.angle = 0.72
        self.vel = 0.0
        self.time = 0.0
        self.wind = 0.0
        self.gust_left = 0.0
        self.gust_wait = random.uniform(35.0, 65.0)
        self.blow_tick = 0.0
        self.scan_y = 0.0
        self.scan_dir = 1.0
        self.lantern_lit = True
        self.shake_amp = 0.0
        self.shake_phase = 0.0
        self.shake_freq = 32.0
        self.shake_pow = 1.35
        self.squish = 0.0
        self.squish_vel = 0.0

        # Toast
        self.toast = ''
        self.toast_timer = 0.0

        # Snow & lights
        self.tier_count = 6
        self.snow_cols = 32
        self.snow_map = [0.18 + (0.5 + 0.5 * math.sin(i * 1.63)) * 0.22 for i in range(self.tier_count * self.snow_cols)]
        self.lights = [
            (0.12 + ((i * 0.173) % 0.80), (i * 2.399963) % (math.pi * 2), i * 0.82, 1.3 + (i % 5) * 0.42)
            for i in range(28)
        ]

        # Dynamic layout geometry (computed on init & resize)
        self.w = self.cv.w
        self.h = self.cv.h
        self.cx = self.w // 2
        self.ground_y = self.h - 10
        self.tree_top = 10
        self.tree_bot = self.ground_y - 6
        self.trunk_top = self.tree_bot - 1
        self.trunk_bot = self.ground_y - 1
        self.tree_scale = 1.0
        self.shelf_hinge_x = self.w - 3
        self.shelf_hinge_y = self.ground_y - 16
        self.shelf_len = 24
        self.stick_home_x = self.shelf_hinge_x - self.shelf_len + 2
        self.stick_h = 15

        # Ground snow heightmap
        self.ground_snow: list[float] = []
        self.melting = False

        # Background stars & particles
        self.bg_stars: list[tuple[float, float, float]] = []
        self.flakes: list[list[float]] = []
        self.puffs: list[dict] = []
        self.paw_prints: list[dict] = []

        # Interactive objects
        self.snowballs: list[dict] = []
        self.next_ball_id = 1
        self.snowmen: list[dict] = []
        self.sky_particles: list[dict] = []
        self.sky_text_active = False
        self.sky_age = 0.0

        # Hinged wooden shelf & removable prop stick
        self.shelf_angle = 0.0
        self.shelf_ang_vel = 0.0
        self.shelf_max_angle = 0.56
        self.stick = {'x': 0.0, 'y': 0.0, 'propped': True, 'on_ground': False, 'vx': 0.0, 'vy': 0.0}

        # 8 ornaments (4 perched on the hinged shelf!)
        self.items = [
            {'id': 0, 'type': 'bauble',    'name': 'Bauble', 'on_tree': True,  'rel_y': 0.30, 'rel_phi': 0.3,  'on_shelf': False, 'shelf_u': 0.0, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': False},
            {'id': 1, 'type': 'prism',     'name': 'Prism', 'on_tree': False, 'rel_y': 0.52, 'rel_phi': 1.2,  'on_shelf': True,  'shelf_u': 0.82, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': False},
            {'id': 2, 'type': 'ribbonL',   'name': 'Ribbon', 'on_tree': True,  'rel_y': 0.62, 'rel_phi': -0.8, 'on_shelf': False, 'shelf_u': 0.0, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': False},
            {'id': 3, 'type': 'bow',       'name': 'Bow', 'on_tree': True,  'rel_y': 0.44, 'rel_phi': 2.5,  'on_shelf': False, 'shelf_u': 0.0, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': False},
            {'id': 4, 'type': 'bell',      'name': 'Bell', 'on_tree': False, 'rel_y': 0.72, 'rel_phi': 0.0,  'on_shelf': True,  'shelf_u': 0.60, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': False},
            {'id': 5, 'type': 'snowflake', 'name': 'Snowflake', 'on_tree': False, 'rel_y': 0.24, 'rel_phi': -1.9, 'on_shelf': True,  'shelf_u': 0.38, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': False},
            {'id': 6, 'type': 'star',      'name': 'Star', 'on_tree': False, 'rel_y': 0.80, 'rel_phi': 1.8,  'on_shelf': True,  'shelf_u': 0.16, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': False},
            {'id': 7, 'type': 'ribbonR',   'name': 'Streamer', 'on_tree': False, 'rel_y': 0.56, 'rel_phi': -2.7, 'on_shelf': False, 'shelf_u': 0.0, 'shelf_v': 0.0, 'x': 0.0, 'y': 0.0, 'vx': 0.0, 'vy': 0.0, 'on_ground': True},
        ]

        # Living snow fox inside main scene
        self.fox = {
            'x': 0.0,
            'y': 0.0,
            'vx': 0.0,
            'vy': 0.0,
            'dir': -1,
            'state': 'idle',  # idle | walk | chase | hide | happy | bonk
            'state_timer': 2.0,
            'target_x': 0.0,
            'gait': 0.0,
            'tail': 0.0,
            'happy_timer': 0.0,
            'bonk_timer': 0.0,
            'heart_timer': 0.0,
            'heart_y': 0.0,
            'nudge_cd': 0.0,
            'bored_timer': 0.0,
            'paw_t': 0.0,
            'on_ground': True,
        }

        # Mouse drag, throw velocity & hover reticle state
        self.drag_mode = 'idle'  # idle | tree | snow | ball | item | stick | snowman
        self.drag_obj: dict | None = None
        self.drag_last_x = 0.0
        self.drag_last_y = 0.0
        self.drag_start_x = 0.0
        self.drag_start_y = 0.0
        self.drag_off_x = 0.0
        self.drag_off_y = 0.0
        self.drag_px = 0.0
        self.drag_py = 0.0
        self.drag_moved = False
        self.stick_start: dict | None = None
        self.roll_accum = 0.0
        self.roll_pool = 0.0
        self.rolling_ball: dict | None = None
        self.last_dry_toast = -10.0
        self.last_ptr_x = 0.0
        self.last_ptr_y = 0.0
        self.last_ptr_t = 0.0
        self.throw_vx = 0.0
        self.throw_vy = 0.0
        self.hover_ball: dict | None = None
        self.hover_item: dict | None = None
        self.hover_snowman: dict | None = None
        self.hover_stick = False
        self.hover_shelf = False
        self.brush_trail: list[dict] = []

        # Intro overlay
        play_intro = (not args.no_intro) and (not args.screensaver or args.intro)
        if args.demo_fox:
            play_intro = True
        self.intro: FoxIntro | None = FoxIntro(self.w, self.h) if play_intro else None

        self._apply_layout(cols, rows, reset_world=True)

    @staticmethod
    def _detect_color_mode() -> str:
        if os.environ.get('NO_COLOR'):
            return 'mono'
        ct = os.environ.get('COLORTERM', '').lower()
        term = os.environ.get('TERM', '').lower()
        if 'truecolor' in ct or '24bit' in ct or 'kitty' in term or 'alacritty' in term or 'xterm' in term:
            return 'truecolor'
        if '256color' in term:
            return '256'
        return 'truecolor' if sys.stdout.isatty() else 'mono'

    def _apply_layout(self, cols: int, rows: int, reset_world: bool = False) -> None:
        self.cv.resize(cols, rows)
        self.w = self.cv.w
        self.h = self.cv.h
        self.cx = self.w // 2
        self.ground_y = self.h - (6 if self.screensaver_mode else 7)
        # Keep the tree well-proportioned across 80x24 through 200x60 terminals
        tree_h = max(20, min(58, int(self.ground_y * 0.72)))
        self.tree_bot = self.ground_y - max(4, int(tree_h * 0.16))
        self.tree_top = max(5, self.tree_bot - tree_h)
        self.trunk_top = self.tree_bot - 1
        self.trunk_bot = self.ground_y - 1
        self.tree_scale = tree_h / 44.0
        self.scan_y = (self.tree_top + self.tree_bot) * 0.5

        # Hinged wooden shelf hugging right edge
        self.shelf_hinge_x = self.w - 3
        self.shelf_len = max(16, min(32, int(self.w * 0.22)))
        self.stick_h = max(10, min(18, int(self.ground_y * 0.26)))
        self.shelf_hinge_y = self.ground_y - self.stick_h
        self.stick_home_x = self.shelf_hinge_x - self.shelf_len + 2
        if self.stick['propped'] or reset_world:
            self.stick['x'] = float(self.stick_home_x)
            self.stick['y'] = float(self.shelf_hinge_y + self.stick_h * 0.5)
            self.stick['propped'] = True
            self.stick['on_ground'] = False

        # Ground snowdrift
        if reset_world or len(self.ground_snow) != self.w:
            old = self.ground_snow
            self.ground_snow = []
            for x in range(self.w):
                if old:
                    src = int(x / max(1, self.w) * len(old))
                    self.ground_snow.append(old[min(len(old) - 1, src)])
                else:
                    d = abs(x - self.cx) / max(1.0, self.w * 0.48)
                    val = max(1.2, (2.5 - d * 0.65) * (0.9 + 0.25 * math.sin(x * 0.15) + 0.12 * math.cos(x * 0.34)))
                    self.ground_snow.append(val)

        # Stars & snowfall
        self.bg_stars = [
            (random.uniform(1, self.w - 2), random.uniform(1, max(4, self.ground_y * 0.68)), random.uniform(0, 6.28))
            for _ in range(max(24, self.w // 2))
        ]
        n_flakes = max(45, min(160, int(self.w * 0.9)))
        self.flakes = [
            [random.uniform(0, self.w), random.uniform(0, max(2, self.ground_y - 2)),
             random.uniform(5.0, 12.5), random.uniform(-2.0, 2.0), random.uniform(0, 6.28),
             1 if random.random() < 0.18 else 0]
            for _ in range(n_flakes)
        ]

        # Place foreground & shelf ornaments neatly
        if reset_world:
            self.fox['x'] = min(self.w - 14.0, self.cx + max(18.0, self.w * 0.22))
            self.fox['y'] = float(self.ground_y - 1)
            self.fox['target_x'] = max(14.0, self.cx - 18.0)
            for it in self.items:
                if it['on_shelf']:
                    dist = it['shelf_u'] * self.shelf_len
                    it['x'] = self.shelf_hinge_x - math.cos(self.shelf_angle) * dist
                    it['y'] = self.shelf_hinge_y + math.sin(self.shelf_angle) * dist - 2.0
                elif not it['on_tree']:
                    lx_g, _ = self.lantern_pos()
                    it['x'] = min(self.cx - 14.0, lx_g + 8.0)
                    it['y'] = float(self.ground_y - 1)
        else:
            self.fox['x'] = max(8.0, min(self.w - 8.0, self.fox['x']))
            if self.fox['on_ground']:
                self.fox['y'] = float(self.ground_y - 1)
            for it in self.items:
                if it['on_shelf']:
                    dist = it['shelf_u'] * self.shelf_len
                    it['x'] = self.shelf_hinge_x - math.cos(self.shelf_angle) * dist
                    it['y'] = self.shelf_hinge_y + math.sin(self.shelf_angle) * dist - 2.0

        if self.intro:
            self.intro.resize(self.w, self.h)

    def show_toast(self, msg: str, dur: float = 2.0) -> None:
        if self.screensaver_mode or self.idle_screensaver:
            return
        self.toast = msg
        self.toast_timer = dur

    def wake_from_idle(self) -> None:
        self.idle_time = 0.0
        if self.idle_screensaver:
            self.idle_screensaver = False

    def trigger_gust(self, dur: float | None = None) -> None:
        if dur is not None:
            self.gust_left = dur
        elif self.gust_left <= 0:
            self.gust_left = random.uniform(4.0, 8.0)
        self.show_toast('Wind rising · Snow flurry')

    def toggle_theme(self) -> None:
        if self.theme_t < 0:
            self.theme_t = 0.0

    def cycle_mode(self) -> None:
        self.mode_idx = (self.mode_idx + 1) % len(MODES)
        self.show_toast(f'Texture · {MODES[self.mode_idx]}')

    def toggle_lantern(self) -> None:
        self.lantern_lit = not self.lantern_lit
        self.show_toast('Lantern · Lit' if self.lantern_lit else 'Lantern · Out')

    def toggle_shelf(self) -> None:
        if self.stick['propped']:
            self.stick['propped'] = False
            self.stick['on_ground'] = False
            self.stick['vx'] = -18.0
            self.stick['vy'] = -12.0
            self.show_toast('Stick pulled · Shelf tilts')
        else:
            self.restore_shelf()

    def restore_shelf(self) -> None:
        self.stick['x'] = float(self.stick_home_x)
        self.stick['y'] = float(self.shelf_hinge_y + self.stick_h * 0.5)
        self.stick['propped'] = True
        self.stick['on_ground'] = False
        self.stick['vx'] = 0.0
        self.stick['vy'] = 0.0
        self.shelf_ang_vel = -2.4
        self.show_toast('Shelf restored · Stick in place')

    def spawn_puff(self, x: float, y: float, vx: float, vy: float, amt: float = 0.0) -> None:
        if len(self.puffs) > 220:
            if amt > 0:
                self.deposit_snow(x, amt)
            return
        self.puffs.append({
            'x': x, 'y': y, 'vx': vx, 'vy': vy, 'amt': amt,
            'life': random.uniform(0.65, 1.25), 'big': random.random() < 0.24,
        })

    # --- Tree geometry ---

    def tier_metrics(self, y: float, phi: float) -> tuple[float, int, float, float]:
        span = max(1.0, self.tree_bot - self.tree_top)
        t = max(0.0, min(1.0, (y - self.tree_top) / span))
        lobes = 7
        lobe_off = math.cos(phi * lobes + t * 4.8) * 0.5 + 0.5
        tc = t * self.tier_count + lobe_off * 0.34
        tier = min(self.tier_count - 1, int(tc))
        local_t = tc - tier
        env = (1.6 + (t ** 0.88) * 20.5) * self.tree_scale
        flare = 0.62 + 0.42 * math.sin(local_t * math.pi * 0.56)
        n_lobes = 6 + (tier % 3)
        lobe_wave = 0.80 + 0.20 * math.cos(phi * n_lobes + tier * 1.15)
        fine = 0.93 + 0.07 * math.sin(phi * n_lobes * 2 + y * 0.9)
        return t, tier, local_t, env * flare * lobe_wave * fine

    def tree_radius(self, y: float, phi: float = 0.0) -> float:
        if y < self.tree_top or y > self.tree_bot:
            return 0.0
        return self.tier_metrics(y, phi)[3]

    def shake_x(self, y: float) -> int:
        if abs(self.shake_amp) < 0.04:
            return 0
        h_norm = max(0.0, min(1.0, (self.tree_bot - y) / max(1.0, self.tree_bot - self.tree_top)))
        return int(round(math.cos(self.shake_phase) * self.shake_amp * (h_norm ** self.shake_pow)))

    def trigger_tree_shake(self, power: float = 2.4, impact_x: float | None = None, impact_y: float | None = None) -> None:
        ix = self.cx if impact_x is None else impact_x
        iy = (self.tree_top + self.tree_bot) * 0.5 if impact_y is None else impact_y
        rel_x = ix - self.cx
        span = max(1.0, self.tree_bot - self.tree_top)
        rel_h = 1.0 - max(0.0, min(1.0, (iy - self.tree_top) / span))  # 1=top, 0=bottom
        dir_ = 1 if rel_x < -2.5 else (-1 if rel_x > 2.5 else random.choice((-1, 1)))
        if rel_h > 0.68 or abs(rel_x) <= 3.0:
            # Crown / center hit -> snappy vertical squish bounce + fast tip shiver!
            self.shake_amp = min(4.2, power * 0.9) * dir_
            self.shake_freq = 44.0
            self.shake_pow = 2.0
            self.squish_vel = 15.0
        elif rel_h < 0.32:
            # Lower skirt hit -> slow heavy full-tree sway
            self.shake_amp = min(4.8, power * 1.15) * dir_
            self.shake_freq = 18.0
            self.shake_pow = 0.85
            self.squish_vel = 7.0
        else:
            # Side flank hit -> directional elastic whip-bend!
            self.shake_amp = min(5.0, power * 1.3) * dir_
            self.shake_freq = 28.0
            self.shake_pow = 1.35
            self.squish_vel = 4.5
        self.shake_phase = 0.0
        self.sweep_at(ix, iy, 0.36, 14.0)
        for _ in range(10):
            self.spawn_puff(
                ix + random.uniform(-8, 8),
                iy + random.uniform(-5, 5),
                dir_ * 6 + random.uniform(-14, 14),
                random.uniform(-14, -5),
            )

    def get_snow_level(self, tier: int, phi: float) -> float:
        p = phi % (math.pi * 2)
        col = int((p / (math.pi * 2)) * self.snow_cols) % self.snow_cols
        return self.snow_map[tier * self.snow_cols + col]

    def sweep_at(self, vx: float, vy: float, strength: float = 0.28, radius: float = 11.0) -> float:
        removed = 0.0
        span = max(1.0, self.tree_bot - self.tree_top)
        for tier in range(self.tier_count):
            ty0 = self.tree_top + (tier / self.tier_count) * span
            ty1 = self.tree_top + ((tier + 1) / self.tier_count) * span
            if vy + radius < ty0 or vy - radius > ty1:
                continue
            sy = (ty0 + ty1) * 0.5
            for col in range(self.snow_cols):
                phi = ((col + 0.5) / self.snow_cols) * math.pi * 2
                rot = phi + self.angle
                if math.cos(rot) < -0.25:
                    continue
                sx = self.cx + math.sin(rot) * self.tree_radius(sy, phi)
                dist = math.hypot(sx - vx, sy - vy)
                if dist < radius:
                    idx = tier * self.snow_cols + col
                    prev = self.snow_map[idx]
                    if prev > 0.02:
                        cut = min(prev, strength * 1.4 * (1.0 - (dist / radius) * 0.55))
                        self.snow_map[idx] -= cut
                        removed += cut
                        self.spawn_puff(
                            sx, sy,
                            (sx - vx) * 0.35 + random.uniform(-6, 6) + self.wind * 12,
                            random.uniform(-8, -2),
                            amt=cut * 2.2,
                        )
        return removed

    # --- Ground snow conservation ---

    def harvest_ground_snow(self, cx: float, radius_px: int, max_take: float) -> float:
        icx = int(round(cx))
        got = 0.0
        for dx in range(-radius_px, radius_px + 1):
            x = icx + dx
            if 0 <= x < self.w and self.ground_snow[x] >= 0.9:
                wt = 1.0 - abs(dx) / (radius_px + 1.5)
                take = min(self.ground_snow[x], max_take * wt)
                self.ground_snow[x] -= take
                if self.ground_snow[x] < 0.9:
                    self.ground_snow[x] = 0.0
                got += take
        return got

    def deposit_snow(self, x: float, amount: float) -> None:
        c = max(4, min(self.w - 5, int(round(x))))
        n = max(2, min(14, int(round(math.sqrt(max(0.1, amount))))))
        for dx in range(-n, n + 1):
            xx = c + dx
            if 0 <= xx < self.w:
                add = amount * (n + 1 - abs(dx)) / ((n + 1) * (n + 1))
                self.ground_snow[xx] = min(6.2, self.ground_snow[xx] + add)

    def relax_ground_snow(self) -> None:
        gs = self.ground_snow
        for x in range(1, self.w - 1):
            dl = gs[x] - gs[x - 1]
            if dl > 1.5:
                m = dl * 0.14
                gs[x] -= m
                gs[x - 1] += m
            dr = gs[x] - gs[x + 1]
            if dr > 1.5:
                m = dr * 0.14
                gs[x] -= m
                gs[x + 1] += m

    def max_ball_r(self) -> float:
        return max(9.5, min(14.0, 11.5 * self.tree_scale))

    def grow_ball(self, b: dict, got: float) -> None:
        b['mass'] += got
        b['r'] = min(self.max_ball_r(), math.sqrt(2.2 * 2.2 + b['mass'] * 0.52))

    def roll_ball(self, b: dict, target_x: float) -> float:
        goal = max(6.0, min(self.w - 6.0, target_x))
        moved = 0.0
        while abs(goal - b['x']) > 0.05:
            dx = max(-1.0, min(1.0, goal - b['x']))
            if self.shelf_overlap(b['x'] + dx, b['r'])[0] > self.shelf_overlap(b['x'], b['r'])[0] + 0.01:
                break
            b['x'] += dx
            moved += abs(dx)
            b['rot'] += dx / max(1.8, b['r'])
            got = self.harvest_ground_snow(b['x'], max(2, int(b['r'] * 0.5)), 0.35 * abs(dx))
            if got > 0:
                self.grow_ball(b, got)
        b['y'] = self.ground_y - b['r'] + 0.5
        return moved

    # --- Hinged wooden shelf collision helpers (exact parity with web!) ---

    def collide_shelf(self, o: dict, cy: float, r: float) -> dict | None:
        c = math.cos(self.shelf_angle)
        n = math.sin(self.shelf_angle)
        x1 = self.shelf_hinge_x - c * self.shelf_len
        y1 = self.shelf_hinge_y + n * self.shelf_len
        x2 = float(self.shelf_hinge_x)
        y2 = float(self.shelf_hinge_y)
        sx, sy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((o['x'] - x1) * sx + (cy - y1) * sy) / max(1e-6, sx * sx + sy * sy)))
        dx = o['x'] - x1 - sx * t
        dy = cy - y1 - sy * t
        dist = math.hypot(dx, dy)
        gap = r + 0.9 - dist
        if gap <= 0:
            return None
        nx = dx / dist if dist > 0.001 else 0.0
        ny = dy / dist if dist > 0.001 else -1.0
        o['x'] += nx * gap
        o['y'] += ny * gap
        vx = o.get('vx', 0.0)
        vy = o.get('vy', 0.0)
        vn = vx * nx + vy * ny
        if vn < 0:
            o['vx'] = vx - 1.25 * vn * nx
            o['vy'] = vy - 1.25 * vn * ny
        return {'nx': nx, 'ny': ny, 'speed': max(0.0, -vn)}

    def shelf_overlap(self, x: float, r: float) -> tuple[float, float]:
        y0 = self.ground_y - r + 0.5
        o = {'x': x, 'y': y0, 'vx': 0.0, 'vy': 0.0}
        self.collide_shelf(o, y0, r)
        depth = math.hypot(o['x'] - x, o['y'] - y0)
        dx = o['x'] - x
        dir_ = 1.0 if dx > 0 else (-1.0 if dx < 0 else -1.0)
        return depth, dir_

    def collide_snowman(self, sm: dict) -> dict | None:
        b_r = sm.get('body_r', 3.8)
        h_r = sm.get('head_r', 2.8)
        result = None
        for up, r in ((b_r * 0.85, b_r), (b_r * 1.7 + h_r * 0.65, h_r)):
            o = {'x': sm['x'], 'y': sm['y'] - up, 'vx': sm.get('vx', 0.0), 'vy': sm.get('vy', 0.0)}
            hit = self.collide_shelf(o, o['y'], r)
            if hit is None:
                continue
            sm['x'] = o['x']
            sm['y'] = o['y'] + up
            sm['vx'] = o['vx']
            sm['vy'] = o['vy']
            if result is None or hit['ny'] < result['ny']:
                result = hit
        return result

    # --- Interactive Toys (Easel / Wind-up Key / Mailbox / Topper Star) ---

    def toy_positions(self) -> list[dict]:
        lx, _ = self.lantern_pos()
        easel_x = max(7.0, lx - max(18.0, self.w * 0.17))
        mail_x = max(14.0, lx - max(10.0, self.w * 0.09))
        key_x = self.cx + max(5.0, int(round(3.8 * self.tree_scale)))
        return [
            {'name': 'easel',   'x': easel_x, 'y': float(self.ground_y - 4), 'r': 4.8},
            {'name': 'mailbox', 'x': mail_x,  'y': float(self.ground_y - 5), 'r': 4.5},
            {'name': 'key',     'x': float(key_x), 'y': float(self.ground_y - 2), 'r': 4.0},
            {'name': 'star',    'x': float(self.cx), 'y': float(self.tree_top - 2), 'r': 4.5},
        ]

    # --- Shared Hit Testing (used for BOTH hover reticles & clicks!) ---

    def hit_test_ball(self, px: float, py: float) -> dict | None:
        for b in reversed(self.snowballs):
            if math.hypot(px - b['x'], py - b['y']) <= max(4.2, b['r'] + 2.2):
                return b
        return None

    def hit_test_snowman(self, px: float, py: float) -> dict | None:
        for sm in reversed(self.snowmen):
            b_r = sm['body_r']
            h_r = sm['head_r']
            mid_y = sm['y'] - b_r - h_r * 0.35
            if math.hypot(px - sm['x'], py - mid_y) <= max(5.5, b_r + h_r * 0.65):
                return sm
        return None

    def hit_test_item(self, px: float, py: float) -> dict | None:
        best = None
        best_score = 1e9
        for it in self.items:
            ix, iy, iz = self.item_screen_pos(it)
            if it['on_tree'] and iz < -0.15:
                continue
            d = math.hypot(px - ix, py - iy)
            if d <= (4.2 if it['on_tree'] else 4.8):
                score = d - iz * 1.0
                if score < best_score:
                    best_score = score
                    best = it
        return best

    def hit_test_stick(self, px: float, py: float) -> bool:
        if self.stick['on_ground']:
            return abs(px - self.stick['x']) <= self.stick_h * 0.5 + 3.0 and abs(py - self.ground_y) <= 4.0
        return abs(px - self.stick['x']) <= 4.0 and abs(py - self.stick['y']) <= self.stick_h * 0.5 + 2.5

    def hit_test_tilted_shelf(self, px: float, py: float) -> bool:
        if self.stick['propped'] or self.shelf_angle < 0.08:
            return False
        if px < self.shelf_hinge_x - self.shelf_len - 2 or px > self.shelf_hinge_x + 2:
            return False
        return abs(py - self.shelf_y_at(px)) <= 5.0

    def update_hover(self, px: float, py: float) -> None:
        self.hover_ball = self.hit_test_ball(px, py)
        self.hover_item = None if self.hover_ball else self.hit_test_item(px, py)
        self.hover_snowman = None if (self.hover_ball or self.hover_item) else self.hit_test_snowman(px, py)
        self.hover_stick = False if (self.hover_ball or self.hover_item or self.hover_snowman) else self.hit_test_stick(px, py)
        self.hover_shelf = False if (self.hover_ball or self.hover_item or self.hover_snowman or self.hover_stick) else self.hit_test_tilted_shelf(px, py)

    def shatter_snowman(self, sm: dict, msg: str = 'Oops · Snowman fell apart') -> None:
        total_r = sm['body_r'] + sm['head_r']
        cnt = int(16 + total_r * 2.5)
        for _ in range(cnt):
            self.spawn_puff(
                sm['x'] + random.uniform(-total_r * 0.8, total_r * 0.8),
                sm['y'] - total_r * 0.7 + random.uniform(-total_r * 0.5, total_r * 0.5),
                random.uniform(-24, 24),
                random.uniform(-20, -6),
            )
        self.deposit_snow(sm['x'], sm.get('mass', 0.0) * 0.7)
        self.show_toast(msg)

    def nudge_snowman(self, direction: int) -> None:
        if not self.snowmen:
            self.show_toast('No snowman yet · Press n to build one')
            return
        sm = self.snowmen[-1]
        sm['vx'] = direction * 26.0
        sm['b_vel'] = -12.0
        sm['on_ground'] = True
        self.show_toast('Nudged the snowman')

    def key_roll_snowball(self) -> None:
        # Either grow an existing small snowball or scoop a new one!
        if self.snowballs and len(self.snowballs) >= 2 and self.snowballs[-1]['r'] < 6.0:
            b = self.snowballs[-1]
            direction = 1 if b['x'] < self.cx + 18 else -1
            before = b['mass']
            self.roll_ball(b, b['x'] + direction * 8.0)
            b['vx'] = direction * 18.0
            self.show_toast('Snowball grew · Press b to roll more' if b['mass'] > before else 'No snow here · Just roll it along')
            return
        if len(self.snowballs) >= 6:
            self.show_toast('Plenty of snowballs · Press n to build a snowman')
            return
        side = 1 if len(self.snowballs) % 2 == 0 else -1
        bx = max(10.0, min(self.w - 10.0, self.cx + side * max(20.0, self.w * 0.25) + random.uniform(-3, 3)))
        got = self.harvest_ground_snow(bx, 3, 2.2)
        b = {
            'id': self.next_ball_id, 'x': bx, 'y': self.ground_y - 2.2,
            'r': 2.2, 'mass': 0.0, 'rot': 0.0, 'seed': random.uniform(0, 100),
            'vx': 0.0, 'vy': 0.0, 'on_ground': True, 'on_shelf_top': False,
            'drop_start_y': self.ground_y - 2.2,
        }
        self.next_ball_id += 1
        self.grow_ball(b, max(0.8, got))
        self.snowballs.append(b)
        self.spawn_puff(bx, self.ground_y - 1, random.uniform(-6, 6), -8)
        self.show_toast('Snowball ready · Press n to build a snowman')

    def key_stack_snowman(self) -> None:
        if len(self.snowballs) < 2:
            self.key_roll_snowball()
            if len(self.snowballs) < 2:
                self.key_roll_snowball()
        b1 = self.snowballs[-2]
        b2 = self.snowballs[-1]
        self.merge_into_snowman(b1, b2)

    def shatter_ball(self, b: dict, msg: str = 'Poof · Snowball fell apart') -> None:
        cnt = int(8 + b['r'] * 2.5)
        for _ in range(cnt):
            self.spawn_puff(
                b['x'] + random.uniform(-b['r'], b['r']),
                b['y'] + random.uniform(-b['r'] * 0.5, b['r'] * 0.5),
                random.uniform(-22, 22),
                random.uniform(-20, -6),
            )
        self.deposit_snow(b['x'], b['mass'] * 0.7)
        self.show_toast(msg)

    def merge_into_snowman(self, bottom: dict, top: dict) -> None:
        sx = bottom['x']
        self.snowballs = [b for b in self.snowballs if b['id'] not in (bottom['id'], top['id'])]
        big_r = max(bottom['r'], top['r'])
        small_r = min(bottom['r'], top['r'])
        body_r = max(2.8, min(6.5, big_r))
        head_r = max(2.0, min(4.6, min(small_r, body_r * 0.78)))
        sm = {
            'x': sx, 'y': float(self.ground_y - 1), 'body_r': body_r, 'head_r': head_r,
            'mass': bottom['mass'] + top['mass'], 'seed': random.uniform(0, 100),
            'vx': 0.0, 'vy': 0.0, 'on_ground': True, 'drop_start_y': float(self.ground_y - 1),
            'age': 0.0, 'wave_timer': 3.6, 'tossed': False, 'bounce': -3.0, 'b_vel': -12.0,
        }
        self.snowmen.append(sm)
        if len(self.snowmen) > 4:
            old = self.snowmen.pop(0)
            self.deposit_snow(old['x'], old['mass'] * 0.6)
        for _ in range(14):
            self.spawn_puff(sx + random.uniform(-5, 5), self.ground_y - 4, random.uniform(-16, 16), random.uniform(-16, -6))
        self.show_toast('Snowman built!')

    def launch_sky_text(self, origin_x: float, origin_y: float, text: str = 'MERRY CHRISTMAS') -> None:
        step = 4
        total_w = len(text) * step - 1
        if total_w > self.w - 4:
            text = 'NO.25 CEDAR'
            total_w = len(text) * step - 1
        start_x = (self.w - total_w) // 2
        start_y = max(1, min(3, self.tree_top - 6))
        self.sky_particles.clear()
        self.sky_text_active = True
        self.sky_age = 0.0
        idx = 0
        for i, ch in enumerate(text):
            glyph = FONT_3X5.get(ch, FONT_3X5[' '])
            gx = start_x + i * step
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == '1':
                        self.sky_particles.append({
                            'x': origin_x + random.uniform(-3, 3),
                            'y': origin_y - 2 + random.uniform(-2, 2),
                            'tx': float(gx + c),
                            'ty': float(start_y + r),
                            'delay': idx * 0.009 + random.uniform(0, 0.2),
                            'arrived': False,
                            'phase': random.uniform(0, 6.28),
                        })
                        idx += 1
        self.show_toast(text, 2.8)

    def pet_fox(self) -> None:
        f = self.fox
        if f['on_ground']:
            f['vy'] = -28.0
            f['on_ground'] = False
        f['happy_timer'] = 2.0
        f['heart_timer'] = 1.8
        f['heart_y'] = f['y'] - 10.0 * max(0.75, min(1.05, self.tree_scale))
        f['state'] = 'happy'
        f['state_timer'] = 1.8
        for _ in range(6):
            self.spawn_puff(f['x'] + random.uniform(-4, 4), f['y'] - 5, random.uniform(-10, 10), random.uniform(-12, -5))
        self.show_toast('Fox · happily nuzzles you')

    def bonk_fox(self, ivx: float) -> None:
        f = self.fox
        f['vy'] = -26.0
        f['vx'] = 18.0 if ivx >= 0 else -18.0
        f['on_ground'] = False
        f['bonk_timer'] = 1.2
        f['happy_timer'] = 0.0
        f['state'] = 'bonk'
        f['state_timer'] = 1.2
        for _ in range(10):
            self.spawn_puff(f['x'] + random.uniform(-4, 4), f['y'] - 4, random.uniform(-18, 18), random.uniform(-14, -5))
        self.show_toast('Fox · bonked and shakes off the snow!')

    def shelf_y_at(self, x: float) -> float:
        return self.shelf_hinge_y + math.sin(self.shelf_angle) * (self.shelf_hinge_x - x)

    def item_screen_pos(self, it: dict) -> tuple[float, float, float]:
        if not it['on_tree']:
            return it['x'], it['y'], 1.0
        world_phi = it['rel_phi'] + self.angle
        ty = self.tree_top + it['rel_y'] * (self.tree_bot - self.tree_top)
        r = self.tree_radius(ty, it['rel_phi']) + 0.8
        return self.cx + math.sin(world_phi) * r, ty, math.cos(world_phi)

    def lantern_pos(self) -> tuple[float, float]:
        return max(10.0, self.cx - max(18.0, self.w * 0.19)), float(self.ground_y - 3)

    def is_in_tree(self, x: float, y: float) -> bool:
        if y < self.tree_top - 1 or y > self.tree_bot + 1:
            return False
        cy = max(self.tree_top, min(self.tree_bot, y))
        return abs(x - self.cx) <= self.tree_radius(cy, 0.0) * 1.15 + 2.5

    # --- Mouse & Keyboard Input ---

    def handle_key(self, key: str) -> bool:
        """Returns False if app should quit."""
        # Pure CLI screensaver wakes/exits cleanly on any keypress!
        if self.screensaver_mode:
            if key in ('resize',):
                return True
            if self.intro and not self.intro.done:
                self.intro = None
                return True
            return False

        self.wake_from_idle()

        if self.intro and not self.intro.done:
            if key in ('q', 'Q', '\x03'):
                return False
            self.intro = None
            return True

        if key in ('q', 'Q', '\x1b', '\x03'):
            return False
        if key in ('left', 'a', 'h'):
            self.vel -= 1.05
        elif key in ('right', 'd'):
            self.vel += 1.05
        elif key in (' ', 'g', '4'):
            self.trigger_gust()
        elif key in ('w', 'W'):
            n = self.sweep_at(self.cx + random.uniform(-10, 10), (self.tree_top + self.tree_bot) * 0.5, 0.45, 22.0)
            self.trigger_tree_shake(1.8)
            self.show_toast('Swept the tree' if n > 0.1 else 'The branches are already clean')
        elif key in ('1', 'm', 'M'):
            self.cycle_mode()
        elif key in ('2', 't', 'T'):
            self.toggle_theme()
        elif key in ('3', 'r', 'R'):
            self.auto_spin = not self.auto_spin
            self.show_toast('Auto-spin · On' if self.auto_spin else 'Auto-spin · Off')
        elif key in ('5', 'o', 'O'):
            self.show_orbit = not self.show_orbit
            self.show_toast('Lettering · On' if self.show_orbit else 'Lettering · Off')
        elif key in ('6', 'p', 'P'):
            self.show_scan = not self.show_scan
            self.show_toast('Scanlines · On' if self.show_scan else 'Scanlines · Off')
        elif key in ('l', 'L'):
            self.toggle_lantern()
        elif key in ('f', 'F'):
            self.pet_fox()
        elif key in ('b', 'B'):
            self.key_roll_snowball()
        elif key in ('n', 'N'):
            self.key_stack_snowman()
        elif key == '[':
            self.nudge_snowman(-1)
        elif key == ']':
            self.nudge_snowman(1)
        elif key in ('x', 'X'):
            self.toggle_shelf()
        elif key in ('c', 'C'):
            self.show_clock = not self.show_clock
            self.show_toast('Clock · On' if self.show_clock else 'Clock · Off')
        elif key in ('i', 'I'):
            self.intro = FoxIntro(self.w, self.h)
        elif key in ('s', 'S'):
            self.screensaver_mode = True
            self.auto_spin = True
            self.show_help = False
            self.toast = ''
        elif key in ('?', 'H'):
            self.show_help = not self.show_help
        return True

    def handle_mouse(self, btn: int, col: int, row: int, released: bool) -> bool:
        """Handles full SGR mouse click/drag/hover/throw in pixel coordinates (col, row*2)."""
        if self.screensaver_mode:
            if not released and btn == 0:
                return False
            return True

        self.wake_from_idle()
        if self.intro and not self.intro.done:
            if not released:
                self.intro = None
            return True

        px = float(col - 1)
        py = float((row - 1) * 2)
        motion = bool(btn & 32)
        base_btn = btn & 3
        now_t = time.monotonic()

        if released:
            if (now_t - self.last_ptr_t) > 0.09:
                self.throw_vx = 0.0
                self.throw_vy = 0.0

            if self.drag_mode == 'snow':
                if self.rolling_ball is None and self.roll_pool > 0:
                    self.deposit_snow(self.drag_last_x, self.roll_pool)
                    self.roll_pool = 0.0
                elif self.rolling_ball is not None:
                    self.show_toast('Snowball ready · Try stacking two')
                    self.rolling_ball = None

            elif self.drag_mode == 'ball' and self.drag_obj:
                b = self.drag_obj
                stacked = False
                for other in self.snowballs:
                    if other['id'] == b['id'] or other.get('on_shelf_top'):
                        continue
                    if b['y'] > other['y'] - other['r'] * 0.5:
                        continue
                    if abs(other['x'] - b['x']) < max(5.5, other['r'] + b['r'] * 0.65) and abs(other['y'] - b['y']) < max(7.5, other['r'] + b['r'] + 2.5):
                        self.merge_into_snowman(other, b)
                        stacked = True
                        break
                if not stacked:
                    if self.is_in_tree(b['x'], b['y']) and b['y'] < self.tree_bot - 3:
                        self.trigger_tree_shake(2.4 + b['r'] * 0.25, b['x'], b['y'])
                        self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                        self.shatter_ball(b, 'Hit the Christmas tree · Shake it off!')
                    elif abs(b['x'] - self.fox['x']) < 8 and abs(b['y'] - (self.fox['y'] - 4)) < 7:
                        self.bonk_fox(self.throw_vx if abs(self.throw_vx) > 2 else (b['x'] - self.drag_start_x))
                        self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                        self.shatter_ball(b, 'Fox · bonked and shakes off the snow!')
                    else:
                        b['drop_start_y'] = b['y']
                        b['vx'] = self.throw_vx * 0.72
                        b['vy'] = self.throw_vy * 0.72

            elif self.drag_mode == 'snowman' and self.drag_obj:
                sm = self.drag_obj
                if not self.drag_moved:
                    sm['on_ground'] = sm['y'] >= self.ground_y - 1.5
                    sm['drop_start_y'] = sm['y']
                    sm['vx'] = 0.0
                    sm['vy'] = 0.0
                    sm['wave_timer'] = 3.2
                    sm['b_vel'] = -16.0
                    self.launch_sky_text(sm['x'], sm['y'] - sm['body_r'] * 2)
                else:
                    collided = None
                    for other in self.snowmen:
                        if other is sm:
                            continue
                        min_d = other['body_r'] + sm['body_r'] + 1.5
                        if abs(other['x'] - sm['x']) < min_d and abs(other['y'] - sm['y']) < min_d + 4.5:
                            collided = other
                            break
                    if collided is not None:
                        self.shatter_snowman(sm, 'Crash · Both snowmen fell apart')
                        self.shatter_snowman(collided, 'Crash · Both snowmen fell apart')
                        self.snowmen = [x for x in self.snowmen if x is not sm and x is not collided]
                    else:
                        sm['drop_start_y'] = sm['y']
                        sm['on_ground'] = False
                        sm['vx'] = self.throw_vx * 0.68
                        sm['vy'] = self.throw_vy * 0.68

            elif self.drag_mode == 'stick':
                tapped = math.hypot(self.last_ptr_x - (self.stick_start or {}).get('px', px),
                                    self.last_ptr_y - (self.stick_start or {}).get('py', py)) < 2.5
                near_home = abs(self.stick['x'] - self.stick_home_x) < 10 and self.stick['y'] > self.shelf_hinge_y
                if (not (self.stick_start or {}).get('propped', True)) if tapped else near_home:
                    self.restore_shelf()
                else:
                    self.stick['on_ground'] = False
                    self.stick['vx'] = -18.0 if tapped else self.throw_vx * 0.65
                    self.stick['vy'] = -12.0 if tapped else self.throw_vy * 0.65
                self.stick_start = None

            elif self.drag_mode == 'item' and self.drag_obj:
                it = self.drag_obj
                if self.is_in_tree(self.drag_px, self.drag_py):
                    ty = max(self.tree_top + 2, min(self.tree_bot - 2, self.drag_py))
                    r = max(2.0, self.tree_radius(ty, 0.0))
                    it['on_tree'] = True
                    it['on_shelf'] = False
                    it['on_ground'] = False
                    it['rel_y'] = (ty - self.tree_top) / max(1.0, self.tree_bot - self.tree_top)
                    it['rel_phi'] = math.asin(max(-0.92, min(0.92, (self.drag_px - self.cx) / r))) - self.angle
                    self.show_toast(f"Hung up {it['name']}")
                elif (self.shelf_hinge_x - self.shelf_len <= self.drag_px <= self.shelf_hinge_x - 1
                      and abs(self.drag_py - self.shelf_y_at(self.drag_px)) <= 5.5):
                    it['on_tree'] = False
                    it['on_shelf'] = True
                    it['on_ground'] = False
                    it['shelf_u'] = max(0.05, min(0.95, (self.shelf_hinge_x - self.drag_px) / max(1.0, self.shelf_len)))
                    it['shelf_v'] = 0.0
                    it['vx'] = 0.0
                    it['vy'] = 0.0
                    self.show_toast(f"On the shelf · {it['name']}")
                else:
                    it['on_tree'] = False
                    it['on_shelf'] = False
                    it['on_ground'] = False
                    it['x'] = max(4.0, min(self.w - 4.0, self.drag_px))
                    it['y'] = max(4.0, min(self.ground_y + 2.0, self.drag_py))
                    it['vx'] = self.throw_vx * 0.72
                    it['vy'] = self.throw_vy * 0.72

            self.drag_mode = 'idle'
            self.drag_obj = None
            self.update_hover(px, py)
            return True

        if motion:
            dt_ptr = max(0.008, now_t - self.last_ptr_t)
            ivx = max(-140.0, min(140.0, (px - self.last_ptr_x) / dt_ptr))
            ivy = max(-130.0, min(130.0, (py - self.last_ptr_y) / dt_ptr))
            self.throw_vx = self.throw_vx * 0.45 + ivx * 0.55
            self.throw_vy = self.throw_vy * 0.45 + ivy * 0.55
            self.last_ptr_x, self.last_ptr_y, self.last_ptr_t = px, py, now_t

            if self.drag_mode == 'tree':
                dx = px - self.drag_last_x
                self.angle += dx * 0.045
                self.vel = max(-2.5, min(2.5, dx * 0.22))
                self.sweep_at(px, py, 0.16, 10.0)
                if len(self.brush_trail) < 20:
                    self.brush_trail.append({'x': px, 'y': py, 'life': 1.0})
            elif self.drag_mode == 'ball' and self.drag_obj:
                b = self.drag_obj
                tx = max(6.0, min(self.w - 6.0, px + self.drag_off_x))
                ty = max(4.0, min(self.ground_y - 0.5, py + self.drag_off_y))
                low = self.ground_y - b['r'] - 3.0
                if ty >= low and b['y'] >= low:
                    self.roll_ball(b, tx)
                    b['on_ground'] = True
                else:
                    b['x'] = tx
                    b['y'] = ty
                    b['on_ground'] = False
                b['drop_start_y'] = b['y']
                if b['r'] >= self.max_ball_r():
                    self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                    self.shatter_ball(b, 'Snowball got too big · Burst apart')
                    self.drag_obj = None
                    self.drag_mode = 'idle'
            elif self.drag_mode == 'snowman' and self.drag_obj:
                sm = self.drag_obj
                sm['x'] = max(6.0, min(self.w - 6.0, px + self.drag_off_x))
                sm['y'] = max(8.0, min(self.ground_y - 1.0, py + self.drag_off_y))
                sm['drop_start_y'] = sm['y']
                if math.hypot(px - self.drag_start_x, py - self.drag_start_y) > 2.0:
                    self.drag_moved = True
            elif self.drag_mode == 'item' and self.drag_obj:
                self.drag_px = max(4.0, min(self.w - 4.0, px + self.drag_off_x))
                self.drag_py = max(4.0, min(self.ground_y + 2.0, py + self.drag_off_y))
                self.drag_obj['x'] = self.drag_px
                self.drag_obj['y'] = self.drag_py
            elif self.drag_mode == 'stick':
                self.stick['x'] = max(4.0, min(self.w - 4.0, px + self.drag_off_x))
                self.stick['y'] = max(6.0, min(self.ground_y - 2.0, py + self.drag_off_y))
            elif self.drag_mode == 'snow':
                tx = max(6.0, min(self.w - 6.0, px))
                dry = False
                if self.rolling_ball is None:
                    gx = max(0, min(self.w - 1, int(round(tx))))
                    got = self.harvest_ground_snow(tx, 2, 0.5) if self.ground_snow[gx] >= 0.9 else 0.0
                    self.roll_pool += got
                    if got > 0:
                        self.roll_accum += abs(px - self.drag_last_x)
                    else:
                        dry = True
                    if self.roll_accum > 2.5 and self.roll_pool > 0.4:
                        if len(self.snowballs) < 8:
                            b = {
                                'id': self.next_ball_id, 'x': tx, 'y': self.ground_y - 2.0,
                                'r': 2.2, 'mass': 0.0, 'rot': 0.0, 'seed': random.uniform(0, 100),
                                'vx': 0.0, 'vy': 0.0, 'on_ground': True, 'on_shelf_top': False,
                                'drop_start_y': self.ground_y - 2.0,
                            }
                            self.next_ball_id += 1
                            self.grow_ball(b, self.roll_pool)
                            self.roll_pool = 0.0
                            self.snowballs.append(b)
                            self.rolling_ball = b
                        elif self.time - self.last_dry_toast > 2.2:
                            self.last_dry_toast = self.time
                            self.show_toast('Plenty of snowballs · Build a few snowmen first')
                else:
                    before = self.rolling_ball['mass']
                    moved = self.roll_ball(self.rolling_ball, tx)
                    grew = self.rolling_ball['mass'] > before
                    dry = moved > 0 and not grew
                    if grew and random.random() < 0.5:
                        self.spawn_puff(self.rolling_ball['x'], self.ground_y - 1, random.uniform(-6, 6), -8)
                    if self.rolling_ball['r'] >= self.max_ball_r():
                        rb = self.rolling_ball
                        self.snowballs = [s for s in self.snowballs if s['id'] != rb['id']]
                        self.shatter_ball(rb, 'Snowball got too big · Burst apart')
                        self.rolling_ball = None
                        self.drag_mode = 'idle'
                if dry and self.time - self.last_dry_toast > 2.2:
                    self.last_dry_toast = self.time
                    self.show_toast("No snow here · It rolls but won't grow")
            else:
                # True idle hover: update 4-corner selection reticle & gently brush snow off tree!
                self.update_hover(px, py)
                move_d = math.hypot(px - self.drag_last_x, py - self.drag_last_y)
                if move_d > 1.2 and not self.hover_item and not self.hover_ball and not self.hover_snowman:
                    if self.is_in_tree(px, py):
                        self.sweep_at(px, py, 0.22, 9.0)
                        if len(self.brush_trail) < 20:
                            self.brush_trail.append({'x': px, 'y': py, 'life': 1.0})
            self.drag_last_x = px
            self.drag_last_y = py
            return True

        # Left press hit testing (matches web priority order!)
        if base_btn == 0:
            self.drag_start_x = self.drag_last_x = self.last_ptr_x = px
            self.drag_start_y = self.drag_last_y = self.last_ptr_y = py
            self.last_ptr_t = now_t
            self.throw_vx = 0.0
            self.throw_vy = 0.0
            self.drag_moved = False

            # 1. Snowballs
            b_hit = self.hit_test_ball(px, py)
            if b_hit is not None:
                self.drag_mode = 'ball'
                self.drag_obj = b_hit
                b_hit['on_ground'] = False
                b_hit['vy'] = 0.0
                b_hit['drop_start_y'] = b_hit['y']
                self.drag_off_x = b_hit['x'] - px
                self.drag_off_y = b_hit['y'] - py
                return True

            # 2. Draggable ornaments
            it_hit = self.hit_test_item(px, py)
            if it_hit is not None:
                ix, iy, _ = self.item_screen_pos(it_hit)
                it_hit['on_tree'] = False
                it_hit['on_shelf'] = False
                it_hit['on_ground'] = False
                it_hit['x'], it_hit['y'] = ix, iy
                self.drag_mode = 'item'
                self.drag_obj = it_hit
                self.drag_off_x = ix - px
                self.drag_off_y = iy - py
                self.drag_px, self.drag_py = ix, iy
                return True

            # 2.4 Tilted shelf -> click directly to restore!
            if self.hit_test_tilted_shelf(px, py):
                self.restore_shelf()
                return True

            # 2.5 Removable wooden prop stick
            if self.hit_test_stick(px, py):
                self.stick_start = {'px': px, 'py': py, 'propped': self.stick['propped']}
                self.stick['propped'] = False
                self.stick['on_ground'] = False
                self.stick['vx'] = 0.0
                self.stick['vy'] = 0.0
                self.drag_off_x = self.stick['x'] - px
                self.drag_off_y = self.stick['y'] - py
                self.drag_mode = 'stick'
                self.show_toast('Stick pulled · Shelf tilts')
                return True

            # 3. Built snowmen -> drag to move/collide, quick tap to wave & toss sky text!
            sm_hit = self.hit_test_snowman(px, py)
            if sm_hit is not None:
                self.drag_mode = 'snowman'
                self.drag_obj = sm_hit
                sm_hit['on_ground'] = False
                sm_hit['vy'] = 0.0
                self.drag_off_x = sm_hit['x'] - px
                self.drag_off_y = sm_hit['y'] - py
                return True

            # 3.5 Snow fox -> pet!
            if abs(px - self.fox['x']) <= 8 and abs(py - (self.fox['y'] - 4)) <= 7:
                self.pet_fox()
                return True

            # 3.8 Interactive toys (easel / mailbox / wind-up key / topper star)
            for toy in self.toy_positions():
                if math.hypot(px - toy['x'], py - toy['y']) <= toy['r']:
                    if toy['name'] == 'easel':
                        self.cycle_mode()
                    elif toy['name'] == 'mailbox':
                        self.show_orbit = not self.show_orbit
                        self.show_toast('Lettering · On' if self.show_orbit else 'Lettering · Off')
                    elif toy['name'] == 'key':
                        self.auto_spin = not self.auto_spin
                        self.show_toast('Auto-spin · On' if self.auto_spin else 'Auto-spin · Off')
                    elif toy['name'] == 'star':
                        self.trigger_gust(15.0)
                        self.show_toast('Starlight calls the wind · Gust for 15s')
                    return True

            # 3.9 Moon / sun -> day/night switch
            if math.hypot(px - max(10, int(self.w * 0.14)), py - max(6, int(self.h * 0.18))) <= 8:
                self.toggle_theme()
                return True

            # 4. Lantern -> toggle glow
            lx, ly = self.lantern_pos()
            if math.hypot(px - lx, py - ly) <= 5.5:
                self.toggle_lantern()
                return True

            # 5. Ground snow -> start rolling snowball
            if self.ground_y - 5 <= py <= self.ground_y + 4:
                self.drag_mode = 'snow'
                self.roll_accum = 0.0
                self.roll_pool = 0.0
                self.rolling_ball = None
                self.spawn_puff(px, self.ground_y - 1, random.uniform(-6, 6), -8)
                return True

            # 6. Tree -> drag spin & sweep
            if self.is_in_tree(px, py):
                self.drag_mode = 'tree'
                self.vel = 0.0
                self.sweep_at(px, py, 0.24, 10.0)
                return True

        return True

    # --- Update & Simulation ---

    def update(self, dt: float) -> None:
        self.time += dt

        if self.intro:
            self.intro.update(dt)
            if self.intro.done:
                if self.args.demo_fox:
                    self.intro = FoxIntro(self.w, self.h)
                else:
                    self.intro = None
            return

        # Idle auto-screensaver (only if enabled & not already pure screensaver)
        if not self.screensaver_mode and self.args.idle > 0:
            self.idle_time += dt
            if not self.idle_screensaver and self.idle_time >= self.args.idle:
                self.idle_screensaver = True

        # Tree rotation
        spinning = self.auto_spin or self.idle_screensaver
        if self.drag_mode != 'tree':
            if spinning:
                self.angle += dt * 0.34
            self.angle += self.vel * dt
            self.vel *= math.exp(-dt * 3.8)
            if abs(self.vel) < 0.002:
                self.vel = 0.0

        # Random gusts
        if self.gust_left <= 0:
            self.wind *= math.exp(-dt * 0.9)
            if self.wind < 0.01:
                self.wind = 0.0
            self.gust_wait -= dt
            if self.gust_wait <= 0:
                self.gust_left = random.uniform(4.0, 8.0)
        else:
            self.gust_left -= dt
            if self.gust_left <= 0:
                self.gust_wait = random.uniform(70.0, 140.0)
            self.wind = 0.75 + 0.25 * math.sin(self.time * 6.0)
            self.blow_tick -= dt
            if self.blow_tick <= 0:
                self.blow_tick = 0.28
                if abs(self.shake_amp) < 0.5:
                    self.shake_amp = 1.2
                    self.shake_freq = 13.0
                    self.shake_pow = 1.5
                for i in range(len(self.snow_map)):
                    if self.snow_map[i] < 0.08 or random.random() > 0.12:
                        continue
                    cut = self.snow_map[i] * 0.30
                    self.snow_map[i] -= cut
                    tier = i // self.snow_cols
                    phi = (((i % self.snow_cols) + 0.5) / self.snow_cols) * math.pi * 2
                    y = self.tree_top + ((tier + 0.55) / self.tier_count) * (self.tree_bot - self.tree_top)
                    self.spawn_puff(
                        self.cx + math.sin(phi + self.angle) * self.tree_radius(y, phi),
                        y, random.uniform(10, 22), random.uniform(-4, 5), amt=cut * 2.0,
                    )

        # Day / night transition curtain
        if self.theme_t >= 0:
            before = self.theme_t
            self.theme_t += dt / 2.2
            if before < 0.5 <= self.theme_t:
                self.is_paper = not self.is_paper
            if self.theme_t >= 1.0:
                self.theme_t = -1.0

        # Toast decay
        if self.toast_timer > 0:
            self.toast_timer -= dt
            if self.toast_timer <= 0:
                self.toast = ''

        # Scan line
        if self.show_scan:
            self.scan_y += self.scan_dir * dt * 18.0
            if self.scan_y > self.tree_bot:
                self.scan_y = float(self.tree_bot)
                self.scan_dir = -1.0
            elif self.scan_y < self.tree_top:
                self.scan_y = float(self.tree_top)
                self.scan_dir = 1.0

        # Gradual bough snow refill
        for i in range(len(self.snow_map)):
            if self.snow_map[i] < 0.90:
                self.snow_map[i] = min(0.90, self.snow_map[i] + 0.018 * dt * (0.65 + 0.55 * math.sin(i * 0.9 + self.time * 0.25)))

        # Tree shake & squish spring
        if abs(self.shake_amp) > 0.03:
            self.shake_phase += dt * self.shake_freq
            self.shake_amp *= math.exp(-dt * 4.5)
        else:
            self.shake_amp = 0.0
        if abs(self.squish) > 0.02 or abs(self.squish_vel) > 0.05:
            self.squish_vel -= self.squish * 200.0 * dt
            self.squish_vel *= math.exp(-dt * 8.5)
            self.squish += self.squish_vel * dt
        else:
            self.squish = 0.0
            self.squish_vel = 0.0

        # Hinged wooden shelf physics
        if self.stick['propped']:
            self.shelf_ang_vel += (0.0 - self.shelf_angle) * 40.0 * dt
            self.shelf_ang_vel *= math.exp(-dt * 9.0)
            self.shelf_angle += self.shelf_ang_vel * dt
            if abs(self.shelf_angle) < 0.005:
                self.shelf_angle = 0.0
                self.shelf_ang_vel = 0.0
        else:
            self.shelf_ang_vel += 4.8 * dt
            self.shelf_angle += self.shelf_ang_vel * dt
            if self.shelf_angle >= self.shelf_max_angle:
                self.shelf_angle = self.shelf_max_angle
                self.shelf_ang_vel = -self.shelf_ang_vel * 0.26 if abs(self.shelf_ang_vel) > 0.4 else 0.0

        # Prop stick fall
        if self.drag_mode != 'stick' and not self.stick['propped'] and not self.stick['on_ground']:
            self.stick['vy'] += 110.0 * dt
            self.stick['x'] = max(4.0, min(self.w - 4.0, self.stick['x'] + self.stick['vx'] * dt))
            self.stick['y'] += self.stick['vy'] * dt
            if self.stick['y'] >= self.ground_y - 1:
                self.stick['y'] = float(self.ground_y - 1)
                self.stick['vy'] = 0.0
                self.stick['vx'] = 0.0
                self.stick['on_ground'] = True

        # Ornaments physics
        for it in self.items:
            if it['on_tree'] or it is self.drag_obj:
                continue
            if it['on_shelf']:
                if self.shelf_angle > 0.04:
                    it['shelf_v'] += 3.2 * math.sin(self.shelf_angle) * dt
                    it['shelf_u'] += it['shelf_v'] * dt
                else:
                    it['shelf_v'] *= math.exp(-dt * 8.0)
                dist = it['shelf_u'] * self.shelf_len
                it['x'] = self.shelf_hinge_x - math.cos(self.shelf_angle) * dist
                it['y'] = self.shelf_hinge_y + math.sin(self.shelf_angle) * dist - 2.0
                if it['shelf_u'] > 1.03:
                    it['on_shelf'] = False
                    it['on_ground'] = False
                    it['vx'] = -math.cos(self.shelf_angle) * it['shelf_v'] * self.shelf_len * 0.85
                    it['vy'] = math.sin(self.shelf_angle) * it['shelf_v'] * self.shelf_len * 0.65
                continue
            if not it['on_ground']:
                prev_y = it['y']
                it['vy'] += 110.0 * dt
                it['x'] = max(4.0, min(self.w - 4.0, it['x'] + it['vx'] * dt))
                it['y'] += it['vy'] * dt
                # Landing on top of hinged shelf plank!
                u_dist = self.shelf_hinge_x - it['x']
                top_y = self.shelf_y_at(it['x']) - 2.0
                if (it['vy'] > 0 and 1.0 < u_dist < math.cos(self.shelf_angle) * self.shelf_len
                        and it['y'] >= top_y and prev_y <= top_y + 1.0):
                    it['on_shelf'] = True
                    it['shelf_u'] = max(0.04, min(0.96, (u_dist / max(0.1, math.cos(self.shelf_angle))) / max(1.0, self.shelf_len)))
                    it['shelf_v'] = 0.0
                    it['vx'] = 0.0
                    it['vy'] = 0.0
                    continue
                self.collide_shelf(it, it['y'], 2.2)
                if it['x'] <= 4.5:
                    it['x'] = 4.5
                    it['vx'] = abs(it['vx']) * 0.5
                elif it['x'] >= self.w - 4.5:
                    it['x'] = self.w - 4.5
                    it['vx'] = -abs(it['vx']) * 0.5
                if it['y'] >= self.ground_y - 1:
                    it['y'] = float(self.ground_y - 1)
                    if abs(it['vy']) > 20.0:
                        it['vy'] = -it['vy'] * 0.36
                        it['vx'] *= 0.65
                        self.spawn_puff(it['x'], self.ground_y - 1, random.uniform(-6, 6), -6)
                    else:
                        it['vy'] = 0.0
                        it['vx'] = 0.0
                        it['on_ground'] = True

        # Snowballs: rolling, shelf collision, tree hit, fox bonk, mid-air drop-stacking, high-fall shatter!
        max_fall = max(12.0, self.ground_y * 0.28)
        for b in self.snowballs[:]:
            if b is self.drag_obj or b is self.rolling_ball:
                continue
            if b['on_ground']:
                depth, push_dir = self.shelf_overlap(b['x'], b['r'])
                if depth > 0.2:
                    b['x'] = max(5.0, min(self.w - 5.0, b['x'] + push_dir * 20.0 * dt))
                if abs(b['vx']) > 0.8:
                    moved = self.roll_ball(b, b['x'] + b['vx'] * dt)
                    if moved <= 0.01:
                        b['vx'] = 0.0
                    b['vx'] *= math.exp(-dt * 3.0)
                    if b['x'] <= 6.5:
                        b['vx'] = abs(b['vx']) * 0.45
                    elif b['x'] >= self.w - 6.5:
                        b['vx'] = -abs(b['vx']) * 0.45
                else:
                    b['vx'] = 0.0
                if b['r'] >= self.max_ball_r():
                    self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                    self.shatter_ball(b, 'Snowball got too big · Burst apart')
                continue

            # Parabolic air flight
            b['vy'] += 105.0 * dt
            b['x'] += b['vx'] * dt
            b['y'] += b['vy'] * dt
            b['rot'] += b['vx'] * dt / max(1.8, b['r'])
            if b['x'] <= 5.0:
                b['x'] = 5.0
                b['vx'] = abs(b['vx']) * 0.55
            elif b['x'] >= self.w - 5.0:
                b['x'] = self.w - 5.0
                b['vx'] = -abs(b['vx']) * 0.55

            # Shelf top collision (light drop rests/slides, hard fall shatters!)
            b['on_shelf_top'] = False
            hit = self.collide_shelf(b, b['y'], b['r'])
            if hit is not None and hit['ny'] < -0.7:
                if hit['speed'] > 75.0 or (b['y'] - b.get('drop_start_y', b['y'])) > max_fall:
                    self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                    self.shatter_ball(b)
                    continue
                b['on_shelf_top'] = True
                b['drop_start_y'] = b['y']
                b['vx'] *= math.exp(-dt * 2.0)

            # Mid-air snowball hits Christmas tree -> directional shake & burst snow!
            if abs(b['vx']) > 10.0 and self.is_in_tree(b['x'], b['y']) and b['y'] < self.tree_bot - 3:
                self.trigger_tree_shake(2.4 + b['r'] * 0.2, b['x'], b['y'])
                self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                self.shatter_ball(b, 'Hit the Christmas tree · Shake it off!')
                continue

            # Mid-air snowball hits snow fox -> startled bonk!
            if abs(b['x'] - self.fox['x']) <= 7 and abs(b['y'] - (self.fox['y'] - 4)) <= 6:
                self.bonk_fox(b['vx'] if abs(b['vx']) > 1 else (1 if self.fox['x'] >= b['x'] else -1))
                self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                self.shatter_ball(b, 'Fox · bonked and shakes off the snow!')
                continue

            # Falling snowball lands on top of another grounded snowball -> merges into waving snowman!
            merged = False
            for other in self.snowballs:
                if other['id'] == b['id'] or not other['on_ground']:
                    continue
                if (abs(other['x'] - b['x']) < max(5.5, other['r'] + b['r'] * 0.65)
                        and other['y'] - other['r'] - b['r'] - 2.0 <= b['y'] <= other['y'] - other['r'] * 0.45
                        and b['vy'] >= 0):
                    self.merge_into_snowman(other, b)
                    merged = True
                    break
            if merged:
                break

            ground_target = self.ground_y - b['r'] + 0.5
            if b['y'] >= ground_target:
                fall_dist = ground_target - b.get('drop_start_y', ground_target)
                if fall_dist > max_fall or abs(b['vy']) > 80.0:
                    self.snowballs = [s for s in self.snowballs if s['id'] != b['id']]
                    self.shatter_ball(b)
                else:
                    b['y'] = ground_target
                    b['vy'] = 0.0
                    b['vx'] *= 0.62
                    b['on_ground'] = True

        # Built snowmen: gravity, high-fall shatter, shelf collision, two-snowman collision shatter, wave & sky text!
        i = len(self.snowmen) - 1
        while i >= 0:
            if i >= len(self.snowmen):
                i = len(self.snowmen) - 1
                continue
            sm = self.snowmen[i]
            sm['age'] += dt
            if sm is not self.drag_obj and not sm.get('on_ground', True):
                sm['vy'] = sm.get('vy', 0.0) + 105.0 * dt
                sm['x'] = max(6.0, min(self.w - 6.0, sm['x'] + sm.get('vx', 0.0) * dt))
                sm['y'] += sm['vy'] * dt

                hit = self.collide_snowman(sm)
                if hit is not None and hit['ny'] < -0.7:
                    if hit['speed'] > 75.0 or (sm['y'] - sm.get('drop_start_y', sm['y'])) > max_fall:
                        self.snowmen.pop(i)
                        self.shatter_snowman(sm, 'Oops · Snowman fell apart')
                        i -= 1
                        continue
                    sm['drop_start_y'] = sm['y']
                    sm['vx'] = sm.get('vx', 0.0) * math.exp(-dt * 3.0)

                # Mid-air collision with another snowman -> BOTH shatter!
                bumped = None
                for other in self.snowmen:
                    if other is sm:
                        continue
                    min_d = other['body_r'] + sm['body_r'] + 1.5
                    if abs(other['x'] - sm['x']) < min_d and abs(other['y'] - sm['y']) < min_d + 4.0:
                        bumped = other
                        break
                if bumped is not None:
                    self.shatter_snowman(sm, 'Crash · Both snowmen fell apart')
                    self.shatter_snowman(bumped, 'Crash · Both snowmen fell apart')
                    self.snowmen = [x for x in self.snowmen if x is not sm and x is not bumped]
                    break

                if sm['y'] >= self.ground_y - 1.0:
                    fall_dist = (self.ground_y - 1.0) - sm.get('drop_start_y', self.ground_y - 1.0)
                    if fall_dist > max_fall or sm['vy'] > 80.0:
                        self.snowmen.pop(i)
                        self.shatter_snowman(sm, 'Oops · Snowman fell apart')
                        i -= 1
                        continue
                    sm['y'] = float(self.ground_y - 1.0)
                    sm['vy'] = 0.0
                    sm['vx'] = sm.get('vx', 0.0) * 0.45
                    sm['on_ground'] = True
                    sm['b_vel'] = -10.0

            elif sm.get('on_ground', True) and abs(sm.get('vx', 0.0)) > 0.8:
                sm['x'] = max(6.0, min(self.w - 6.0, sm['x'] + sm['vx'] * dt))
                sm['vx'] *= math.exp(-dt * 4.2)
                # Sliding grounded snowman bumps into another snowman -> BOTH shatter!
                bumped = None
                for other in self.snowmen:
                    if other is sm:
                        continue
                    min_d = other['body_r'] + sm['body_r'] + 1.0
                    if abs(other['x'] - sm['x']) < min_d and abs(other['y'] - sm['y']) < min_d + 4.0:
                        bumped = other
                        break
                if bumped is not None:
                    self.shatter_snowman(sm, 'Crash · Both snowmen fell apart')
                    self.shatter_snowman(bumped, 'Crash · Both snowmen fell apart')
                    self.snowmen = [x for x in self.snowmen if x is not sm and x is not bumped]
                    break

            if sm.get('on_ground', True) and sm is not self.drag_obj:
                copy = dict(sm)
                if self.collide_snowman(copy) is not None:
                    dir_push = 1.0 if copy['x'] >= sm['x'] else -1.0
                    sm['x'] = max(6.0, min(self.w - 6.0, sm['x'] + dir_push * 18.0 * dt))
                    sm['vx'] = 0.0

            if sm['wave_timer'] > 0:
                sm['wave_timer'] = max(0.0, sm['wave_timer'] - dt)
            if sm['bounce'] != 0 or sm['b_vel'] != 0:
                sm['b_vel'] += 120.0 * dt
                sm['bounce'] += sm['b_vel'] * dt
                if sm['bounce'] >= 0:
                    sm['bounce'] = 0.0
                    sm['b_vel'] = -sm['b_vel'] * 0.35 if abs(sm['b_vel']) > 6 else 0.0
            if not sm['tossed'] and sm['age'] > 0.85:
                sm['tossed'] = True
                self.launch_sky_text(sm['x'], sm['y'] - sm['body_r'] * 2)
            i -= 1

        # Sky MERRY CHRISTMAS particles
        if self.sky_text_active:
            self.sky_age += dt
            if self.sky_age > 10.5:
                self.sky_particles.clear()
                self.sky_text_active = False
            for sp in self.sky_particles:
                if sp['delay'] > 0:
                    sp['delay'] -= dt
                    continue
                ease = 1.0 - math.exp(-dt * 4.5)
                sp['x'] += (sp['tx'] - sp['x']) * ease
                sp['y'] += (sp['ty'] - sp['y']) * ease
                if math.hypot(sp['tx'] - sp['x'], sp['ty'] - sp['y']) < 0.35:
                    sp['x'], sp['y'], sp['arrived'] = sp['tx'], sp['ty'], True

        # Living Snow Fox AI!
        f = self.fox
        f['tail'] += dt * (11.5 if f['happy_timer'] > 0 else (9.0 if f['state'] == 'chase' else 4.5))
        if f['happy_timer'] > 0:
            f['happy_timer'] = max(0.0, f['happy_timer'] - dt)
        if f['bonk_timer'] > 0:
            f['bonk_timer'] = max(0.0, f['bonk_timer'] - dt)
        if f['nudge_cd'] > 0:
            f['nudge_cd'] = max(0.0, f['nudge_cd'] - dt)
        if f['bored_timer'] > 0:
            f['bored_timer'] -= dt
        if f['heart_timer'] > 0:
            f['heart_timer'] = max(0.0, f['heart_timer'] - dt)
            f['heart_y'] -= dt * 6.0

        if not f['on_ground']:
            f['vy'] += 105.0 * dt
            f['y'] += f['vy'] * dt
            f['x'] += f['vx'] * dt
            if f['y'] >= self.ground_y - 1:
                f['y'] = float(self.ground_y - 1)
                f['vy'] = 0.0
                f['vx'] *= 0.3
                f['on_ground'] = True
        elif self.gust_left > 0 and f['bonk_timer'] <= 0 and f['happy_timer'] <= 0:
            f['state'] = 'hide'
            shelter_x = self.cx - 5.0
            dx = shelter_x - f['x']
            if abs(dx) > 1.8:
                f['dir'] = 1 if dx > 0 else -1
                f['x'] += f['dir'] * 22.0 * dt
                f['gait'] += dt * 13.0
            else:
                f['dir'] = 1
        elif f['bonk_timer'] <= 0 and f['happy_timer'] <= 0:
            chase = None
            best_d = 46.0
            if f['bored_timer'] <= 0:
                for b in self.snowballs:
                    if b is self.rolling_ball or not b['on_ground'] or b['r'] > 6.5:
                        continue
                    d = abs(b['x'] - f['x'])
                    if d < best_d:
                        best_d = d
                        chase = b
            if chase:
                f['state'] = 'chase'
                f['dir'] = 1 if chase['x'] >= f['x'] else -1
                if best_d > chase['r'] + 6.5:
                    f['x'] += f['dir'] * 19.0 * dt
                    f['gait'] += dt * 12.0
                    f['paw_t'] -= dt
                    if f['paw_t'] <= 0:
                        self.paw_prints.append({'x': f['x'], 'y': self.ground_y + 1, 'life': 4.0})
                        f['paw_t'] = 0.22
                elif f['nudge_cd'] <= 0:
                    chase['vx'] = f['dir'] * random.uniform(16.0, 24.0)
                    f['vy'] = -16.0
                    f['on_ground'] = False
                    f['nudge_cd'] = 2.0
                    f['bored_timer'] = 7.0
                    f['happy_timer'] = 0.7
                    self.spawn_puff(chase['x'], self.ground_y - 1, f['dir'] * 8, -7)
            else:
                f['state_timer'] -= dt
                if f['state_timer'] <= 0:
                    if f['state'] == 'idle':
                        f['state'] = 'walk'
                        margin = 12.0
                        tx = random.uniform(margin, max(margin + 1, self.w - margin - 6))
                        if abs(tx - self.cx) < 8:
                            tx = self.cx - 18.0 if tx < self.cx else self.cx + 18.0
                        f['target_x'] = max(margin, min(self.w - margin, tx))
                        f['state_timer'] = random.uniform(3.0, 5.5)
                    else:
                        f['state'] = 'idle'
                        f['state_timer'] = random.uniform(2.8, 5.2)
                if f['state'] == 'walk':
                    dx = f['target_x'] - f['x']
                    if abs(dx) < 2.0:
                        f['state'] = 'idle'
                        f['state_timer'] = random.uniform(2.5, 4.0)
                    else:
                        f['dir'] = 1 if dx > 0 else -1
                        f['x'] += f['dir'] * 8.5 * dt
                        f['gait'] += dt * 7.5
                        f['paw_t'] -= dt
                        if f['paw_t'] <= 0:
                            self.paw_prints.append({'x': f['x'], 'y': self.ground_y + 1, 'life': 4.0})
                            f['paw_t'] = 0.34
        f['x'] = max(8.0, min(self.w - 10.0, f['x']))

        # Ambient snowfall
        for fl in self.flakes:
            fl[1] += fl[2] * dt
            fl[0] += (fl[3] + math.sin(self.time * 1.1 + fl[4]) * 2.0 + self.wind * 18.0) * dt
            if fl[0] < 0:
                fl[0] += self.w
            elif fl[0] >= self.w:
                fl[0] -= self.w
            gx = max(0, min(self.w - 1, int(fl[0])))
            if fl[1] >= self.ground_y - self.ground_snow[gx]:
                if self.ground_snow[gx] < 4.8:
                    self.ground_snow[gx] += 0.05
                fl[1] = -random.uniform(0, 6)
                fl[0] = random.uniform(0, self.w)

        # Swept / shattered puffs
        for p in self.puffs[:]:
            p['vy'] += 32.0 * dt
            p['vx'] *= math.exp(-dt * 1.5)
            p['x'] += (p['vx'] + self.wind * 14.0) * dt
            p['y'] += p['vy'] * dt
            p['life'] -= dt * 0.55
            gx = max(0, min(self.w - 1, int(p['x'])))
            if p['y'] >= self.ground_y - self.ground_snow[gx] or p['life'] <= 0 or p['x'] < -2 or p['x'] >= self.w + 2:
                if p['amt'] > 0:
                    self.deposit_snow(p['x'], p['amt'])
                self.puffs.remove(p)

        # Fading pawprints
        for pr in self.paw_prints[:]:
            pr['life'] -= dt
            if pr['life'] <= 0:
                self.paw_prints.remove(pr)

        # Slow snow accumulation / melt balance & brush trail fade
        avg_snow = sum(self.ground_snow) / max(1, len(self.ground_snow))
        if not self.melting and avg_snow > 4.1:
            self.melting = True
            self.show_toast('Snow too thick · Starting to melt')
        elif self.melting and avg_snow < 2.6:
            self.melting = False
        for x in range(self.w):
            if self.melting:
                self.ground_snow[x] = max(0.0, self.ground_snow[x] - 0.09 * dt)
            elif self.ground_snow[x] < 4.2:
                self.ground_snow[x] += 0.02 * dt
        self.relax_ground_snow()

        for tr in self.brush_trail[:]:
            tr['life'] -= dt * 3.0
            if tr['life'] <= 0:
                self.brush_trail.remove(tr)

    # --- Rendering ---

    def _draw_snowball(self, b: dict, pal: list[tuple[int, int, int]]) -> None:
        r = b['r']
        ri = int(math.ceil(r)) + 1
        cx = int(round(b['x']))
        cy = int(round(b['y']))
        seed = b.get('seed', 0.0)
        rot = b.get('rot', 0.0)
        cr, sr = math.cos(rot), math.sin(rot)
        wob_s = 1.0 / (1.0 + max(0.0, r - 3.0) * 0.18)
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                ang = math.atan2(dy, dx) - rot
                wob = 1.0 + 0.07 * wob_s * math.sin(ang * 3 + seed)
                d = math.hypot(dx, dy * (1.04 if dy > 0 else 1.0))
                tr = r * wob
                if tr < d <= tr + 0.85:
                    self.cv.pxi(cx + dx, cy + dy, pal[1])
                elif d <= tr:
                    rdx = dx * cr + dy * sr
                    rdy = -dx * sr + dy * cr
                    dimple = -0.35 if (math.sin(rdx * 0.8 - seed) * math.cos(rdy * 0.8 + seed)) > 0.78 else 0.0
                    lit = (-dx - dy * 0.9) / max(1.0, r) + dimple
                    self.cv.pxi(cx + dx, cy + dy, pal[8 if lit > 0.34 else (6 if lit < -0.45 else 7)])

    def _draw_snowman(self, sm: dict, pal: list[tuple[int, int, int]]) -> None:
        cx = int(round(sm['x']))
        base_y = int(round(sm['y'] + sm['bounce']))
        b_r = sm['body_r']
        h_r = sm['head_r']
        body_y = base_y - b_r * 0.85
        head_y = body_y - b_r * 0.85 - h_r * 0.65

        self._draw_snowball({'x': cx, 'y': body_y, 'r': b_r, 'seed': sm['seed']}, pal)
        self._draw_snowball({'x': cx, 'y': head_y, 'r': h_r, 'seed': sm['seed'] + 1.5}, pal)

        # Coal buttons
        self.cv.pxi(cx, int(round(body_y - b_r * 0.15)), pal[1])
        self.cv.pxi(cx, int(round(body_y + b_r * 0.35)), pal[1])

        # Cozy scarf
        ny = int(round(head_y + h_r * 0.82))
        sh = max(2, int(round(h_r * 0.9)))
        for dx in range(-sh, sh + 1):
            self.cv.pxi(cx + dx, ny, pal[2 if (dx & 1) == 0 else 4])
        self.cv.pxi(cx + sh, ny + 1, pal[4])
        self.cv.pxi(cx + sh, ny + 2, pal[2])

        # Eyes & carrot nose
        ey = int(round(head_y - h_r * 0.15))
        eo = max(1, int(round(h_r * 0.42)))
        blink = sm['wave_timer'] > 0 and math.sin(self.time * 2.6 + sm['seed']) > 0.93
        self.cv.pxi(cx - eo, ey, pal[3 if blink else 1])
        self.cv.pxi(cx + eo, ey, pal[3 if blink else 1])
        self.cv.pxi(cx, ey + 1, pal[5])
        self.cv.pxi(cx + 1, ey + 1, pal[8])

        # Top hat
        by = int(round(head_y - h_r * 0.92))
        bw = max(2, int(round(h_r * 1.1)))
        hw = max(1, int(round(h_r * 0.7)))
        for dx in range(-bw, bw + 1):
            self.cv.pxi(cx + dx, by, pal[1])
        for hy in range(1, max(3, int(round(h_r * 0.85))) + 1):
            for dx in range(-hw, hw + 1):
                self.cv.pxi(cx + dx, by - hy, pal[5 if hy == 1 else 2])

        # Twig arms (right arm waves!)
        arm_y = int(round(body_y - b_r * 0.25))
        arm_len = max(2, int(round(b_r * 0.85)))
        lx = int(round(cx - b_r))
        rx = int(round(cx + b_r))
        for i in range(1, arm_len + 1):
            self.cv.pxi(lx - i, arm_y - int(round(i * 0.4)), pal[4])
        wave = math.sin(self.time * 11.0) if sm['wave_timer'] > 0 else -0.45
        slope = -0.95 if wave > 0.2 else (-0.25 if wave > -0.25 else 0.4)
        for i in range(1, arm_len + 1):
            self.cv.pxi(rx + i, arm_y + int(round(i * slope)), pal[7 if wave > 0 else 4])

    def render(self) -> bytes:
        cv = self.cv
        pal = PALETTE_PAPER if self.is_paper else PALETTE_INK
        scene = SCENE_COLORS[1 if self.is_paper else 0]

        if self.intro:
            self.intro.render(cv, is_paper=self.is_paper)
            return cv.render_ansi()

        cv.clear(pal[0])
        w, h, gy, cx = self.w, self.h, self.ground_y, self.cx

        # 0. Moon / sun (sets & rises on day/night toggle!)
        mx = max(10, int(w * 0.14))
        my_base = max(6, int(h * 0.18))
        phase = 0.0 if self.theme_t < 0 else (1.0 - abs(self.theme_t * 2.0 - 1.0))
        my = int(round(my_base + (gy + 8 - my_base) * phase * phase))
        rad = max(3, min(6, int(min(w, h) * 0.08)))
        for dy in range(-rad - 3, rad + 4):
            for dx in range(-rad - 3, rad + 4):
                d = math.hypot(dx, dy)
                if self.is_paper:
                    body = d <= rad * 0.78
                    ray = rad * 1.15 < d < rad * 1.55 and (dx == 0 or dy == 0 or abs(dx) == abs(dy))
                    if body or ray:
                        cv.pxi(mx + dx, my + dy, pal[5])
                else:
                    if d <= rad and math.hypot(dx - rad * 0.52, dy + rad * 0.25) > rad * 0.85:
                        cv.pxi(mx + dx, my + dy, pal[7])
                    elif rad * 1.2 < d < rad * 1.55 and ((dx & 1) == 0 and (dy & 1) == 0):
                        cv.pxi(mx + dx, my + dy, pal[2])

        # Distant stars
        for sx, sy, sp in self.bg_stars:
            tw = 0.5 + 0.5 * math.sin(self.time * 0.9 + sp)
            cv.px(sx, sy, pal[4 if tw > 0.76 else 1])

        # Panoramic mountains, hills & distant forest pines
        peaks = (
            (0.06, 0.34, 0.18), (0.20, 0.42, 0.22), (0.36, 0.26, 0.15),
            (0.68, 0.30, 0.17), (0.82, 0.44, 0.22), (0.94, 0.32, 0.18),
        )
        max_mh = gy * 0.78
        for x in range(w):
            nx = x / max(1, w)
            best_h = 0.0
            best_cap = 0.0
            for px_n, ph_n, pw_n in peaks:
                hv = max_mh * ph_n * (1.0 - abs(nx - px_n) / pw_n)
                if hv > best_h:
                    best_h = hv
                    best_cap = max_mh * ph_n * 0.26 + ((x * 5) & 1)
            top = gy - int(round(best_h))
            for y in range(top, gy + 1):
                cv.pxi(x, y, scene['cap'] if (y - top) < best_cap else scene['mount'])
            hill = gy - int(round(max(4.0, gy * 0.16) + math.sin(x * 0.05) * 2.5 + math.sin(x * 0.12 + 2.0) * 1.4))
            for y in range(hill, gy + 1):
                cv.pxi(x, y, scene['hill'])
            for y in range(gy + 2, h):
                if (x * 7 + y * 31) % 23 == 0:
                    cv.pxi(x, y, pal[2])

        # Tiny distant pines along the hill line
        step = max(7, w // 15)
        for tx in range(3, w - 3, step):
            if abs(tx - cx) < max(16, int(w * 0.18)):
                continue
            ph = 6 + ((tx * 7) % 7)
            for i in range(ph):
                half = int(i * 0.34)
                for dx in range(-half, half + 1):
                    cv.pxi(tx + dx, gy - ph + i, scene['pine'])

        # Cozy tiny cabin on left ridge
        cab_x = max(12, int(w * 0.20))
        cab_y = gy - 7
        for ry in range(6):
            for rx in range(-5, 6):
                if ry >= 3 or abs(rx) <= ry * 2 + 1:
                    cv.pxi(cab_x + rx, cab_y + ry, scene['cap'] if ry < 3 else scene['pine'])
        cv.pxi(cab_x - 2, cab_y + 4, scene['window'])
        cv.pxi(cab_x - 1, cab_y + 4, scene['window'])

        # Lantern glow (stepped checkerboard pixel halo!)
        lx, ly = self.lantern_pos()
        if self.lantern_lit:
            flick = 0.88 + 0.12 * math.sin(self.time * 5.2)
            r_out = 9 if flick > 0.9 else 8
            for dy in range(-r_out, r_out + 1):
                for dx in range(-r_out, r_out + 1):
                    d = math.hypot(dx, dy)
                    if d <= r_out and ly + dy <= gy + 1 and ((int(lx) + dx + int(ly) + dy) & 1) == 0:
                        cv.pxi(int(lx) + dx, int(ly) + dy, pal[2 if d < r_out * 0.55 else 1])

        # Horizon line
        for x in range(w):
            cv.pxi(x, gy + 1, pal[2])

        # Trunk & wooden planter stand
        tw = max(2, int(round(2.4 * self.tree_scale)))
        for y in range(self.trunk_top, self.trunk_bot):
            for dx in range(-tw, tw + 1):
                shade = 1 if abs(dx) == tw else (2 if dx < 0 else (3 if dx == 0 else 4))
                cv.pxi(cx + dx, y, pal[shade])
        for y in range(self.trunk_bot - 1, gy + 1):
            half = tw + (3 if y == self.trunk_bot - 1 else 2)
            for dx in range(-half, half + 1):
                lvl = 1 if abs(dx) == half else (5 if y == self.trunk_bot - 1 else (3 if dx < 0 else 4))
                cv.pxi(cx + dx, y, pal[lvl])

        # Back-half ornaments on tree
        for it in self.items:
            if it['on_tree'] and it is not self.drag_obj:
                ix, iy, iz = self.item_screen_pos(it)
                if iz < 0:
                    cv.sprite(SPRITES[it['type']], ix + self.shake_x(iy), iy, pal, dim=3, shadow=False)

        # 6-tier rotating organic monochrome spruce tree!
        for y in range(self.tree_top, self.tree_bot + 1):
            scan_hit = self.show_scan and abs(y - self.scan_y) < 0.9
            r_approx = self.tree_radius(y, 0.0)
            max_r = int(math.ceil(r_approx * 1.25)) + 2
            shx = self.shake_x(y)
            for dx in range(-max_r, max_r + 1):
                x = cx + shx + dx
                if x < 0 or x >= w or abs(dx) > r_approx * 1.26:
                    continue
                ratio = max(-1.0, min(1.0, dx / max(1.0, r_approx)))
                world_phi = math.asin(ratio) - self.angle
                _, tier, local_t, r_actual = self.tier_metrics(y, world_phi)
                if abs(dx) > r_actual:
                    continue

                snow_amt = self.get_snow_level(tier, world_phi)
                tuft = 0.5 + 0.5 * math.sin(world_phi * 6.5 + tier * 1.8)
                is_snow = snow_amt > 0.14 and (0.62 - snow_amt * 0.24) < local_t < 0.90 and tuft > (0.52 - snow_amt * 0.25)
                on_edge = abs(dx) >= r_actual - 1.05

                if scan_hit and on_edge:
                    cv.pxi(x, y, pal[8])
                    continue
                if self.mode_idx == 2:  # Wireframe cut-out
                    if is_snow:
                        cv.pxi(x, y, pal[8])
                    elif on_edge:
                        cv.pxi(x, y, pal[7 if dx < 0 else 4])
                    continue
                if is_snow:
                    cv.pxi(x, y, pal[8 if dx < 0 else 7])
                    continue
                if self.mode_idx == 1:  # Bayer woodcut dithering
                    nx = dx / max(1.0, r_actual)
                    lum = max(0.0, min(1.0, 0.58 - nx * 0.36 - (0.32 if tier > 0 and local_t < 0.22 else 0.0)))
                    sc = lum * 5.2 + 1.0
                    base = int(sc)
                    dith = 1 if (BAYER[y & 3][x & 3] / 16.0) < (sc - base) else 0
                    cv.pxi(x, y, pal[max(1, min(6, base + dith))])
                else:  # Flat 4-tone cel shading
                    if on_edge:
                        tone = 2 if dx < 0 else 1
                    elif tier > 0 and local_t < 0.20:
                        tone = 2
                    elif dx < -r_actual * 0.32:
                        tone = 5
                    elif dx > r_actual * 0.35:
                        tone = 3
                    else:
                        tone = 4
                    if not on_edge and tone == 4 and ((x * 7 + y * 13) % 19 == 0):
                        tone = 5
                    cv.pxi(x, y, pal[tone])

        # Draped 3D garland beads
        n_beads = 120
        for s_idx in range(0, n_beads, 3):
            gt = s_idx / n_beads
            g_phi = gt * math.pi * 2 * 3.1 + self.angle
            if math.cos(g_phi) < -0.02:
                continue
            gy_b = self.tree_top + 4 + gt * max(1.0, self.tree_bot - self.tree_top - 6) + math.sin(g_phi * 2) * 1.1
            gr = self.tree_radius(gy_b, g_phi - self.angle) + 0.3
            cv.px(cx + self.shake_x(gy_b) + math.sin(g_phi) * gr, gy_b, pal[7 if math.cos(g_phi) > 0.4 else 5])

        # Twinkling lights
        span = max(1.0, self.tree_bot - self.tree_top)
        for ry, phi, phase, spd in self.lights:
            wp = phi + self.angle
            if math.cos(wp) < 0.14:
                continue
            ly_p = self.tree_top + ry * span
            r = self.tree_radius(ly_p, phi) * 0.9
            px_l = int(round(cx + self.shake_x(ly_p) + math.sin(wp) * r))
            py_l = int(round(ly_p))
            pulse = 0.5 + 0.5 * math.sin(self.time * spd + phase)
            if pulse > 0.66:
                cv.pxi(px_l, py_l, pal[8])
            if pulse > 0.92:
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.pxi(px_l + ox, py_l + oy, pal[6])

        # Topper star
        star_tw = 0.5 + 0.5 * math.sin(self.time * 2.1)
        stx = cx + self.shake_x(self.tree_top)
        sty = self.tree_top - 2 + int(round(self.squish * 0.5))
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d = math.hypot(dx, dy)
                if 3.2 < d < 4.4 + star_tw and ((dx + dy) & 1) == 0:
                    cv.pxi(stx + dx, sty + dy, pal[3])
        cv.sprite(SPRITES['topperStar'], stx, sty, pal, dim=0 if star_tw > 0.45 else 1)

        # Hinged wooden shelf & removable prop stick (right edge)
        for py_s in range(self.shelf_hinge_y - 3, gy + 1):
            cv.pxi(self.shelf_hinge_x, py_s, pal[3])
            cv.pxi(self.shelf_hinge_x + 1, py_s, pal[2])
        cv.pxi(self.shelf_hinge_x, self.shelf_hinge_y, pal[7])
        cos_s, sin_s = math.cos(self.shelf_angle), math.sin(self.shelf_angle)
        for u in range(self.shelf_len + 1):
            px_s = int(round(self.shelf_hinge_x - cos_s * u))
            py_s = int(round(self.shelf_hinge_y + sin_s * u))
            cv.pxi(px_s, py_s - 1, pal[6])
            cv.pxi(px_s, py_s, pal[4])
            cv.pxi(px_s, py_s + 1, pal[2])
        if self.stick['on_ground']:
            half = self.stick_h // 2
            for dx in range(-half, half + 1):
                cv.pxi(int(round(self.stick['x'])) + dx, gy, pal[5])
                cv.pxi(int(round(self.stick['x'])) + dx, gy + 1, pal[2])
        else:
            half = self.stick_h // 2
            sx = int(round(self.stick['x']))
            sy = int(round(self.stick['y']))
            for dy in range(-half, half + 1):
                cv.pxi(sx - 1, sy + dy, pal[2])
                cv.pxi(sx, sy + dy, pal[6])

        # Ground props (gifts, lantern, pinecones) & static fallen ribbon curls
        cv.sprite(SPRITES['giftLarge'], cx - int(11 * self.tree_scale), gy - 2, pal, shadow=True)
        cv.sprite(SPRITES['giftSmall'], cx - int(6 * self.tree_scale), gy - 2, pal, shadow=True)
        cv.sprite(SPRITES['giftTall'], cx + int(9 * self.tree_scale), gy - 3, pal, shadow=True)
        cv.sprite(SPRITES['giftSmall'], cx + int(14 * self.tree_scale), gy - 2, pal, shadow=True)
        cv.sprite(SPRITES['pinecone'], cx + 2, gy - 1, pal)
        cv.sprite(SPRITES['pinecone'], cx - 3, gy - 1, pal)
        cv.sprite(SPRITES['lantern' if self.lantern_lit else 'lanternOff'], lx, ly, pal, shadow=True)
        curl_l = ('..11..11..', '178711761.', '.11..11...')
        curl_r = ('..11...11.', '167811761.', '.11..11...')
        cv.sprite(curl_l, max(6, int(w * 0.14)), gy + 3, pal, dim=2)
        cv.sprite(curl_r, min(w - 6, int(w * 0.86)), gy + 3, pal, dim=2)

        # Ground snowdrift heightmap
        for x in range(w):
            gh = int(self.ground_snow[x])
            if gh <= 0:
                continue
            top_y = gy - gh + 1
            for y in range(top_y, gy + 1):
                cv.pxi(x, y, pal[8 if y == top_y else (7 if y == top_y + 1 else 6)])

        # Interactive toy props: Easel (shading mode preview), Mailbox (orbit flag), Wind-up Key (auto-spin)
        toys = {t['name']: t for t in self.toy_positions()}
        ex, ey = int(round(toys['easel']['x'])), int(round(toys['easel']['y']))
        for k in range(7):
            cv.pxi(ex - 2 - k // 3, ey - 1 + k, pal[4])
            cv.pxi(ex + 2 + k // 3, ey - 1 + k, pal[4])
        cv.rect(ex - 3, ey - 4, 7, 6, pal[6])
        for jj in range(4):
            for ii in range(5):
                if self.mode_idx == 0:
                    tc = 5 if ii < 2 else 3
                elif self.mode_idx == 1:
                    tc = 2 if BAYER[jj & 3][ii & 3] < ii * 2 + 4 else 7
                else:
                    tc = 7 if (ii + jj) % 3 == 0 else 1
                cv.pxi(ex - 2 + ii, ey - 3 + jj, pal[tc])
        mbx, mby = int(round(toys['mailbox']['x'])), int(round(toys['mailbox']['y']))
        for yy in range(mby, gy + 1):
            cv.pxi(mbx, yy, pal[4])
        cv.rect(mbx - 3, mby - 3, 7, 4, pal[6])
        cv.rect(mbx - 2, mby - 4, 5, 1, pal[8])
        cv.rect(mbx - 1, mby - 2, 3, 1, pal[1])
        if self.show_orbit:
            for yy in range(mby - 6, mby - 1):
                cv.pxi(mbx + 4, yy, pal[7])
            cv.rect(mbx + 5, mby - 6, 2, 2, pal[8])
        else:
            cv.rect(mbx + 4, mby - 2, 3, 1, pal[7])
        kx, ky = int(round(toys['key']['x'])), int(round(toys['key']['y']))
        flip = self.auto_spin and (int(self.time * 6.0) % 2 == 1)
        cv.rect(kx - 2, ky, 3, 1, pal[7])
        if flip:
            cv.rect(kx + 1, ky - 1, 2, 3, pal[7])
            cv.pxi(kx + 1, ky, pal[1])
        else:
            cv.rect(kx + 1, ky - 2, 2, 2, pal[7])
            cv.rect(kx + 1, ky + 1, 2, 2, pal[7])
        for idx, (sx, sy) in enumerate(((ex + 4, ey - 5), (mbx + 4, mby - 7), (kx + 3, ky - 3))):
            if (self.time + idx * 1.7) % 5.0 < 0.35:
                for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.pxi(sx + ox, sy + oy, pal[8])

        # Fading fox pawprints
        for pr in self.paw_prints:
            cv.blend_px(pr['x'], pr['y'], pal[3], min(1.0, pr['life'] / 2.2) * 0.85)

        # Living articulated snow fox!
        f = self.fox
        fscale = max(0.62, min(1.0, self.tree_scale * 0.72))
        if f['state'] == 'hide':
            pose, eye, perk = 'hide', 'sleepy', -0.9
        elif f['state'] == 'bonk':
            pose, eye, perk = 'sit', 'bonk', -0.6
        elif f['happy_timer'] > 0:
            pose, eye, perk = 'happy', 'happy', 0.85
        elif f['state'] == 'chase':
            pose, eye, perk = 'run', 'open', -0.35
        elif f['state'] == 'walk':
            pose, eye, perk = 'walk', 'open', 0.25
        else:
            blink = math.sin(self.time * 1.35) > 0.96
            pose, eye, perk = 'sit', ('blink' if blink else 'open'), 0.45
        draw_articulated_fox(
            cv, f['x'], gy - 0.3, fscale, f['dir'],
            is_paper=self.is_paper,
            pose=pose,
            gait_phase=f['gait'],
            tail_phase=f['tail'],
            eye_mode=eye,
            ear_perk=perk,
            lift=max(0.0, (gy - 1.0) - f['y']),
            speed_norm=0.75 if f['state'] == 'chase' else (0.3 if f['state'] == 'walk' else 0.0),
            breath=math.sin(self.time * 2.8),
            heart_y=(f['heart_y'] if f['heart_timer'] > 0 else None),
            shadow_col=pal[3],
        )

        # Helper for crisp 4-corner hover selection brackets!
        def draw_corners(x0: int, y0: int, x1: int, y1: int) -> None:
            cv.pxi(x0, y0, pal[8])
            cv.pxi(x1, y0, pal[8])
            cv.pxi(x0, y1, pal[8])
            cv.pxi(x1, y1, pal[8])

        # Snowmen & snowballs (+ 4-corner hover reticles!)
        for sm in self.snowmen:
            self._draw_snowman(sm, pal)
            if sm is self.hover_snowman and self.drag_mode == 'idle' and not self.screensaver_mode:
                bx, by = int(round(sm['x'])), int(round(sm['y'] + sm['bounce']))
                half = int(round(sm['body_r'])) + 2
                top = int(round(by - sm['body_r'] * 1.8 - sm['head_r'] * 1.8)) - 2
                draw_corners(bx - half, top, bx + half, by + 1)
        for b in self.snowballs:
            self._draw_snowball(b, pal)
            if b is self.hover_ball and self.drag_mode == 'idle' and not self.screensaver_mode:
                bx, by, br = int(round(b['x'])), int(round(b['y'])), int(round(b['r'])) + 2
                draw_corners(bx - br, by - br, bx + br, by + br)

        # Hover reticle on removable prop stick or tilted shelf plank
        if self.drag_mode == 'idle' and not self.screensaver_mode:
            if self.hover_stick:
                sx, sy = int(round(self.stick['x'])), int(round(self.stick['y']))
                hh = self.stick_h // 2 + 1
                if self.stick['on_ground']:
                    draw_corners(sx - hh, gy - 2, sx + hh, gy + 2)
                else:
                    draw_corners(sx - 3, sy - hh, sx + 2, sy + hh)
            elif self.hover_shelf:
                lx_s = int(round(self.shelf_hinge_x - math.cos(self.shelf_angle) * self.shelf_len))
                ly_s = int(round(self.shelf_hinge_y + math.sin(self.shelf_angle) * self.shelf_len))
                draw_corners(lx_s - 1, self.shelf_hinge_y - 2, self.shelf_hinge_x + 1, ly_s + 2)

        # Front-half ornaments & shelf/ground ornaments (+ 4-corner hover reticle!)
        for it in self.items:
            if it is self.drag_obj and self.drag_mode == 'item':
                continue
            ix, iy, iz = self.item_screen_pos(it)
            if it['on_tree']:
                if iz < 0:
                    continue
                shx = self.shake_x(iy)
                cv.pxi(int(round(ix + shx)), int(round(iy)) - 2, pal[5])
                cv.sprite(SPRITES[it['type']], ix + shx, iy, pal, dim=1 if iz < 0.35 else 0, shadow=True)
                hx, hy = int(round(ix + shx)), int(round(iy))
            else:
                cv.sprite(SPRITES[it['type']], ix, iy, pal, shadow=True)
                hx, hy = int(round(ix)), int(round(iy))
            if it is self.hover_item and self.drag_mode == 'idle' and not self.screensaver_mode:
                draw_corners(hx - 4, hy - 4, hx + 4, hy + 4)

        # Scanline cross-section
        if self.show_scan:
            sy = int(round(self.scan_y))
            r = int(round(self.tree_radius(sy, 0.0) * 1.2)) + 5
            for x in range(max(0, cx - r), min(w, cx + r + 1), 2):
                cv.pxi(x, sy, pal[7])

        # Wind streaks (FIXED: spans full terminal width `w` instead of fixed 240!)
        if self.wind > 0.2:
            for i in range(9):
                wx = ((self.time * (85 + i * 7) + i * 37) % (w + 24)) - 12
                wy = 6 + ((i * 23) % max(8, gy - 8))
                for k in range(8):
                    if k % 4 != 3:
                        cv.px(wx + k, wy + math.sin((wx + k) * 0.14) * 1.2, pal[5 if k > 5 else 3])

        # Brush trail, falling snow & puffs
        for tr in self.brush_trail:
            cv.px(tr['x'], tr['y'], pal[7])
        for fl in self.flakes:
            cv.px(fl[0], fl[1], pal[8 if fl[5] else 6])
        for p in self.puffs:
            cv.px(p['x'], p['y'], pal[8])
            if p['big']:
                cv.px(p['x'] + 1, p['y'], pal[7])

        # Active dragged ornament & snap crosshair over the tree
        if self.drag_mode == 'item' and self.drag_obj:
            if self.is_in_tree(self.drag_px, self.drag_py):
                tx, ty = int(round(self.drag_px)), int(round(self.drag_py))
                for ox, oy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                    cv.pxi(tx + ox, ty + oy, pal[7])
            cv.sprite(SPRITES[self.drag_obj['type']], self.drag_px, self.drag_py - 1, pal, shadow=True)

        # Sky MERRY CHRISTMAS particles
        if self.sky_text_active:
            for i, sp in enumerate(self.sky_particles):
                if sp['delay'] > 0 or (self.sky_age > 9.0 and ((i * 7) % 11) / 11 < (self.sky_age - 9.0) / 1.5):
                    continue
                tw = 0.5 + 0.5 * math.sin(self.time * 2.2 + sp['phase']) if sp['arrived'] else 1.0
                cv.px(sp['x'], sp['y'], pal[8 if tw > 0.25 else 7])

        # Day/night Bayer pixel veil transition
        veil = 0.0 if self.theme_t < 0 else (1.0 - abs(self.theme_t - 0.5) * 6.0)
        if veil > 0:
            for y in range(h):
                row_b = BAYER[y & 3]
                base = y * w
                for x in range(w):
                    if row_b[x & 3] < veil * 16.0:
                        cv.pixels[base + x] = pal[0]

        # Orbiting typography ring (text overlay!)
        if self.show_orbit:
            otext = 'SILENT NIGHT · NO.25 · 2027 · '
            rx = max(14.0, self.tree_radius(self.tree_bot - 4, 0.0) * 1.65)
            ry = 4.2
            oy_mid = (self.tree_top + self.tree_bot) * 0.56
            for i, ch in enumerate(otext):
                a = self.angle * 0.8 + (i / len(otext)) * math.pi * 2
                if math.cos(a) > -0.15:
                    oc = int(round(cx + math.sin(a) * rx))
                    orow = int(round((oy_mid + math.cos(a) * ry) / 2))
                    cv.put_text(orow, oc, ch, pal[8 if math.cos(a) > 0.4 else 5], None)

        # Optional minimal screensaver / overlay clock (upper right)
        if self.show_clock:
            now = datetime.datetime.now()
            clock_str = now.strftime('%H:%M')
            date_str = now.strftime('%m/%d')
            cv.put_text(1, max(1, cv.cols - 7), clock_str, pal[7], None)
            cv.put_text(2, max(1, cv.cols - 7), date_str, pal[4], None)

        # Minimal fading toast & optional HUD (hidden cleanly in screensaver!)
        if not self.screensaver_mode and not self.idle_screensaver:
            if self.toast:
                cv.put_text_center(1, f' {self.toast} ', pal[8], pal[2])
            if self.show_help:
                help_lines = (
                    '←/→ Spin  Space Wind  w Sweep  b Snowball  n Snowman  [/] Push  f Pet fox',
                    'l Lantern  x Stick  m Texture  t Day/Night  r Spin  o Orbit  p Scan  i Intro  s Screen  q Quit',
                )
                r0 = max(1, cv.rows - 3)
                cv.put_text_center(r0, f' {help_lines[0]} ', pal[8], pal[1])
                cv.put_text_center(r0 + 1, f' {help_lines[1]} ', pal[7], pal[1])
            bar = f' NO.25·Cedar  {MODES[self.mode_idx]}  {"Paper" if self.is_paper else "Ink"}  Snow {int(round(sum(self.snow_map)/len(self.snow_map)*100)):02d}%  Balls {len(self.snowballs)}  ? Help  s Screen  q Quit '
            cv.put_text_center(cv.rows - 1, bar, pal[6], pal[1])

        return cv.render_ansi()


# ---------------------------------------------------------------------------
# Input Parsing (UTF-8 keys, arrows, SGR mouse)
# ---------------------------------------------------------------------------

SGR_MOUSE_RE = re.compile(r'\x1b\[<(\d+);(\d+);(\d+)([mM])')


def read_events(timeout: float) -> list[tuple]:
    events: list[tuple] = []
    r, _, _ = select.select([sys.stdin], [], [], timeout)
    if not r:
        return events
    data = os.read(sys.stdin.fileno(), 4096)
    if not data:
        return events
    # Drain any remaining buffered bytes immediately
    while True:
        r2, _, _ = select.select([sys.stdin], [], [], 0.0)
        if not r2:
            break
        more = os.read(sys.stdin.fileno(), 4096)
        if not more:
            break
        data += more

    s = data.decode('utf-8', errors='ignore')
    i = 0
    n = len(s)
    while i < n:
        if s[i] == '\x1b':
            m = SGR_MOUSE_RE.match(s, i)
            if m:
                btn = int(m.group(1))
                col = int(m.group(2))
                row = int(m.group(3))
                rel = m.group(4) == 'm'
                events.append(('mouse', btn, col, row, rel))
                i = m.end()
                continue
            if i + 2 < n and s[i + 1] == '[':
                code = s[i + 2]
                arrow_map = {'A': 'up', 'B': 'down', 'C': 'right', 'D': 'left'}
                if code in arrow_map:
                    events.append(('key', arrow_map[code]))
                    i += 3
                    continue
                # Skip unknown CSI sequence cleanly
                j = i + 2
                while j < n and not (0x40 <= ord(s[j]) <= 0x7E):
                    j += 1
                i = min(n, j + 1)
                continue
            events.append(('key', '\x1b'))
            i += 1
        else:
            events.append(('key', s[i]))
            i += 1
    return events


# ---------------------------------------------------------------------------
# CLI & Main Loop
# ---------------------------------------------------------------------------


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog='cedar',
        description='NO.25 · Cedar — Monochrome pixel winter terminal game & screensaver',
    )
    p.add_argument('--version', action='version', version=f'%(prog)s {VERSION}')
    p.add_argument('-s', '--screensaver', action='store_true', help='screensaver mode (no HUD, press any key to exit)')
    p.add_argument('--clock', action='store_true', help='show a minimal clock and date in the top-right corner')
    p.add_argument('--paper', action='store_true', help='start with the warm paper daytime theme')
    p.add_argument('--mode', choices=('pixel', 'bayer', 'wire'), default='pixel', help='texture mode')
    p.add_argument('--no-intro', action='store_true', help='skip the snow fox intro animation')
    p.add_argument('--intro', action='store_true', help='play the snow fox intro before the screensaver too')
    p.add_argument('--idle', type=float, default=60.0, help='idle seconds before auto-screensaver (0 disables, default 60)')
    p.add_argument('--fps', type=float, default=24.0, help='target frame rate (default 24)')
    p.add_argument('--demo-fox', action='store_true', help='loop the snow fox intro animation')
    p.add_argument('--snapshot', type=float, default=-1.0, help='render one frame to stdout and exit (simulated seconds, for tests)')
    return p.parse_args()


def run_snapshot(args: argparse.Namespace) -> None:
    game = CedarGame(args)
    t = max(0.0, args.snapshot)
    step = 1.0 / 30.0
    elapsed = 0.0
    while elapsed < t:
        dt = min(step, t - elapsed)
        game.update(dt)
        elapsed += dt
    sys.stdout.buffer.write(game.render())
    sys.stdout.buffer.write(b'\n')
    sys.stdout.buffer.flush()


def main() -> None:
    args = parse_args()
    if args.snapshot >= 0.0:
        run_snapshot(args)
        return

    fd = sys.stdin.fileno()
    is_tty = sys.stdin.isatty() and sys.stdout.isatty()
    if not is_tty:
        run_snapshot(argparse.Namespace(**{**vars(args), 'snapshot': 0.2}))
        return

    old_attrs = termios.tcgetattr(fd)
    resized = {'flag': False}
    stopping = {'flag': False}

    def on_winch(_sig: int, _frame: object) -> None:
        resized['flag'] = True

    def on_term(_sig: int, _frame: object) -> None:
        stopping['flag'] = True

    signal.signal(signal.SIGWINCH, on_winch)
    signal.signal(signal.SIGTERM, on_term)
    signal.signal(signal.SIGINT, on_term)

    game = CedarGame(args)
    frame_dt = 1.0 / max(5.0, min(60.0, args.fps))

    # Enter alt screen, hide cursor, enable SGR any-motion mouse tracking (for hover reticles!)
    os.write(1, b'\x1b[?1049h\x1b[?25l\x1b[?1000h\x1b[?1003h\x1b[?1006h\x1b[2J')
    try:
        tty.setraw(fd)
        last = time.monotonic()
        running = True
        while running and not stopping['flag']:
            now = time.monotonic()
            dt = min(0.06, max(0.001, now - last))
            last = now

            if resized['flag']:
                resized['flag'] = False
                cols, rows = shutil.get_terminal_size((100, 32))
                game._apply_layout(cols, rows, reset_world=False)
                os.write(1, b'\x1b[2J')

            game.update(dt)
            os.write(1, game.render())

            spent = time.monotonic() - now
            wait = max(0.005, frame_dt - spent)
            for ev in read_events(wait):
                if ev[0] == 'key':
                    if not game.handle_key(ev[1]):
                        running = False
                        break
                elif ev[0] == 'mouse':
                    if not game.handle_mouse(ev[1], ev[2], ev[3], ev[4]):
                        running = False
                        break
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_attrs)
        os.write(1, b'\x1b[?1006l\x1b[?1003l\x1b[?1000l\x1b[?25h\x1b[0m\x1b[?1049l')


if __name__ == '__main__':
    main()
