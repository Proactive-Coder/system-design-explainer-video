"""High-precision 1920x1080 vector graphics & animation primitives using Cairo + PangoCairo."""

import math
import cairo
import gi

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo  # noqa: E402

# Palette (Studio Midnight Blueprint)
BG_DARK = (10 / 255, 14 / 255, 28 / 255, 1.0)
BG_MID = (17 / 255, 24 / 255, 48 / 255, 1.0)
CARD_BG = (20 / 255, 28 / 255, 52 / 255, 0.94)
CARD_BG_ALT = (26 / 255, 36 / 255, 66 / 255, 0.96)
BORDER_SUBTLE = (45 / 255, 62 / 255, 102 / 255, 0.85)
TEXT_PRIMARY = (241 / 255, 245 / 255, 249 / 255, 1.0)
TEXT_SECONDARY = (148 / 255, 163 / 255, 184 / 255, 1.0)
TEXT_MUTED = (100 / 255, 116 / 255, 139 / 255, 1.0)

ACCENTS = {
    "cyan": (56 / 255, 189 / 255, 248 / 255, 1.0),
    "emerald": (52 / 255, 211 / 255, 153 / 255, 1.0),
    "indigo": (129 / 255, 140 / 255, 248 / 255, 1.0),
    "amber": (251 / 255, 191 / 255, 36 / 255, 1.0),
    "red": (248 / 255, 113 / 255, 113 / 255, 1.0),
    "pink": (244 / 255, 114 / 255, 182 / 255, 1.0),
    "slate": (148 / 255, 163 / 255, 184 / 255, 1.0),
}


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t: float) -> float:
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def with_alpha(rgba: tuple, alpha: float) -> tuple:
    return (rgba[0], rgba[1], rgba[2], clamp(rgba[3] * alpha))


def lerp_color(c1: tuple, c2: tuple, t: float) -> tuple:
    t = clamp(t)
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(4))


def rounded_rect_path(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float):
    r = min(r, w / 2.0, h / 2.0)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2.0, 0.0)
    ctx.arc(x + w - r, y + h - r, r, 0.0, math.pi / 2.0)
    ctx.arc(x + r, y + h - r, r, math.pi / 2.0, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3.0 * math.pi / 2.0)
    ctx.close_path()


def draw_card(
    ctx: cairo.Context,
    x: float,
    y: float,
    w: float,
    h: float,
    radius: float = 14.0,
    fill: tuple = CARD_BG,
    stroke: tuple = BORDER_SUBTLE,
    stroke_width: float = 1.5,
    glow: tuple | None = None,
    shadow: bool = True,
):
    if shadow:
        rounded_rect_path(ctx, x + 2, y + 6, w, h, radius)
        ctx.set_source_rgba(0, 0, 0, 0.32)
        ctx.fill()

    if glow is not None:
        for i in (3, 2, 1):
            rounded_rect_path(ctx, x - i * 2, y - i * 2, w + i * 4, h + i * 4, radius + i * 2)
            ctx.set_source_rgba(glow[0], glow[1], glow[2], 0.07 * (4 - i))
            ctx.fill()

    rounded_rect_path(ctx, x, y, w, h, radius)
    ctx.set_source_rgba(*fill)
    ctx.fill_preserve()
    if stroke_width > 0:
        ctx.set_source_rgba(*stroke)
        ctx.set_line_width(stroke_width)
        ctx.stroke()
    else:
        ctx.new_path()


