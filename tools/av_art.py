#!/usr/bin/env python3
"""64x64 pixel-art icons for the Annoying Villagers item port.

Uses the supersampled Sketch helpers from item_art.py. Every item gets a
hand-drawn, shaded 64x64 RGBA icon based on its class and material palette.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageChops, ImageDraw

import item_art as A


def pal(base, hi, lo):
    return {"base": base, "hi": hi, "lo": lo}


P = {
    "legendary": pal((224, 176, 58), (255, 246, 184), (128, 76, 18)),
    "divine": pal((244, 214, 112), (255, 252, 220), (150, 96, 24)),
    "dark": pal((55, 42, 78), (150, 124, 210), (22, 16, 34)),
    "blackfire": pal((46, 32, 36), (214, 66, 46), (14, 8, 10)),
    "blueflame": pal((36, 112, 186), (154, 236, 255), (12, 40, 82)),
    "steel": pal((156, 166, 178), (236, 243, 250), (66, 74, 84)),
    "iron": pal((198, 201, 206), (248, 250, 253), (104, 108, 114)),
    "netherite": pal((66, 58, 66), (154, 140, 154), (28, 24, 30)),
    "diamond": pal((62, 206, 206), (184, 252, 246), (20, 102, 118)),
    "ruby": pal((186, 34, 58), (255, 148, 154), (82, 10, 28)),
    "emerald": pal((38, 178, 86), (158, 248, 178), (12, 78, 42)),
    "gold": pal((220, 170, 58), (255, 240, 164), (122, 82, 22)),
    "redsteel": pal((148, 48, 46), (232, 112, 92), (66, 18, 18)),
    "crimson": pal((132, 30, 48), (244, 96, 100), (56, 10, 20)),
    "hacker": pal((36, 56, 48), (114, 255, 152), (12, 20, 18)),
    "orange": pal((206, 122, 42), (255, 204, 122), (108, 52, 14)),
    "violet": pal((96, 56, 170), (206, 170, 255), (42, 22, 82)),
    "blueknight": pal((44, 82, 156), (128, 178, 255), (18, 34, 78)),
    "redknight": pal((148, 44, 44), (238, 110, 102), (68, 16, 16)),
    "greenknight": pal((44, 128, 58), (142, 224, 142), (16, 58, 26)),
    "purpleknight": pal((104, 50, 140), (204, 150, 240), (46, 18, 68)),
    "unlight": pal((178, 214, 220), (244, 255, 255), (96, 134, 146)),
    "compressed": pal((42, 196, 206), (206, 255, 255), (10, 86, 108)),
    "demon": pal((30, 86, 158), (110, 208, 255), (10, 30, 72)),
    "scout": pal((138, 118, 92), (214, 198, 166), (68, 54, 38)),
    "wood": pal((150, 112, 66), (214, 176, 118), (78, 54, 28)),
    "white": pal((226, 226, 218), (255, 255, 250), (134, 134, 126)),
}


# ---------------------------------------------------------------------------
# Blades, polearms, shields
# ---------------------------------------------------------------------------

def draw_spear(pal_, wide=0.85, double=False, trident=False):
    sk = A.Sketch()
    A.draw_handle(sk, (3.4, 13.7), (10.4, 5.3), 0.92, P["wood"], wrap=True, pommel=True, seed=3)
    ux, uy = 0.78, -0.62
    nx, ny = 0.62, 0.78
    bx, by = 10.2, 5.7
    if trident:
        base = (bx, by)
        tipc = (13.9, 1.9)
        # central prong
        pts = [(base[0] + nx * 0.55, base[1] + ny * 0.55),
               (tipc[0] + nx * 0.10, tipc[1] + ny * 0.10),
               (tipc[0] + ux * 0.8, tipc[1] + uy * 0.8),
               (tipc[0] - nx * 0.10, tipc[1] - ny * 0.10),
               (base[0] - nx * 0.55, base[1] - ny * 0.55)]
        sk.poly(pts, pal_, angle=55)
        for side in (-1, 1):
            p0 = (bx + nx * side * 1.5, by + ny * side * 1.5)
            p1 = (11.9 + nx * side * 1.9, 2.7 + ny * side * 1.9)
            sk.stroke([p0, p1], 0.56, pal_, angle=55)
            sk.poly([(p1[0] + nx * 0.28, p1[1] + ny * 0.28),
                     (13.7 + nx * side * 2.25, 1.2 + ny * side * 2.25),
                     (p1[0] - nx * 0.28, p1[1] - ny * 0.28)], pal_, angle=55)
        sk.rrect([bx - 0.95, by - 0.62, bx + 0.95, by + 0.62], 0.25, pal_, angle=45)
        # glowing core
        sk.stroke([(6.2, 10.1), (11.4, 4.5)], 0.20, flat=(150, 238, 255, 190))
    else:
        tip = (13.7, 2.1)
        base2 = (bx, by)
        w = wide
        pts = [(base2[0] + nx * 0.32, base2[1] + ny * 0.32),
               (base2[0] + ux * 0.9 + nx * w, base2[1] + uy * 0.9 + ny * w),
               (tip[0], tip[1]),
               (base2[0] + ux * 0.9 - nx * w, base2[1] + uy * 0.9 - ny * w),
               (base2[0] - nx * 0.32, base2[1] - ny * 0.32)]
        m = sk.poly(pts, pal_, angle=55)
        def det(d):
            A.dline(d, [(base2[0] + ux * 0.8 + nx * w * 0.8, base2[1] + uy * 0.8 + ny * w * 0.8),
                        (tip[0] - ux * 0.2 + nx * 0.1, tip[1] - uy * 0.2 + ny * 0.1)],
                     A.C(pal_["hi"], 230), 0.26)
            A.dline(d, [(base2[0] + ux * 0.6, base2[1] + uy * 0.6),
                        (tip[0] - ux * 0.5, tip[1] - uy * 0.5)], A.C(pal_["lo"], 140), 0.16)
            A.dglint(d, 11.5, 4.2, 0.55)
        sk.paint(m, det)
        sk.rrect([bx - 0.7, by - 0.42, bx + 0.7, by + 0.42], 0.18,
                 stops=[(0, P["gold"]["hi"]), (0.5, P["gold"]["base"]), (1, P["gold"]["lo"])], angle=45)
        if double:
            # rear counterweight blade
            sk.poly([(bx - ux * 0.5 + nx * 0.3, by - uy * 0.5 + ny * 0.3),
                     (bx - ux * 2.0, by - uy * 2.0),
                     (bx - ux * 0.5 - nx * 0.3, by - uy * 0.5 - ny * 0.3)], pal_, angle=45)
    return A.finish(sk)


def draw_halberd(pal_, double=False, battleaxe=False):
    sk = A.Sketch()
    A.draw_handle(sk, (3.2, 13.8), (10.6, 5.0), 0.95, P["wood"], wrap=True, pommel=True, seed=5)
    # top spike
    sk.poly([(10.4, 5.3), (13.8, 1.4), (10.9, 4.6), (10.1, 5.0)], pal_, angle=55)
    # crescent axe head
    outer = A.crescent_poly((8.6, 5.8), (12.3, 5.2), (11.4, 2.1), (9.7, 4.5), 14)
    m = sk.poly(outer, pal_, angle=65)
    def det(d):
        A.dline(d, outer[:15], A.C(pal_["hi"], 225), 0.28)
        A.dline(d, outer[15:], A.C(pal_["lo"], 150), 0.22)
        A.dglint(d, 10.8, 4.4, 0.5)
    sk.paint(m, det)
    if double or battleaxe:
        mirror = [(16 - x, y) for x, y in outer]
        sk.poly(mirror, pal_, angle=115)
        sk.stroke([(8.8, 5.7), (12.1, 5.2)], 0.5, pal_, angle=45)
    else:
        sk.stroke([(9.0, 5.7), (10.2, 5.1)], 0.55, pal_, angle=45)
    if battleaxe:
        sk.poly([(8.4, 7.1), (11.9, 6.7), (10.1, 8.8)], pal_, angle=70)
    return A.finish(sk)


def draw_hooked_sword(pal_, glow=None):
    sk = A.Sketch()
    A._draw_sword(sk, pal_, P["wood"], "cutlass")
    # hooked barb near the tip
    sk.stroke([(11.9, 2.7), (13.5, 2.5), (13.8, 3.8), (12.9, 4.4)], 0.52, pal_, angle=45)
    if glow:
        sk.stroke([(6.6, 8.7), (11.2, 4.1)], 0.20, flat=A.C(glow, 190))
    return A.finish(sk)


def draw_shield(pal_, trim, emblem="gem"):
    sk = A.Sketch()
    outline = [(8.0, 1.7), (13.3, 3.3), (13.4, 8.3), (12.2, 11.8), (8.0, 14.6),
               (3.8, 11.8), (2.6, 8.3), (2.7, 3.3)]
    m = sk.poly(outline, pal_, angle=115)
    inner = [(8.0, 3.0), (11.9, 4.2), (12.0, 8.1), (11.0, 10.9), (8.0, 13.1),
             (5.0, 10.9), (4.0, 8.1), (4.1, 4.2)]
    sk.poly(inner, stops=[(0, pal_["lo"]), (0.45, pal_["base"]), (1, pal_["hi"])], angle=90)
    rim = ImageChops.subtract(A._make_poly_mask(outline), A._make_poly_mask(inner))
    sk._add(rim, A.pal_stops(trim), 60)
    def det(d):
        A.dline(d, outline[:5], A.C(trim["hi"], 225), 0.28)
        A.dline(d, [(8.0, 3.1), (8.0, 12.9)], A.C(trim["lo"], 150), 0.30)
        A.dline(d, [(4.3, 7.9), (11.7, 7.9)], A.C(trim["lo"], 150), 0.30)
        if emblem == "gem":
            A.dpoly(d, [(8.0, 5.9), (9.7, 7.8), (8.0, 10.3), (6.3, 7.8)], A.C(pal_["hi"], 245))
            A.dpoly(d, [(8.0, 6.5), (9.1, 7.8), (8.0, 9.4), (6.9, 7.8)], A.C(trim["hi"], 245))
        elif emblem == "sun":
            A.dellipse(d, [6.6, 6.4, 9.4, 9.2], A.C(trim["hi"], 240))
            A.dellipse(d, [7.25, 7.05, 8.75, 8.55], A.C(pal_["lo"], 230))
        elif emblem == "skull":
            A.dellipse(d, [5.9, 5.8, 10.1, 10.4], A.C(pal_["hi"], 235))
            A.dellipse(d, [6.6, 7.0, 7.5, 8.1], (24, 18, 22, 245))
            A.dellipse(d, [8.5, 7.0, 9.4, 8.1], (24, 18, 22, 245))
            A.drect(d, [7.2, 9.4, 8.8, 10.7], A.C(trim["lo"], 235), radius=0.12)
        A.dglint(d, 5.1, 3.6, 0.55)
        A.dglint(d, 11.1, 5.2, 0.38)
    sk.paint(ImageChops.multiply(m, A._make_poly_mask(outline)), det)
    return A.finish(sk)


# ---------------------------------------------------------------------------
# Armour
# ---------------------------------------------------------------------------

def draw_armor(kind, pal_, trim=None, crest=False, horns=False):
    trim = trim or P["gold"]
    sk = A.Sketch()
    if kind == "helmet":
        # neck/back plate
        sk.poly([(3.3, 8.8), (12.7, 8.8), (11.9, 12.7), (8.0, 14.2), (4.1, 12.7)], pal_, angle=100)
        dome = [(2.7, 9.7), (2.6, 6.5), (4.1, 3.6), (6.6, 2.1), (8.0, 1.5),
                (9.4, 2.1), (11.9, 3.6), (13.4, 6.5), (13.3, 9.7)]
        m = sk.poly(dome, pal_, angle=112)
        # face opening
        sk.rrect([5.0, 6.5, 11.0, 13.3], 0.65, flat=(30, 24, 30))
        # cheek guards
        sk.poly([(2.9, 8.7), (5.2, 8.9), (5.3, 12.8), (3.7, 12.0)], pal_, angle=95)
        sk.poly([(13.1, 8.7), (10.8, 8.9), (10.7, 12.8), (12.3, 12.0)], pal_, angle=85)
        # brow trim
        brow = [(3.6, 6.5), (8.0, 5.0), (12.4, 6.5), (11.9, 7.6), (8.0, 6.3), (4.1, 7.6)]
        sk.poly(brow, trim, angle=90)
        # nose guard
        sk.rrect([7.35, 5.2, 8.65, 13.5], 0.28, trim, angle=90)
        if crest:
            sk.poly([(6.4, 2.4), (7.3, 0.5), (8.0, 0.2), (8.7, 0.5), (9.6, 2.4), (8.0, 3.0)],
                    pal_ if pal_ is not None else trim, angle=100)
        if horns:
            for side in (-1, 1):
                pts = [(8.0 + side * 4.6, 4.1), (8.0 + side * 6.1, 2.2),
                       (8.0 + side * 5.7, 0.7), (8.0 + side * 4.2, 2.9)]
                sk.poly(pts, trim if side < 0 else pal_, angle=70)
        def det(d):
            A.dline(d, [(3.4, 6.1), (5.4, 3.7), (8.0, 2.5)], A.C(pal_["hi"], 225), 0.30)
            A.dline(d, [(3.0, 9.5), (3.3, 11.3)], A.C(pal_["lo"], 170), 0.22)
            A.dline(d, [(4.0, 7.6), (6.8, 6.8)], A.C(trim["hi"], 215), 0.22)
            A.dline(d, [(9.2, 6.8), (12.0, 7.6)], A.C(trim["hi"], 215), 0.22)
            A.dline(d, [(5.3, 9.2), (5.3, 12.4)], A.C(pal_["lo"], 170), 0.18)
            A.dline(d, [(10.7, 9.2), (10.7, 12.4)], A.C(pal_["lo"], 170), 0.18)
            A.dglint(d, 5.8, 3.3, 0.55)
        sk.paint(m, det)
        # trim highlight overlay
        sk.paint(ImageChops.multiply(m, A._make_poly_mask(brow)),
                 lambda d: A.dline(d, [(4.1, 6.9), (8.0, 5.7), (11.9, 6.9)],
                                   A.C(trim["hi"], 230), 0.20))
    elif kind == "chestplate":
        # pauldrons
        for side, angle in ((-1, 115), (1, 65)):
            pts = [(8.0 + side * 6.7, 3.2), (8.0 + side * 3.8, 2.3),
                   (8.0 + side * 2.9, 4.9), (8.0 + side * 4.4, 7.3),
                   (8.0 + side * 7.1, 6.7)]
            sk.poly(pts, pal_, angle=angle)
            sk.rrect([8.0 + side * 5.3 - 0.55, 4.7, 8.0 + side * 5.3 + 0.55, 5.8],
                     0.20, trim, angle=90)
        torso = [(4.2, 3.4), (6.2, 2.5), (9.8, 2.5), (11.8, 3.4), (13.0, 6.2),
                 (12.4, 9.2), (11.7, 12.8), (4.3, 12.8), (3.6, 9.2), (3.0, 6.2)]
        m = sk.poly(torso, pal_, angle=110)
        sk.ellipse([6.1, 1.7, 9.9, 4.4], flat=(32, 26, 32))
        # chest trim / emblem
        sk.poly([(4.1, 8.9), (8.0, 8.0), (11.9, 8.9), (11.5, 10.2), (8.0, 9.5), (4.5, 10.2)],
                trim, angle=90)
        sk.poly([(7.1, 4.2), (8.9, 4.2), (8.9, 7.6), (8.0, 8.5), (7.1, 7.6)], trim, angle=90)
        sk.poly([(6.6, 5.2), (9.4, 5.2), (9.4, 6.2), (8.0, 7.1), (6.6, 6.2)], pal_, angle=90)
        def det(d):
            A.dline(d, [(4.4, 3.8), (3.7, 6.2), (4.0, 8.7)], A.C(pal_["lo"], 175), 0.22)
            A.dline(d, [(11.6, 3.8), (12.3, 6.2), (12.0, 8.7)], A.C(pal_["lo"], 175), 0.22)
            A.dline(d, [(4.6, 11.4), (11.4, 11.4)], A.C(trim["lo"], 170), 0.22)
            A.dline(d, [(4.35, 12.45), (11.65, 12.45)], A.C(pal_["lo"], 200), 0.24)
            A.dline(d, [(4.8, 3.35), (7.2, 2.65)], A.C(pal_["hi"], 210), 0.24)
            A.dglint(d, 4.5, 4.9, 0.52)
            A.dglint(d, 12.1, 4.2, 0.38)
        sk.paint(m, det)
        sk.paint(ImageChops.multiply(m, A._make_poly_mask([(4.1, 8.9), (8.0, 8.0), (11.9, 8.9),
                                                           (11.5, 10.2), (8.0, 9.5), (4.5, 10.2)])),
                 lambda d: A.dline(d, [(4.7, 9.2), (8.0, 8.5), (11.3, 9.2)],
                                   A.C(trim["hi"], 225), 0.20))
    elif kind == "leggings":
        # waistband
        sk.rrect([4.1, 2.4, 11.9, 5.4], 0.48, pal_, angle=100)
        left = [(4.25, 4.6), (7.9, 4.6), (7.65, 7.8), (7.25, 13.9), (4.05, 13.9), (3.65, 8.3)]
        right = [(8.1, 4.6), (11.75, 4.6), (12.35, 8.3), (11.95, 13.9), (8.75, 13.9), (8.35, 7.8)]
        for pts, angle in ((left, 112), (right, 68)):
            m = sk.poly(pts, pal_, angle=angle)
            def det(d, is_right=pts is right):
                sx = 1 if is_right else -1
                A.dline(d, [(4.9 if not is_right else 11.1, 5.0), (4.3 if not is_right else 11.7, 9.0),
                            (4.4 if not is_right else 11.6, 13.4)], A.C(pal_["lo"], 175), 0.22)
                # knee plate
                kx = 5.9 if not is_right else 10.1
                A.dpoly(d, [(kx - 1.25, 8.3), (kx, 8.0), (kx + 1.25, 8.3),
                            (kx + 0.95, 10.4), (kx, 11.1), (kx - 0.95, 10.4)],
                        A.C(trim["base"], 240))
                A.dline(d, [(kx - 0.85, 8.65), (kx, 8.35), (kx + 0.85, 8.65)],
                        A.C(trim["hi"], 235), 0.20)
                A.dline(d, [(3.9 if not is_right else 12.1, 4.9), (4.3 if not is_right else 11.7, 7.3)],
                        A.C(pal_["hi"], 200), 0.20)
                A.dline(d, [(4.1 if not is_right else 11.9, 12.9), (11.9 if is_right else 4.1, 12.9)],
                        A.C(pal_["lo"], 200), 0.20)
            sk.paint(m, det)
        sk.paint(ImageChops.multiply(sk.im.getchannel("A").point(lambda a: 255 if a > 100 else 0),
                                     A._make_poly_mask([(4.1, 2.4), (11.9, 2.4), (11.9, 5.4), (4.1, 5.4)])),
                 lambda d: (
                     A.dline(d, [(4.4, 2.9), (11.6, 2.9)], A.C(pal_["hi"], 185), 0.20),
                     A.dline(d, [(4.4, 4.6), (11.6, 4.6)], A.C(trim["base"], 220), 0.34),
                     A.dline(d, [(6.8, 4.35), (9.2, 4.35)], A.C(trim["hi"], 235), 0.18),
                     A.dglint(d, 5.0, 3.2, 0.42)))
    else:  # boots
        for ox, ang in ((0.0, 112),):
            pass
        # back boot
        sk.poly([(8.1, 5.3), (12.3, 5.3), (12.0, 9.6), (14.4, 10.6), (14.9, 12.5),
                 (14.1, 13.5), (7.9, 13.5), (7.5, 11.4), (8.0, 9.0)], pal_, angle=70)
        sk.rrect([7.8, 12.8, 14.8, 13.9], 0.22, flat=(34, 28, 32))
        # front boot
        sk.poly([(3.8, 2.6), (9.2, 2.6), (9.1, 7.8), (12.4, 9.4), (13.5, 11.2),
                 (12.8, 12.4), (3.8, 12.8), (3.0, 11.2), (3.7, 8.8)], pal_, angle=112)
        sk.rrect([3.0, 12.0, 13.2, 13.5], 0.26, flat=(32, 26, 30))
        sk.poly([(3.9, 3.0), (9.1, 3.0), (9.0, 4.4), (3.8, 4.4)], trim, angle=90)
        def det(d):
            A.dline(d, [(4.2, 4.9), (4.5, 7.8), (4.1, 11.7)], A.C(pal_["lo"], 170), 0.22)
            A.dline(d, [(6.4, 3.4), (6.5, 8.6)], A.C(pal_["lo"], 170), 0.18)
            A.dline(d, [(4.3, 8.2), (9.6, 8.2)], A.C(trim["base"], 230), 0.34)
            A.dline(d, [(4.3, 8.0), (9.6, 8.0)], A.C(trim["hi"], 165), 0.14)
            A.dline(d, [(8.7, 9.5), (11.8, 10.2), (12.9, 11.4)], A.C(pal_["hi"], 185), 0.24)
            A.dline(d, [(4.0, 12.2), (12.6, 12.2)], A.C(pal_["lo"], 215), 0.20)
            A.dline(d, [(9.0, 6.0), (11.6, 6.0)], A.C(trim["base"], 225), 0.30)
            A.dglint(d, 5.1, 4.3, 0.50)
            A.dglint(d, 12.8, 11.0, 0.38)
        sk.paint(ImageChops.multiply(sk.im.getchannel("A").point(lambda a: 255 if a > 90 else 0),
                                     A._make_poly_mask([(3, 2.4), (13.5, 2.4), (15, 14), (3, 14)])), det)
    return A.finish(sk)


# ---------------------------------------------------------------------------
# Misc items
# ---------------------------------------------------------------------------

def draw_book(pal_, mark="eye"):
    sk = A.Sketch()
    # page block
    sk.poly([(2.9, 4.2), (8.0, 3.0), (13.1, 4.2), (13.1, 12.9), (8.0, 14.0), (2.9, 12.9)],
            stops=[(0, (255, 250, 230)), (0.5, (226, 214, 184)), (1, (168, 150, 118))], angle=100)
    # cover
    sk.poly([(2.2, 3.3), (7.7, 1.9), (7.7, 12.4), (2.2, 13.8)], pal_, angle=115)
    sk.poly([(8.3, 1.9), (13.8, 3.3), (13.8, 13.8), (8.3, 12.4)], pal_, angle=65)
    sk.stroke([(8.0, 2.1), (8.0, 13.6)], 0.52, stops=[(0, pal_["lo"]), (1, pal_["hi"])], angle=90)
    # spine bands
    for y in (4.3, 10.8):
        sk.stroke([(2.7, y), (7.4, y - 0.6)], 0.34, P["gold"], angle=90)
    # emblem
    if mark == "eye":
        sk.ellipse([9.3, 5.9, 12.7, 9.3], pal_, angle=90)
        sk.ellipse([10.25, 6.85, 11.75, 8.35], flat=(24, 20, 28))
        sk.ellipse([10.7, 7.0, 11.35, 7.65], flat=(255, 244, 190))
    else:
        sk.rrect([9.6, 5.2, 12.4, 10.4], 0.25, P["paper"] if "paper" in P else P["white"], angle=90)
        for y in (6.3, 7.6, 8.9):
            sk.stroke([(10.0, y), (12.0, y)], 0.18, flat=(96, 80, 62, 220))
    def det(d):
        A.dline(d, [(2.6, 3.8), (7.4, 2.6)], A.C(pal_["hi"], 225), 0.24)
        A.dline(d, [(2.6, 13.2), (7.4, 12.0)], A.C(pal_["lo"], 195), 0.22)
        A.dline(d, [(8.6, 2.5), (13.4, 3.7)], A.C(pal_["hi"], 185), 0.22)
        A.dglint(d, 13.0, 3.7, 0.0)
    # clip detail to book silhouette
    sk.paint(ImageChops.multiply(sk.im.getchannel("A").point(lambda a: 255 if a else 0), sk.sil), det)
    return A.finish(sk)


def draw_fishing_rod(kind):
    sk = A.Sketch()
    # rod
    sk.stroke([(3.0, 13.6), (11.8, 2.5)], 0.56, P["wood"], angle=40)
    sk.stroke([(11.8, 2.5), (12.1, 8.8)], 0.14, flat=(238, 242, 246, 220))  # line
    # reel
    sk.ellipse([9.3, 7.4, 11.2, 9.3], P["iron"], angle=45)
    sk.ellipse([9.9, 8.0, 10.6, 8.7], flat=(44, 40, 42))
    # bobber
    bp = P["ruby"] if kind == "advanced" else P["orange"]
    sk.ellipse([10.6, 11.3, 13.0, 13.7], bp, angle=90)
    sk.ellipse([11.1, 11.5, 12.5, 12.3], flat=(250, 248, 240))
    if kind == "tony":
        # little straw hat on the rod tip
        sk.poly([(9.4, 4.6), (12.5, 4.2), (11.2, 6.0), (10.3, 6.0)], P["gold"], angle=90)
        sk.stroke([(9.2, 4.7), (12.8, 4.2)], 0.36, P["gold"], angle=90)
        sk.ellipse([9.0, 9.0, 9.8, 9.9], flat=(32, 26, 24))  # eye
    return A.finish(sk)


def draw_hook_gun():
    sk = A.Sketch()
    # barrel
    sk.rrect([3.3, 5.3, 13.6, 8.0], 0.42, P["steel"], angle=90)
    sk.rrect([12.6, 5.9, 14.4, 7.4], 0.22, P["iron"], angle=90)
    # body
    sk.poly([(4.2, 7.2), (9.2, 7.2), (8.5, 10.6), (4.6, 10.6)], P["dark"], angle=100)
    # grip
    sk.poly([(4.3, 9.8), (6.9, 9.8), (5.7, 14.1), (3.4, 13.8)], P["wood"], angle=70)
    # trigger guard
    sk.stroke([(6.9, 9.2), (8.9, 9.2), (8.8, 10.9), (7.2, 10.7)], 0.30, P["steel"], angle=90)
    # hook muzzle detail
    sk.ellipse([3.0, 4.7, 5.3, 8.5], P["iron"], angle=45)
    sk.ellipse([3.65, 5.3, 4.65, 7.9], flat=(32, 28, 28))
    def det(d):
        A.dline(d, [(5.4, 5.8), (12.4, 5.8)], A.C(P["steel"]["hi"], 220), 0.22)
        A.dline(d, [(5.4, 7.65), (12.2, 7.65)], A.C(P["steel"]["lo"], 180), 0.20)
        A.dline(d, [(4.8, 8.2), (4.8, 10.0)], A.C(P["dark"]["hi"], 170), 0.20)
        A.dglint(d, 10.5, 6.8, 0.34)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 80 else 0), det)
    return A.finish(sk)


def draw_villager_head(glasses=False):
    sk = A.Sketch()
    # head
    sk.rrect([2.7, 2.6, 13.3, 13.0], 1.1, stops=[(0, (196, 156, 120)), (0.45, (158, 116, 84)),
                                                (1, (92, 62, 42))], angle=110)
    # bald forehead highlight
    sk.ellipse([4.4, 2.8, 11.6, 6.2], flat=(214, 178, 140, 185))
    # brow
    sk.rrect([3.2, 4.5, 12.8, 5.55], 0.25, flat=(74, 44, 26, 240))
    # eyes (green)
    for x in (4.9, 9.4):
        ey = 6.0 if not glasses else 5.9
        sk.rrect([x, ey, x + 2.5, ey + 1.8], 0.30, flat=(255, 248, 225))
        sk.ellipse([x + 0.65, ey + 0.12, x + 1.9, ey + 1.7], flat=(70, 166, 68))
        sk.ellipse([x + 1.1, ey + 0.45, x + 1.7, ey + 1.1], flat=(18, 50, 18))
        if glasses:
            sk.rrect([x - 0.35, ey - 0.25, x + 2.85, ey + 2.05], 0.42,
                     stops=[(0, A.C((188, 240, 255), 240)), (1, A.C((58, 140, 190), 240))], angle=95)
            sk.rrect([x - 0.05, ey + 0.05, x + 0.55, ey + 0.65], 0.20, flat=(245, 255, 255, 230))
    if glasses:
        sk.stroke([(7.4, 6.9), (9.4, 6.9)], 0.36, P["iron"], angle=90)
        sk.stroke([(2.4, 6.8), (4.6, 6.8)], 0.30, P["iron"], angle=90)
        sk.stroke([(12.8, 6.8), (15.0, 6.8)], 0.30, P["iron"], angle=90)
    # nose
    sk.rrect([6.6, 7.7, 9.4, 11.2], 0.70, stops=[(0, (188, 140, 104)), (1, (112, 76, 52))], angle=100)
    # mouth
    sk.stroke([(5.6, 11.8), (8.0, 11.4), (10.4, 11.8)], 0.30, flat=(72, 40, 28, 230))
    # cheek shading
    def det(d):
        A.dline(d, [(3.4, 3.8), (6.0, 3.0), (9.8, 3.0)], (246, 220, 188, 155), 0.26)
        A.dline(d, [(3.4, 12.3), (8.0, 13.1), (12.6, 12.3)], (54, 34, 24, 190), 0.24)
        A.dglint(d, 4.9, 3.7, 0.45)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 150 else 0), det)
    return A.finish(sk)


def draw_pencil():
    sk = A.Sketch()
    sk.poly([(3.2, 13.2), (4.0, 10.4), (11.0, 3.4), (12.9, 5.3), (5.9, 12.3)], P["gold"], angle=55)
    sk.poly([(11.0, 3.4), (12.9, 5.3), (14.0, 3.5), (12.7, 2.2)], P["crimson"], angle=55)
    sk.poly([(3.2, 13.2), (4.0, 10.4), (5.9, 12.3)], P["wood"], angle=55)
    sk.poly([(2.5, 13.9), (3.3, 12.5), (3.9, 13.1)], flat=(36, 30, 30))
    def det(d):
        A.dline(d, [(5.0, 11.3), (11.7, 4.6)], A.C(P["gold"]["hi"], 220), 0.20)
        A.dline(d, [(11.8, 4.3), (12.9, 3.2)], A.C(P["crimson"]["lo"], 175), 0.18)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 120 else 0), det)
    return A.finish(sk)


def draw_destruction_eye():
    sk = A.Sketch()
    # outer dark socket
    sk.ellipse([2.0, 3.4, 14.0, 14.0], P["dark"], angle=110)
    # flaming ring
    sk.ellipse([3.1, 4.4, 12.9, 12.9],
               stops=[(0, (255, 214, 92)), (0.35, (224, 66, 38)), (0.75, (104, 18, 42)), (1, (42, 12, 38))],
               angle=55)
    # sclera/iris
    sk.ellipse([4.9, 5.8, 11.1, 11.9], stops=[(0, (255, 252, 224)), (0.6, (255, 214, 130)), (1, (188, 84, 42))], angle=90)
    sk.ellipse([6.3, 7.0, 9.8, 11.0], P["ruby"], angle=90)
    sk.ellipse([7.15, 7.8, 8.95, 10.0], flat=(28, 8, 16))
    sk.ellipse([7.3, 7.9, 8.0, 8.75], flat=(255, 246, 224))
    # eyelids
    sk.poly([(2.5, 5.0), (8.0, 3.2), (13.5, 5.0), (12.4, 6.4), (8.0, 5.0), (3.6, 6.4)],
            stops=[(0, (92, 48, 32)), (1, (38, 18, 20))], angle=90)
    sk.poly([(2.6, 12.4), (8.0, 14.0), (13.4, 12.4), (12.2, 11.2), (8.0, 12.6), (3.8, 11.2)],
            stops=[(0, (60, 28, 24)), (1, (28, 14, 18))], angle=90)
    def det(d):
        for i, ang in enumerate((-115, -75, -35, 25, 65, 105, 145)):
            r0, r1 = 5.7, 7.0
            x0 = 8.0 + math.cos(math.radians(ang)) * r0
            y0 = 8.6 + math.sin(math.radians(ang)) * r0
            x1 = 8.0 + math.cos(math.radians(ang)) * r1
            y1 = 8.6 + math.sin(math.radians(ang)) * r1
            A.dline(d, [(x0, y0), (x1, y1)], (255, 236, 154, 210), 0.20)
        A.dglint(d, 5.9, 5.6, 0.65)
        A.dglint(d, 11.3, 10.6, 0.34)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 90 else 0), det)
    return A.finish(sk)


def draw_bed():
    sk = A.Sketch()
    # frame / legs
    sk.rrect([2.4, 7.4, 13.6, 11.2], 0.48, P["wood"], angle=90)
    sk.rrect([2.7, 9.9, 13.3, 12.2], 0.35, stops=[(0, P["wood"]["hi"]), (1, P["wood"]["lo"])], angle=95)
    for x in (3.4, 12.2):
        sk.rrect([x, 11.4, x + 0.9, 14.0], 0.18, P["dark"], angle=90)
    # blanket
    sk.rrect([6.0, 6.7, 13.8, 10.7], 0.55, stops=[(0, (236, 96, 166)), (0.5, (168, 48, 126)), (1, (82, 18, 70))], angle=100)
    # sheet + pillow
    sk.rrect([2.2, 6.4, 7.4, 10.7], 0.55, stops=[(0, (255, 250, 240)), (1, (196, 190, 210))], angle=95)
    sk.rrect([2.5, 5.4, 5.8, 8.5], 0.52, stops=[(0, (255, 255, 255)), (1, (204, 206, 224))], angle=95)
    # gold stars
    for x, y, s in ((9.2, 8.0, 0.55), (11.8, 9.1, 0.42), (8.1, 6.9, 0.30)):
        sk.poly([(x, y - s), (x + s * 0.3, y - s * 0.3), (x + s, y), (x + s * 0.3, y + s * 0.3),
                 (x, y + s), (x - s * 0.3, y + s * 0.3), (x - s, y), (x - s * 0.3, y - s * 0.3)],
                P["gold"], angle=90)
    # end post + enchant glint
    sk.rrect([1.4, 4.8, 2.9, 12.0], 0.35, P["wood"], angle=90)
    def det(d):
        A.dline(d, [(3.0, 7.2), (6.8, 6.9)], (255, 255, 255, 180), 0.22)
        A.dline(d, [(6.8, 10.3), (13.1, 10.3)], A.C((88, 22, 70), 190), 0.22)
        A.dline(d, [(6.3, 7.1), (9.0, 7.1)], (255, 180, 222, 160), 0.20)
        A.dglint(d, 7.1, 5.4, 0.52, (232, 208, 255, 230))
        A.dglint(d, 12.4, 6.8, 0.36, (232, 208, 255, 220))
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 80 else 0), det)
    return A.finish(sk)


def draw_egg(poison=False):
    sk = A.Sketch()
    outer = [(8.0, 1.8), (10.8, 3.1), (12.7, 6.5), (13.1, 10.1), (11.5, 13.0),
             (8.0, 14.3), (4.5, 13.0), (2.9, 10.1), (3.3, 6.5), (5.2, 3.1)]
    if poison:
        stops = [(0, (196, 232, 124)), (0.42, (94, 170, 76)), (1, (32, 78, 44))]
    else:
        stops = [(0, (248, 238, 214)), (0.5, (206, 194, 170)), (1, (116, 102, 84))]
    m = sk.poly(outer, stops=stops, angle=105)
    rnd = random.Random(44 if poison else 21)
    if poison:
        for _ in range(9):
            cx, cy = rnd.uniform(4.2, 11.8), rnd.uniform(4.0, 12.2)
            sk.ellipse([cx - 0.65, cy - 0.55, cx + 0.65, cy + 0.55], flat=(76, 34, 118, 220))
            sk.ellipse([cx - 0.34, cy - 0.30, cx + 0.15, cy + 0.12], flat=(188, 126, 236, 200))
    else:
        for _ in range(8):
            cx, cy = rnd.uniform(4.3, 11.8), rnd.uniform(4.4, 12.0)
            sk.ellipse([cx - 0.5, cy - 0.45, cx + 0.5, cy + 0.45], flat=(120, 108, 90, 160))
    # skull mark for poison egg
    if poison:
        sk.ellipse([6.1, 6.2, 9.9, 9.9], flat=(242, 244, 224, 235))
        sk.ellipse([6.7, 7.3, 7.7, 8.5], flat=(38, 26, 46, 245))
        sk.ellipse([8.3, 7.3, 9.3, 8.5], flat=(38, 26, 46, 245))
        sk.rrect([7.3, 8.8, 8.7, 10.1], 0.15, flat=(242, 244, 224, 235))
    def det(d):
        A.dline(d, [(5.2, 4.4), (6.7, 2.8), (8.0, 2.3)], (255, 255, 255, 170), 0.32)
        A.dline(d, [(4.2, 9.6), (4.5, 12.0)], A.C((40, 48, 36) if poison else (94, 82, 66), 165), 0.24)
        A.dglint(d, 5.6, 3.9, 0.58)
    sk.paint(m, det)
    return A.finish(sk)


def draw_crafting_table():
    sk = A.Sketch()
    # top
    sk.poly([(8.0, 2.0), (14.2, 5.1), (8.0, 8.2), (1.8, 5.1)], P["wood"], angle=55)
    # sides
    sk.poly([(1.8, 5.1), (8.0, 8.2), (8.0, 14.0), (1.8, 10.9)], stops=[(0, P["wood"]["hi"]), (1, P["wood"]["lo"])], angle=95)
    sk.poly([(8.0, 8.2), (14.2, 5.1), (14.2, 10.9), (8.0, 14.0)], stops=[(0, P["wood"]["base"]), (1, P["wood"]["lo"])], angle=90)
    # grid on top
    sk.stroke([(4.8, 5.1), (11.1, 5.1)], 0.20, flat=(58, 38, 22, 220))
    sk.stroke([(6.4, 4.2), (6.4, 6.0)], 0.18, flat=(58, 38, 22, 220))
    sk.stroke([(9.6, 4.2), (9.6, 6.0)], 0.18, flat=(58, 38, 22, 220))
    # tools on front
    sk.stroke([(3.5, 8.0), (4.3, 11.5)], 0.36, P["steel"], angle=90)
    sk.stroke([(3.0, 8.0), (4.6, 8.3)], 0.42, P["steel"], angle=90)
    sk.stroke([(11.7, 7.5), (11.7, 10.5)], 0.34, P["steel"], angle=90)
    sk.stroke([(10.8, 7.3), (12.6, 7.7)], 0.40, P["steel"], angle=90)
    def det(d):
        A.dline(d, [(1.9, 5.1), (8.0, 8.0), (14.1, 5.1)], A.C(P["wood"]["hi"], 215), 0.26)
        A.dline(d, [(2.2, 10.7), (7.8, 13.7)], A.C(P["wood"]["lo"], 180), 0.22)
        A.dglint(d, 4.2, 3.7, 0.42)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 100 else 0), det)
    return A.finish(sk)


def draw_door():
    sk = A.Sketch()
    sk.rrect([4.6, 1.6, 11.4, 14.4], 0.38, P["wood"], angle=95)
    # inset panels
    for box in ([5.6, 2.8, 10.4, 6.8], [5.6, 8.2, 10.4, 13.2]):
        sk.rrect(box, 0.25, stops=[(0, P["wood"]["lo"]), (0.5, P["wood"]["base"]), (1, P["wood"]["hi"])], angle=95)
    sk.ellipse([9.3, 7.2, 10.3, 8.2], P["gold"], angle=90)
    def det(d):
        A.dline(d, [(5.0, 2.1), (5.0, 13.9)], A.C(P["wood"]["hi"], 195), 0.22)
        A.dline(d, [(11.0, 2.1), (11.0, 13.9)], A.C(P["wood"]["lo"], 180), 0.22)
        for y in (4.8, 10.7):
            A.dline(d, [(5.8, y), (10.2, y)], A.C(P["wood"]["hi"], 110), 0.18)
        A.dglint(d, 6.0, 2.8, 0.4)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 100 else 0), det)
    return A.finish(sk)


def draw_trapdoor():
    sk = A.Sketch()
    sk.poly([(8.0, 2.4), (14.4, 5.7), (8.0, 9.0), (1.6, 5.7)], P["wood"], angle=55)
    sk.poly([(1.6, 5.7), (8.0, 9.0), (8.0, 11.0), (1.6, 7.7)], stops=[(0, P["wood"]["base"]), (1, P["wood"]["lo"])], angle=90)
    sk.poly([(8.0, 9.0), (14.4, 5.7), (14.4, 7.7), (8.0, 11.0)], P["wood"], angle=90)
    # grid
    for i in range(1, 4):
        t = i / 4
        x0, y0 = 1.6 + (14.4 - 1.6) * t, 5.7
        sk.stroke([(8.0 + (x0 - 8.0) * 0.55, 2.4 + (y0 - 2.4) * 0.55), (8.0 + (x0 - 8.0) * 0.55, 7.6)], 0.16, flat=(58, 38, 22, 190))
    sk.stroke([(3.7, 4.0), (12.3, 4.0)], 0.16, flat=(58, 38, 22, 190))
    def det(d):
        A.dline(d, [(1.8, 5.7), (8.0, 8.9), (14.2, 5.7)], A.C(P["wood"]["hi"], 210), 0.24)
        A.dglint(d, 4.4, 3.9, 0.36)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 100 else 0), det)
    return A.finish(sk)


def draw_ladder():
    sk = A.Sketch()
    for x in (4.1, 10.2):
        sk.rrect([x, 1.8, x + 1.35, 14.3], 0.30, P["wood"], angle=90)
    for y in (3.5, 6.1, 8.7, 11.3):
        sk.rrect([3.0, y, 12.8, y + 1.2], 0.26, P["wood"], angle=95)
    def det(d):
        for x in (4.35, 10.45):
            A.dline(d, [(x, 2.3), (x, 13.8)], A.C(P["wood"]["hi"], 180), 0.18)
        for y in (3.85, 6.45, 9.05, 11.65):
            A.dline(d, [(3.4, y), (12.3, y)], A.C(P["wood"]["hi"], 130), 0.16)
    sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 100 else 0), det)
    return A.finish(sk)


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------

SWORD = {
    "legendary_sword": ("longsword", "legendary", 11),
    "darkness_sword": ("broadsword", "dark", 12),
    "black_fire_sword": ("cleaver", "blackfire", 13),
    "blue_flame_sword": ("longsword", "blueflame", 14),
    "centranos_sword": ("cutlass", "steel", 15),
    "clow_sword": ("cutlass", "crimson", 16),
    "hacker_sword": ("rapier", "hacker", 17),
    "netherite_falchion": ("cleaver", "netherite", 18),
    "netherite_sabre": ("cutlass", "netherite", 19),
    "ruby_sword": ("longsword", "ruby", 20),
    "thunder_diamond_blade": ("broadsword", "diamond", 21),
    "ruby_knight_sword": ("broadsword", "ruby", 22),
    "paladin_sword": ("broadsword", "divine", 23),
    "great_sword": ("cleaver", "steel", 24),
    "woopie_the_sword": ("cutlass", "orange", 25),
    "iron_twin_blade_katana": ("cutlass", "iron", 26),
}

AXE = {
    "red_steel_axe": ("battleaxe", "redsteel", 31),
    "earth_axe": ("lumberaxe", "emerald", 32),
    "red_axe": ("battleaxe", "crimson", 33),
    "giant_netherite_axe": ("lumberaxe", "netherite", 34),
    "exterminator_battleaxe": ("battleaxe", "diamond", 35),
    "exterminator_battleaxe_green": ("battleaxe", "emerald", 36),
    "iron_greataxe": ("battleaxe", "iron", 37),
    "netherite_greataxe": ("battleaxe", "netherite", 38),
    "samantha_the_killer_axe": ("lumberaxe", "crimson", 39),
    "spear_axe": ("hatchet", "steel", 40),
}

ARMOR = {
    "blue_demon_chestplate": ("chestplate", "demon", "gold", False, True),
    "compressed_diamond_helmet": ("helmet", "compressed", "gold", True, False),
    "compressed_diamond_chestplate": ("chestplate", "compressed", "gold", False, False),
    "compressed_diamond_leggings": ("leggings", "compressed", "gold", False, False),
    "compressed_diamond_boots": ("boots", "compressed", "gold", False, False),
    "ruby_helmet": ("helmet", "ruby", "gold", True, False),
    "ruby_chestplate": ("chestplate", "ruby", "gold", False, False),
    "ruby_leggings": ("leggings", "ruby", "gold", False, False),
    "ruby_boots": ("boots", "ruby", "gold", False, False),
    "emerald_helmet": ("helmet", "emerald", "gold", True, False),
    "emerald_chestplate": ("chestplate", "emerald", "gold", False, False),
    "emerald_leggings": ("leggings", "emerald", "gold", False, False),
    "emerald_boots": ("boots", "emerald", "gold", False, False),
    "unlight_diamond_helmet": ("helmet", "unlight", "white", True, False),
    "unlight_diamond_chestplate": ("chestplate", "unlight", "white", False, False),
    "unlight_diamond_leggings": ("leggings", "unlight", "white", False, False),
    "unlight_diamond_boots": ("boots", "unlight", "white", False, False),
    "villager_scout_helmet": ("helmet", "scout", "wood", False, False),
    "red_villager_knight_helmet": ("helmet", "redknight", "steel", True, False),
    "red_villager_knight_chestplate": ("chestplate", "redknight", "steel", False, False),
    "blue_villager_knight_helmet": ("helmet", "blueknight", "gold", True, False),
    "blue_villager_knight_chestplate": ("chestplate", "blueknight", "gold", False, False),
    "green_villager_knight_helmet": ("helmet", "greenknight", "gold", True, False),
    "green_villager_knight_chestplate": ("chestplate", "greenknight", "gold", False, False),
    "purple_villager_knight_helmet": ("helmet", "purpleknight", "gold", True, False),
    "purple_villager_knight_chestplate": ("chestplate", "purpleknight", "gold", False, False),
    "villager_knight_leggings": ("leggings", "redknight", "steel", False, False),
    "villager_knight_boots": ("boots", "redknight", "steel", False, False),
}


def render_av(item_id: str) -> Image.Image:
    if item_id in SWORD:
        kind, pkey, seed = SWORD[item_id]
        return A.render_tool(kind, P[pkey], seed=seed)
    if item_id in AXE:
        kind, pkey, seed = AXE[item_id]
        return A.render_tool(kind, P[pkey], seed=seed)
    if item_id in ARMOR:
        kind, pkey, tkey, crest, horns = ARMOR[item_id]
        return draw_armor(kind, P[pkey], P[tkey], crest=crest, horns=horns)

    if item_id == "flanker_hooked_sword":
        return draw_hooked_sword(P["steel"], glow=(255, 92, 74))
    if item_id == "dnax_hooked_sword":
        return draw_hooked_sword(P["dark"], glow=(92, 232, 255))
    if item_id == "blackscratcher":
        return A.render_tool("dagger", P["violet"], seed=51)
    if item_id == "blue_demon_trident":
        return draw_spear(P["demon"], trident=True)
    if item_id == "diamond_spear":
        return draw_spear(P["diamond"], wide=0.82)
    if item_id == "netherite_spear":
        return draw_spear(P["netherite"], wide=0.88)
    if item_id == "diamond_bolt":
        sk = A.Sketch()
        A.draw_handle(sk, (3.6, 13.5), (9.9, 4.8), 0.62, P["wood"], wrap=False, pommel=True, seed=9)
        tip = (13.6, 2.0)
        sk.poly([(9.6, 5.3), (10.6, 4.2), (13.6, 2.0), (12.7, 5.7), (11.2, 6.2)], P["diamond"], angle=55)
        sk.stroke([(10.3, 4.6), (12.8, 2.7)], 0.18, flat=(224, 255, 252, 220))
        return A.finish(sk)
    if item_id == "iron_double_bladed_halberd":
        return draw_halberd(P["iron"], double=True)
    if item_id == "iron_halberd":
        return draw_halberd(P["iron"])
    if item_id == "holy_llama_hammer":
        sk = A.Sketch()
        A.draw_handle(sk, (3.1, 13.9), (10.2, 5.8), 1.05, P["gold"], wrap=True, pommel=True, seed=7)
        # large ornate war hammer
        sk.poly([(7.0, 2.8), (10.6, 1.7), (14.2, 3.3), (13.6, 7.0), (10.2, 8.2), (6.6, 6.5)],
                stops=[(0, P["divine"]["hi"]), (0.42, P["gold"]["base"]), (1, P["gold"]["lo"])], angle=75)
        sk.poly([(8.2, 4.2), (12.6, 3.6), (12.1, 6.1), (9.4, 6.8)], P["legendary"], angle=75)
        sk.rrect([6.5, 4.2, 10.4, 5.6], 0.25, P["steel"], angle=90)
        # little llama crest
        sk.ellipse([9.5, 3.2, 11.4, 5.3], flat=(252, 246, 224))
        sk.ellipse([10.05, 4.0, 10.45, 4.4], flat=(52, 40, 34))
        sk.ellipse([10.7, 4.0, 11.1, 4.4], flat=(52, 40, 34))
        sk.rrect([10.3, 4.6, 10.9, 5.5], 0.14, flat=(68, 52, 42))
        def det(d):
            A.dline(d, [(7.3, 3.1), (10.6, 2.1), (13.8, 3.4)], A.C(P["divine"]["hi"], 235), 0.28)
            A.dline(d, [(7.1, 6.2), (10.2, 7.6), (13.3, 6.7)], A.C(P["gold"]["lo"], 190), 0.24)
            A.dglint(d, 8.1, 3.5, 0.65)
            A.dglint(d, 12.8, 5.9, 0.4)
        sk.paint(sk.im.getchannel("A").point(lambda a: 255 if a > 100 else 0), det)
        return A.finish(sk)

    if item_id == "gem_shield":
        return draw_shield(P["demon"], P["gold"], "gem")
    if item_id == "heater_shield":
        return draw_shield(P["steel"], P["gold"], "sun")
    if item_id == "netherite_shield":
        return draw_shield(P["netherite"], P["crimson"], "skull")

    if item_id in ("compressed_diamond", "ruby", "purple_gem"):
        return A.render_gem(P[{"compressed_diamond": "compressed", "ruby": "ruby", "purple_gem": "violet"}[item_id]], seed=61)
    if item_id == "dark_netherite":
        return A.render_ingot(P["netherite"], seed=62)

    if item_id == "enchant_bed_item":
        return draw_bed()
    if item_id == "advanced_fishing_rod":
        return draw_fishing_rod("advanced")
    if item_id == "tony_the_fishing_rod":
        return draw_fishing_rod("tony")
    if item_id == "hook_gun":
        return draw_hook_gun()
    if item_id == "villager_head":
        return draw_villager_head(glasses=False)
    if item_id == "jev_glasses":
        return draw_villager_head(glasses=True)
    if item_id == "jev_book":
        return draw_book(P["violet"], mark="eye")
    if item_id == "jev_pencil":
        return draw_pencil()
    if item_id == "poison_egg":
        return draw_egg(poison=True)
    if item_id == "crafting_table":
        return draw_crafting_table()
    if item_id == "wooden_door":
        return draw_door()
    if item_id == "trapdoor":
        return draw_trapdoor()
    if item_id == "ladder":
        return draw_ladder()
    if item_id == "destruction_eye":
        return draw_destruction_eye()
    return A.render_gem(P["steel"], seed=99)