def draw_text(
    ctx: cairo.Context,
    text: str,
    x: float,
    y: float,
    font_desc: str = "Inter 18",
    color: tuple = TEXT_PRIMARY,
    max_width: float | None = None,
    align: str = "left",
    valign: str = "top",
    line_spacing: float = 1.18,
) -> tuple[float, float]:
    layout = PangoCairo.create_layout(ctx)
    desc = Pango.FontDescription(font_desc)
    layout.set_font_description(desc)
    layout.set_text(text, -1)
    layout.set_line_spacing(line_spacing)

    if max_width is not None:
        layout.set_width(int(max_width * Pango.SCALE))
        layout.set_wrap(Pango.WrapMode.WORD_CHAR)

    if align == "center":
        layout.set_alignment(Pango.Alignment.CENTER)
    elif align == "right":
        layout.set_alignment(Pango.Alignment.RIGHT)
    else:
        layout.set_alignment(Pango.Alignment.LEFT)

    w_px, h_px = layout.get_pixel_size()

    draw_x = x
    if max_width is None:
        if align == "center":
            draw_x = x - w_px / 2.0
        elif align == "right":
            draw_x = x - w_px
    else:
        if align == "center":
            draw_x = x - max_width / 2.0
        elif align == "right":
            draw_x = x - max_width

    draw_y = y
    if valign == "center":
        draw_y = y - h_px / 2.0
    elif valign == "bottom":
        draw_y = y - h_px

    ctx.save()
    ctx.move_to(draw_x, draw_y)
    ctx.set_source_rgba(*color)
    PangoCairo.show_layout(ctx, layout)
    ctx.restore()
    return float(w_px), float(h_px)


def measure_text(
    ctx: cairo.Context,
    text: str,
    font_desc: str = "Inter 18",
    max_width: float | None = None,
    line_spacing: float = 1.18,
) -> tuple[float, float]:
    layout = PangoCairo.create_layout(ctx)
    layout.set_font_description(Pango.FontDescription(font_desc))
    layout.set_text(text, -1)
    layout.set_line_spacing(line_spacing)
    if max_width is not None:
        layout.set_width(int(max_width * Pango.SCALE))
        layout.set_wrap(Pango.WrapMode.WORD_CHAR)
    w_px, h_px = layout.get_pixel_size()
    return float(w_px), float(h_px)


def draw_background(ctx: cairo.Context, w: int, h: int, accent: tuple, t: float):
    pat = cairo.RadialGradient(w * 0.42, h * 0.45, 80, w * 0.5, h * 0.5, w * 0.85)
    pat.add_color_stop_rgba(0.0, 20 / 255, 29 / 255, 58 / 255, 1.0)
    pat.add_color_stop_rgba(0.65, 12 / 255, 17 / 255, 34 / 255, 1.0)
    pat.add_color_stop_rgba(1.0, 7 / 255, 10 / 255, 20 / 255, 1.0)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, w, h)
    ctx.fill()

    # Subtle accent ambient corner glow
    glow = cairo.RadialGradient(w * 0.28, h * 0.25, 20, w * 0.28, h * 0.25, 560)
    glow.add_color_stop_rgba(0.0, accent[0], accent[1], accent[2], 0.08)
    glow.add_color_stop_rgba(1.0, accent[0], accent[1], accent[2], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, w, h)
    ctx.fill()

    # Crisp subtle engineering blueprint grid
    step = 48
    ctx.set_source_rgba(148 / 255, 163 / 255, 184 / 255, 0.042)
    ctx.set_line_width(1.0)
    for gx in range(0, w, step):
        ctx.move_to(gx + 0.5, 0)
        ctx.line_to(gx + 0.5, h)
    for gy in range(0, h, step):
        ctx.move_to(0, gy + 0.5)
        ctx.line_to(w, gy + 0.5)
    ctx.stroke()


def bezier_point(p0, p1, p2, t: float):
    u = 1.0 - t
    x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
    dx = 2 * u * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
    dy = 2 * u * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
    return (x, y), math.atan2(dy, dx)


def control_point_for_curve(x1, y1, x2, y2, curve: float):
    mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length, dx / length
    return (mx + nx * curve, my + ny * curve)


def draw_connection(
    ctx: cairo.Context,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: tuple = ACCENTS["cyan"],
    width: float = 2.6,
    dashed: bool = False,
    dash_offset: float = 0.0,
    curve: float = 0.0,
    arrow_end: bool = True,
    arrow_start: bool = False,
    label: str | None = None,
    label_t: float = 0.5,
    alpha: float = 1.0,
):
    if alpha <= 0.01:
        return
    c = with_alpha(color, alpha)
    cp = control_point_for_curve(x1, y1, x2, y2, curve)

    ctx.save()
    ctx.set_source_rgba(*c)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if dashed:
        ctx.set_dash([9.0, 7.0], dash_offset)

    ctx.move_to(x1, y1)
    if abs(curve) > 0.5:
        ctx.curve_to(
            (x1 + 2 * cp[0]) / 3.0,
            (y1 + 2 * cp[1]) / 3.0,
            (x2 + 2 * cp[0]) / 3.0,
            (y2 + 2 * cp[1]) / 3.0,
            x2,
            y2,
        )
    else:
        ctx.line_to(x2, y2)
    ctx.stroke()
    ctx.set_dash([])

    def _arrowhead(tip_x, tip_y, angle):
        size = 10.5 + width * 0.6
        a1 = angle + math.pi * 0.82
        a2 = angle - math.pi * 0.82
        ctx.move_to(tip_x, tip_y)
        ctx.line_to(tip_x + size * math.cos(a1), tip_y + size * math.sin(a1))
        ctx.line_to(tip_x + size * math.cos(a2), tip_y + size * math.sin(a2))
        ctx.close_path()
        ctx.fill()

    if arrow_end:
        _, ang = bezier_point((x1, y1), cp, (x2, y2), 0.99)
        _arrowhead(x2, y2, ang)
    if arrow_start:
        _, ang = bezier_point((x1, y1), cp, (x2, y2), 0.01)
        _arrowhead(x1, y1, ang + math.pi)

    if label:
        pos, _ = bezier_point((x1, y1), cp, (x2, y2), label_t)
        layout = PangoCairo.create_layout(ctx)
        layout.set_font_description(Pango.FontDescription("JetBrains Mono Medium 13"))
        layout.set_text(label, -1)
        tw, th = layout.get_pixel_size()
        pw, ph = tw + 16, th + 8
        bx, by = pos[0] - pw / 2.0, pos[1] - ph / 2.0
        draw_card(
            ctx,
            bx,
            by,
            pw,
            ph,
            radius=7,
            fill=(13 / 255, 19 / 255, 38 / 255, 0.95 * alpha),
            stroke=with_alpha(color, 0.55 * alpha),
            stroke_width=1.2,
            shadow=False,
        )
        draw_text(
            ctx,
            label,
            pos[0],
            pos[1],
            font_desc="JetBrains Mono Medium 13",
            color=with_alpha(TEXT_PRIMARY, alpha),
            align="center",
            valign="center",
        )
    ctx.restore()


def draw_packet(
    ctx: cairo.Context,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    progress: float,
    color: tuple = ACCENTS["cyan"],
    curve: float = 0.0,
    radius: float = 6.5,
    label: str | None = None,
    alpha: float = 1.0,
):
    if alpha <= 0.01:
        return
    p = clamp(progress)
    cp = control_point_for_curve(x1, y1, x2, y2, curve)

    # Comet trail
    for i in range(5, 0, -1):
        tp = clamp(p - i * 0.025)
        pos, _ = bezier_point((x1, y1), cp, (x2, y2), tp)
        tr = radius * (1.0 - i * 0.14)
        ctx.new_sub_path()
        ctx.arc(pos[0], pos[1], tr, 0, 2 * math.pi)
        ctx.set_source_rgba(color[0], color[1], color[2], 0.14 * (6 - i) * alpha)
        ctx.fill()

    pos, _ = bezier_point((x1, y1), cp, (x2, y2), p)
    # Outer glow
    ctx.new_sub_path()
    ctx.arc(pos[0], pos[1], radius * 2.1, 0, 2 * math.pi)
    ctx.set_source_rgba(color[0], color[1], color[2], 0.22 * alpha)
    ctx.fill()
    # Core dot
    ctx.new_sub_path()
    ctx.arc(pos[0], pos[1], radius, 0, 2 * math.pi)
    ctx.set_source_rgba(color[0], color[1], color[2], alpha)
    ctx.fill()
    ctx.new_sub_path()
    ctx.arc(pos[0], pos[1], radius * 0.45, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 1, 1, 0.9 * alpha)
    ctx.fill()

    if label:
        draw_text(
            ctx,
            label,
            pos[0],
            pos[1] - radius - 14,
            font_desc="JetBrains Mono Bold 12",
            color=with_alpha(color, alpha),
            align="center",
            valign="center",
        )


# ---- Vector Component Icons & Architecture Nodes ----

def _icon_client(ctx: cairo.Context, cx: float, cy: float, color: tuple):
    # Sleek laptop/browser icon
    rounded_rect_path(ctx, cx - 22, cy - 16, 44, 28, 4)
    ctx.set_source_rgba(color[0], color[1], color[2], 0.18)
    ctx.fill_preserve()
    ctx.set_source_rgba(*color)
    ctx.set_line_width(2.2)
    ctx.stroke()
    ctx.move_to(cx - 28, cy + 16)
    ctx.line_to(cx + 28, cy + 16)
    ctx.set_line_width(3.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def _icon_dns(ctx: cairo.Context, cx: float, cy: float, color: tuple):
    ctx.set_source_rgba(*color)
    ctx.set_line_width(2.0)
    ctx.new_sub_path()
    ctx.arc(cx, cy, 19, 0, 2 * math.pi)
    ctx.stroke()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(0.48, 1.0)
    ctx.new_sub_path()
    ctx.arc(0, 0, 19, 0, 2 * math.pi)
    ctx.restore()
    ctx.stroke()
    ctx.move_to(cx - 18, cy)
    ctx.line_to(cx + 18, cy)
    ctx.stroke()


def _icon_server(ctx: cairo.Context, cx: float, cy: float, color: tuple, healthy: bool = True):
    for row in (-12, 2):
        rounded_rect_path(ctx, cx - 22, cy + row, 44, 11, 3)
        ctx.set_source_rgba(color[0], color[1], color[2], 0.18)
        ctx.fill_preserve()
        ctx.set_source_rgba(*color)
        ctx.set_line_width(1.9)
        ctx.stroke()
        led = ACCENTS["emerald"] if healthy else ACCENTS["red"]
        ctx.new_sub_path()
        ctx.arc(cx + 14, cy + row + 5.5, 2.3, 0, 2 * math.pi)
        ctx.set_source_rgba(*led)
        ctx.fill()


def _icon_database(ctx: cairo.Context, cx: float, cy: float, color: tuple):
    rx, ry = 20.0, 6.5
    top_y, bot_y = cy - 13, cy + 13
    # Cylinder body
    ctx.move_to(cx - rx, top_y)
    ctx.line_to(cx - rx, bot_y)
    ctx.save()
    ctx.translate(cx, bot_y)
    ctx.scale(1.0, ry / rx)
    ctx.arc_negative(0, 0, rx, math.pi, 0.0)
    ctx.restore()
    ctx.line_to(cx + rx, top_y)
    ctx.close_path()
    ctx.set_source_rgba(color[0], color[1], color[2], 0.22)
    ctx.fill_preserve()
    ctx.set_source_rgba(*color)
    ctx.set_line_width(2.0)
    ctx.stroke()

    # Middle ring
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.0, ry / rx)
    ctx.new_sub_path()
    ctx.arc(0, 0, rx, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgba(*color)
    ctx.stroke()

    # Top ellipse
    ctx.save()
    ctx.translate(cx, top_y)
    ctx.scale(1.0, ry / rx)
    ctx.new_sub_path()
    ctx.arc(0, 0, rx, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(color[0], color[1], color[2], 0.35)
    ctx.fill_preserve()
    ctx.set_source_rgba(*color)
    ctx.stroke()


def _icon_lb(ctx: cairo.Context, cx: float, cy: float, color: tuple):
    ctx.set_source_rgba(*color)
    ctx.set_line_width(2.2)
    # Diamond / router prism
    ctx.move_to(cx, cy - 19)
    ctx.line_to(cx + 21, cy)
    ctx.line_to(cx, cy + 19)
    ctx.line_to(cx - 21, cy)
    ctx.close_path()
    ctx.set_source_rgba(color[0], color[1], color[2], 0.2)
    ctx.fill_preserve()
    ctx.set_source_rgba(*color)
    ctx.stroke()
    # Fan arrows inside
    ctx.move_to(cx - 10, cy)
    ctx.line_to(cx + 10, cy)
    ctx.move_to(cx + 4, cy - 6)
    ctx.line_to(cx + 10, cy)
    ctx.line_to(cx + 4, cy + 6)
    ctx.stroke()


def _icon_cache(ctx: cairo.Context, cx: float, cy: float, color: tuple):
    # Lightning bolt inside circle
    ctx.new_sub_path()
    ctx.arc(cx, cy, 19, 0, 2 * math.pi)
    ctx.set_source_rgba(color[0], color[1], color[2], 0.16)
    ctx.fill_preserve()
    ctx.set_source_rgba(*color)
    ctx.set_line_width(2.0)
    ctx.stroke()
    ctx.move_to(cx + 3, cy - 12)
    ctx.line_to(cx - 7, cy + 1)
    ctx.line_to(cx + 1, cy + 1)
    ctx.line_to(cx - 3, cy + 12)
    ctx.line_to(cx + 8, cy - 1)
    ctx.line_to(cx, cy - 1)
    ctx.close_path()
    ctx.fill()


def _icon_cdn(ctx: cairo.Context, cx: float, cy: float, color: tuple):
    # Stylized edge shield / cloud burst
    ctx.set_source_rgba(color[0], color[1], color[2], 0.22)
    for dx, dy, r in ((-8, 3, 10), (9, 3, 9), (0, -5, 11)):
        ctx.new_sub_path()
        ctx.arc(cx + dx, cy + dy, r, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(*color)
    ctx.set_line_width(2.1)
    ctx.new_sub_path()
    ctx.arc(cx, cy, 20, 0, 2 * math.pi)
    ctx.stroke()


def _icon_queue(ctx: cairo.Context, cx: float, cy: float, color: tuple):
    for i, dx in enumerate((-16, -4, 8)):
        rounded_rect_path(ctx, cx + dx, cy - 12, 9, 24, 2.5)
        ctx.set_source_rgba(color[0], color[1], color[2], 0.25 + i * 0.2)
        ctx.fill_preserve()
        ctx.set_source_rgba(*color)
        ctx.set_line_width(1.7)
        ctx.stroke()


def draw_arch_node(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    w: float,
    h: float,
    kind: str,
    title: str,
    subtitle: str = "",
    color: tuple = ACCENTS["cyan"],
    badge: str | None = None,
    badge_color: tuple | None = None,
    healthy: bool = True,
    highlight: bool = False,
    alpha: float = 1.0,
    load_pct: float | None = None,
):
    """Draw a rich architecture component card centered at (cx, cy)."""
    if alpha <= 0.01:
        return
    x = cx - w / 2.0
    y = cy - h / 2.0
    c = with_alpha(color, alpha)
    stroke_c = with_alpha(color if highlight else BORDER_SUBTLE, alpha)
    glow_c = color if highlight else None

    draw_card(
        ctx,
        x,
        y,
        w,
        h,
        radius=14,
        fill=with_alpha(CARD_BG_ALT if highlight else CARD_BG, alpha),
        stroke=stroke_c,
        stroke_width=2.4 if highlight else 1.5,
        glow=with_alpha(glow_c, alpha) if glow_c else None,
    )

    # Top accent bar
    ctx.save()
    rounded_rect_path(ctx, x, y, w, h, 14)
    ctx.clip()
    ctx.rectangle(x, y, w, 4.5)
    ctx.set_source_rgba(*c)
    ctx.fill()
    ctx.restore()

    icon_y = y + 34
    if kind == "client":
        _icon_client(ctx, cx, icon_y, c)
    elif kind == "dns":
        _icon_dns(ctx, cx, icon_y, c)
    elif kind == "server":
        _icon_server(ctx, cx, icon_y, c, healthy=healthy)
    elif kind == "db":
        _icon_database(ctx, cx, icon_y, c)
    elif kind == "lb":
        _icon_lb(ctx, cx, icon_y, c)
    elif kind == "cache":
        _icon_cache(ctx, cx, icon_y, c)
    elif kind == "cdn":
        _icon_cdn(ctx, cx, icon_y, c)
    elif kind == "queue":
        _icon_queue(ctx, cx, icon_y, c)

    draw_text(
        ctx,
        title,
        cx,
        y + 64,
        font_desc="Inter Bold 17",
        color=with_alpha(TEXT_PRIMARY, alpha),
        max_width=w - 18,
        align="center",
        valign="top",
    )

    if subtitle:
        draw_text(
            ctx,
            subtitle,
            cx,
            y + 87,
            font_desc="JetBrains Mono 12",
            color=with_alpha(TEXT_SECONDARY, alpha),
            max_width=w - 18,
            align="center",
            valign="top",
        )

    if load_pct is not None:
        bar_w = w - 32
        bar_x = cx - bar_w / 2.0
        bar_y = y + h - 14
        rounded_rect_path(ctx, bar_x, bar_y, bar_w, 7, 3.5)
        ctx.set_source_rgba(1, 1, 1, 0.1 * alpha)
        ctx.fill()
        fill_c = ACCENTS["red"] if load_pct > 0.85 else (ACCENTS["amber"] if load_pct > 0.6 else ACCENTS["emerald"])
        rounded_rect_path(ctx, bar_x, bar_y, max(6.0, bar_w * clamp(load_pct)), 7, 3.5)
        ctx.set_source_rgba(*with_alpha(fill_c, alpha))
        ctx.fill()

    if badge:
        bc = with_alpha(badge_color or color, alpha)
        layout = PangoCairo.create_layout(ctx)
        layout.set_font_description(Pango.FontDescription("JetBrains Mono Bold 11"))
        layout.set_text(badge, -1)
        bw, bh = layout.get_pixel_size()
        pw, ph = bw + 14, bh + 6
        bx, by = x + w - pw - 8, y - ph / 2.0 + 2
        draw_card(
            ctx,
            bx,
            by,
            pw,
            ph,
            radius=6,
            fill=(15 / 255, 22 / 255, 42 / 255, 0.96 * alpha),
            stroke=bc,
            stroke_width=1.4,
            shadow=False,
        )
        draw_text(
            ctx,
            badge,
            bx + pw / 2.0,
            by + ph / 2.0,
            font_desc="JetBrains Mono Bold 11",
            color=bc,
            align="center",
            valign="center",
        )

    if not healthy:
        # Big crisp red crash X overlay on icon
        ctx.save()
        ctx.set_source_rgba(*with_alpha(ACCENTS["red"], alpha))
        ctx.set_line_width(4.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(cx - 16, icon_y - 14)
        ctx.line_to(cx + 16, icon_y + 14)
        ctx.move_to(cx + 16, icon_y - 14)
        ctx.line_to(cx - 16, icon_y + 14)
        ctx.stroke()
        ctx.restore()
