"""Per-chapter and per-beat animated architecture scenes for the 10-minute System Design video."""

import math
import cairo
from gfx_lib import (
    ACCENTS,
    BORDER_SUBTLE,
    CARD_BG,
    CARD_BG_ALT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    clamp,
    draw_arch_node,
    draw_background,
    draw_card,
    draw_connection,
    draw_packet,
    draw_text,
    ease_in_out_cubic,
    ease_out_back,
    ease_out_cubic,
    lerp_color,
    measure_text,
    rounded_rect_path,
    with_alpha,
)

# Stage geometry inside 1920x1080
STAGE_X = 48.0
STAGE_Y = 104.0
STAGE_W = 1292.0
STAGE_H = 824.0
STAGE_CX = STAGE_X + STAGE_W / 2.0
STAGE_CY = STAGE_Y + STAGE_H / 2.0

EVOLUTION_LAYERS = [
    (1, "Single Server & DNS"),
    (2, "Tier Split & Scaling"),
    (3, "Load Balancer + Stateless"),
    (4, "Primary-Replica DB"),
    (5, "In-Memory Cache (Redis)"),
    (6, "Global CDN Edge"),
    (7, "Async Queue & Workers"),
    (8, "Database Sharding"),
    (9, "Rate Limit & Observability"),
    (10, "10M Blueprint & Math"),
]


def _loop(t: float, period: float = 2.0, offset: float = 0.0) -> float:
    return ((t + offset) % period) / period


def _draw_zone_box(
    ctx: cairo.Context,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    color: tuple = ACCENTS["slate"],
    alpha: float = 1.0,
):
    if alpha <= 0.01:
        return
    ctx.save()
    rounded_rect_path(ctx, x, y, w, h, 16)
    ctx.set_source_rgba(color[0], color[1], color[2], 0.045 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(color[0], color[1], color[2], 0.35 * alpha)
    ctx.set_line_width(1.6)
    ctx.set_dash([8.0, 6.0])
    ctx.stroke()
    ctx.set_dash([])
    draw_text(
        ctx,
        label,
        x + 16,
        y + 12,
        font_desc="JetBrains Mono Bold 12",
        color=with_alpha(color, 0.9 * alpha),
    )
    ctx.restore()


def _draw_pill_banner(
    ctx: cairo.Context,
    cx: float,
    y: float,
    text: str,
    color: tuple,
    alpha: float = 1.0,
    font_desc: str = "Inter SemiBold 16",
):
    if alpha <= 0.01:
        return
    tw, _ = measure_text(ctx, text, font_desc=font_desc)
    pw = min(STAGE_W - 60.0, max(480.0, tw + 72.0))
    draw_card(
        ctx,
        cx - pw / 2.0,
        y,
        pw,
        42,
        radius=21,
        fill=(14 / 255, 20 / 255, 38 / 255, 0.94 * alpha),
        stroke=with_alpha(color, 0.65 * alpha),
        stroke_width=1.5,
        shadow=False,
    )
    draw_text(
        ctx,
        text,
        cx,
        y + 21,
        font_desc=font_desc,
        color=with_alpha(color, alpha),
        align="center",
        valign="center",
    )


# =====================================================================
# CHAPTER 1: Single-Server Starting Point
# =====================================================================
def draw_ch01(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    enter = ease_out_cubic(min(1.0, bt / 0.65))
    if cue == "intro_hero":
        draw_text(
            ctx,
            "SYSTEM DESIGN ARCHITECTURE",
            STAGE_CX,
            STAGE_Y + 95,
            font_desc="JetBrains Mono Bold 16",
            color=with_alpha(ACCENTS["cyan"], enter),
            align="center",
        )
        _, title_h = draw_text(
            ctx,
            "Scaling a Web App from 1 to 10 Million Users",
            STAGE_CX,
            STAGE_Y + 135,
            font_desc="Inter Bold 36",
            color=with_alpha(TEXT_PRIMARY, enter),
            max_width=1140,
            align="center",
        )
        draw_text(
            ctx,
            "Solve each bottleneck only when traffic demands it.",
            STAGE_CX,
            STAGE_Y + 135 + title_h + 22,
            font_desc="Inter Regular 22",
            color=with_alpha(TEXT_SECONDARY, enter),
            align="center",
        )

        milestones = [
            ("100 Users", "Single Server", "server", ACCENTS["cyan"]),
            ("10K Users", "Load Balancer", "lb", ACCENTS["indigo"]),
            ("250K Users", "Cache & Replicas", "cache", ACCENTS["emerald"]),
            ("1M Users", "CDN & Queues", "cdn", ACCENTS["amber"]),
            ("10M+ Users", "Shards & Gateway", "db", ACCENTS["pink"]),
        ]
        y_line = STAGE_Y + 460
        draw_connection(
            ctx,
            STAGE_X + 120,
            y_line,
            STAGE_X + STAGE_W - 120,
            y_line,
            color=ACCENTS["cyan"],
            width=3.5,
            alpha=0.5 * enter,
        )
        p_wave = _loop(t, 4.0)
        draw_packet(
            ctx,
            STAGE_X + 120,
            y_line,
            STAGE_X + STAGE_W - 120,
            y_line,
            p_wave,
            color=ACCENTS["cyan"],
            radius=8,
            alpha=enter,
        )
        for i, (scale_t, name_t, kind, col) in enumerate(milestones):
            delay = i * 0.16
            a = ease_out_cubic(clamp((bt - delay) / 0.5))
            nx = STAGE_X + 165 + i * 240
            draw_arch_node(
                ctx,
                nx,
                y_line,
                195,
                148,
                kind=kind,
                title=scale_t,
                subtitle=name_t,
                color=col,
                highlight=(int(p_wave * 5) == i),
                alpha=a,
            )

        _draw_pill_banner(
            ctx,
            STAGE_CX,
            STAGE_Y + 670,
            "10 Chapters  •  Live Bottleneck Simulations  •  Capacity Math",
            ACCENTS["cyan"],
            alpha=ease_out_cubic(clamp((bt - 0.5) / 0.6)),
        )
        return

    if cue == "dns_lookup":
        _draw_pill_banner(
            ctx, STAGE_CX, STAGE_Y + 34, "Step 1: Domain Name System (DNS) Resolution", ACCENTS["cyan"], enter
        )
        client_x, client_y = STAGE_X + 240, STAGE_Y + 450
        dns_x, dns_y = STAGE_CX, STAGE_Y + 225
        srv_x, srv_y = STAGE_X + STAGE_W - 240, STAGE_Y + 450

        draw_arch_node(ctx, client_x, client_y, 210, 145, "client", "User Browser", "example.com", ACCENTS["cyan"], alpha=enter)
        draw_arch_node(ctx, dns_x, dns_y, 230, 145, "dns", "DNS Resolver", "Phonebook Lookup", ACCENTS["amber"], highlight=True, alpha=enter)
        draw_arch_node(ctx, srv_x, srv_y, 220, 145, "server", "Origin Server", "203.0.113.42", ACCENTS["emerald"], alpha=enter)

        # Query & response arrows
        draw_connection(
            ctx, client_x + 70, client_y - 78, dns_x - 115, dns_y + 20,
            color=ACCENTS["amber"], curve=-35, label="1. Query: example.com?", alpha=enter
        )
        draw_connection(
            ctx, dns_x - 70, dns_y + 76, client_x + 115, client_y - 20,
            color=ACCENTS["emerald"], curve=-35, label="2. IP: 203.0.113.42", alpha=enter
        )
        draw_connection(
            ctx, client_x + 115, client_y, srv_x - 118, srv_y,
            color=ACCENTS["cyan"], label="3. HTTP GET / -> 203.0.113.42", alpha=ease_out_cubic(clamp((bt - 0.8) / 0.6))
        )

        # Animated packet cycle
        phase = _loop(t, 4.5)
        if phase < 0.33:
            draw_packet(ctx, client_x + 70, client_y - 78, dns_x - 115, dns_y + 20, phase / 0.33, ACCENTS["amber"], curve=-35)
        elif phase < 0.66:
            draw_packet(ctx, dns_x - 70, dns_y + 76, client_x + 115, client_y - 20, (phase - 0.33) / 0.33, ACCENTS["emerald"], curve=-35)
        else:
            draw_packet(ctx, client_x + 115, client_y, srv_x - 118, srv_y, (phase - 0.66) / 0.34, ACCENTS["cyan"])

        # DNS Record table at bottom
        draw_card(ctx, STAGE_CX - 340, STAGE_Y + 610, 680, 145, radius=12, fill=CARD_BG, stroke=BORDER_SUBTLE)
        draw_text(ctx, "DNS ZONE RECORD", STAGE_CX - 315, STAGE_Y + 628, "JetBrains Mono Bold 13", ACCENTS["amber"])
        draw_text(ctx, "TYPE       NAME                  VALUE               TTL", STAGE_CX - 315, STAGE_Y + 658, "JetBrains Mono Bold 14", TEXT_MUTED)
        draw_text(ctx, "A          api.example.com       203.0.113.42        300s", STAGE_CX - 315, STAGE_Y + 690, "JetBrains Mono Regular 15", ACCENTS["emerald"])
        draw_text(ctx, "AAAA       api.example.com       2001:db8::42        300s", STAGE_CX - 315, STAGE_Y + 718, "JetBrains Mono Regular 15", TEXT_SECONDARY)
        return

    # single_box or single_box_limits
    is_limit = cue == "single_box_limits"
    banner_txt = (
        "Warning: Single Server = Single Point of Failure"
        if is_limit
        else "Day 1 Stack: Web + App + Database on One Machine"
    )
    _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, banner_txt, ACCENTS["red"] if is_limit else ACCENTS["cyan"], 1.0)

    client_x, client_y = STAGE_X + 210, STAGE_Y + 440
    draw_arch_node(ctx, client_x, client_y, 210, 145, "client", "Clients (1 - 100)", "~2 req / sec", ACCENTS["cyan"])

    box_x, box_y, box_w, box_h = STAGE_X + 540, STAGE_Y + 150, 600, 580
    box_col = ACCENTS["red"] if (is_limit and int(t * 2.5) % 2 == 0) else (ACCENTS["red"] if is_limit else ACCENTS["cyan"])
    _draw_zone_box(ctx, box_x, box_y, box_w, box_h, "SINGLE VIRTUAL MACHINE  (203.0.113.42)", box_col)

    draw_connection(
        ctx, client_x + 112, client_y - 16, box_x + 55, STAGE_Y + 255,
        color=ACCENTS["red"] if is_limit else ACCENTS["cyan"],
        label="HTTP Request",
    )
    draw_connection(
        ctx, box_x + 55, STAGE_Y + 295, client_x + 112, client_y + 18,
        color=ACCENTS["emerald"] if not is_limit else ACCENTS["amber"],
        label="HTML / JSON",
    )

    p = _loop(t, 2.2)
    draw_packet(ctx, client_x + 112, client_y - 16, box_x + 55, STAGE_Y + 255, p, ACCENTS["red"] if is_limit else ACCENTS["cyan"])
    draw_packet(ctx, box_x + 55, STAGE_Y + 295, client_x + 112, client_y + 18, p, ACCENTS["emerald"] if not is_limit else ACCENTS["amber"])

    load_val = 0.94 if is_limit else 0.22
    draw_arch_node(
        ctx, box_x + box_w / 2.0, STAGE_Y + 260, 440, 125, "server",
        "Web Server (Nginx / TLS)", "Port 443 -> Reverse Proxy",
        ACCENTS["cyan"], healthy=True, load_pct=load_val
    )
    draw_arch_node(
        ctx, box_x + box_w / 2.0, STAGE_Y + 435, 440, 125, "server",
        "Application Runtime", "Business Logic & Sessions",
        ACCENTS["amber"] if is_limit else ACCENTS["indigo"],
        badge="CPU CONTENTION" if is_limit else None,
        badge_color=ACCENTS["red"],
        healthy=not (is_limit and (t % 3.0) > 2.2),
        load_pct=load_val,
    )
    draw_arch_node(
        ctx, box_x + box_w / 2.0, STAGE_Y + 610, 440, 125, "db",
        "Local Database (PostgreSQL)", "Shared Disk & RAM Pool",
        ACCENTS["red"] if is_limit else ACCENTS["emerald"],
        badge="SPOF!" if is_limit else "SHARED RAM",
        badge_color=ACCENTS["red"] if is_limit else ACCENTS["slate"],
        load_pct=0.96 if is_limit else 0.18,
    )

    draw_connection(ctx, box_x + box_w / 2.0, STAGE_Y + 324, box_x + box_w / 2.0, STAGE_Y + 370, ACCENTS["cyan"], width=2.2)
    draw_connection(ctx, box_x + box_w / 2.0, STAGE_Y + 498, box_x + box_w / 2.0, STAGE_Y + 545, ACCENTS["indigo"], width=2.2)


# =====================================================================
# CHAPTER 2: Tier Separation & Scaling Basics
# =====================================================================
def draw_ch02(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    enter = ease_out_cubic(min(1.0, bt / 0.6))
    if cue == "split_tiers":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Decoupling Web/App Tier from Data Tier", ACCENTS["indigo"], enter)
        cx1, cy = STAGE_X + 200, STAGE_Y + 430
        ax, ay = STAGE_X + 610, STAGE_Y + 430
        dx, dy = STAGE_X + 1040, STAGE_Y + 430

        _draw_zone_box(ctx, STAGE_X + 430, STAGE_Y + 215, 790, 430, "PRIVATE VPC NETWORK", ACCENTS["indigo"], enter)
        draw_arch_node(ctx, cx1, cy, 200, 145, "client", "Clients (1K)", "~25 QPS", ACCENTS["cyan"], alpha=enter)
        draw_arch_node(ctx, ax, ay, 240, 155, "server", "App Server", "CPU & Network Tuned", ACCENTS["cyan"], highlight=True, load_pct=0.38, alpha=enter)
        draw_arch_node(ctx, dx, dy, 240, 155, "db", "Database Server", "NVMe + Large RAM", ACCENTS["indigo"], highlight=True, load_pct=0.42, alpha=enter)

        draw_connection(ctx, cx1 + 108, cy, ax - 128, ay, ACCENTS["cyan"], label="HTTPS", alpha=enter)
        draw_connection(ctx, ax + 128, ay, dx - 128, dy, ACCENTS["indigo"], label="TCP 5432 (SQL)", alpha=enter)

        p = _loop(t, 2.0)
        draw_packet(ctx, cx1 + 108, cy, ax - 128, ay, p, ACCENTS["cyan"])
        draw_packet(ctx, ax + 128, ay, dx - 128, dy, (p + 0.4) % 1.0, ACCENTS["indigo"])

        draw_card(ctx, STAGE_CX - 380, STAGE_Y + 685, 760, 82, radius=12, fill=CARD_BG, stroke=BORDER_SUBTLE)
        draw_text(ctx, "Independent Scaling  •  Isolated Security Boundaries  •  Dedicated Hardware Profiles", STAGE_CX, STAGE_Y + 726, "Inter SemiBold 16", ACCENTS["emerald"], align="center", valign="center")
        return

    if cue in ("vertical_scaling", "horizontal_scaling"):
        is_horiz = cue == "horizontal_scaling"
        _draw_pill_banner(
            ctx, STAGE_CX, STAGE_Y + 34,
            "Horizontal Scaling (Scale Out) vs Vertical Scaling (Scale Up)",
            ACCENTS["emerald"] if is_horiz else ACCENTS["amber"],
        )

        # Left card: Vertical Scaling
        _draw_zone_box(ctx, STAGE_X + 40, STAGE_Y + 120, 575, 640, "VERTICAL SCALING (SCALE UP)", ACCENTS["amber"] if not is_horiz else ACCENTS["slate"])
        # Growing stacked box animation
        growth = 1.0 if is_horiz else ease_out_cubic(clamp(bt / 3.0))
        box_h = 140 + growth * 220
        box_w = 240 + growth * 120
        draw_arch_node(
            ctx, STAGE_X + 327, STAGE_Y + 540 - box_h / 2.0, box_w, box_h,
            "server",
            "Mega Instance",
            f"{int(4 + growth * 124)} vCPU  •  {int(16 + growth * 496)} GB RAM",
            ACCENTS["red"] if growth > 0.85 else ACCENTS["amber"],
            badge="HARDWARE CEILING!" if growth > 0.85 else "NO CODE CHANGE",
            badge_color=ACCENTS["red"] if growth > 0.85 else ACCENTS["amber"],
            load_pct=0.88 if growth > 0.85 else 0.5,
        )
        draw_text(
            ctx,
            "✕ Exponential cost   ✕ Reboot downtime   ✕ Still a SPOF",
            STAGE_X + 327, STAGE_Y + 710,
            "Inter Medium 15", ACCENTS["red"], align="center"
        )

        # Right card: Horizontal Scaling
        _draw_zone_box(ctx, STAGE_X + 665, STAGE_Y + 120, 585, 640, "HORIZONTAL SCALING (SCALE OUT)", ACCENTS["emerald"] if is_horiz else ACCENTS["slate"])
        positions = [
            (STAGE_X + 820, STAGE_Y + 290),
            (STAGE_X + 1095, STAGE_Y + 290),
            (STAGE_X + 820, STAGE_Y + 510),
            (STAGE_X + 1095, STAGE_Y + 510),
        ]
        for idx, (nx, ny) in enumerate(positions):
            a = 0.45 if not is_horiz else ease_out_back(clamp((bt - idx * 0.25) / 0.55))
            failed = is_horiz and idx == 2 and (t % 5.0) > 3.2
            draw_arch_node(
                ctx, nx, ny, 210, 145, "server",
                f"App Node {idx + 1}",
                "8 vCPU • 32 GB",
                ACCENTS["red"] if failed else ACCENTS["emerald"],
                badge="OFFLINE" if failed else "AUTO-SCALE",
                badge_color=ACCENTS["red"] if failed else ACCENTS["emerald"],
                healthy=not failed,
                highlight=is_horiz and not failed,
                alpha=a,
                load_pct=0.0 if failed else 0.36,
            )
        draw_text(
            ctx,
            "✓ Fault tolerant   ✓ Elastic fleet   ✓ Linear commodity pricing",
            STAGE_X + 957, STAGE_Y + 710,
            "Inter Medium 15", ACCENTS["emerald"], align="center",
        )
        return

    # sql_vs_nosql
    _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Choosing the Data Paradigm: SQL vs NoSQL", ACCENTS["indigo"], enter)
    # SQL Card
    draw_card(ctx, STAGE_X + 45, STAGE_Y + 130, 580, 620, radius=16, fill=CARD_BG, stroke=with_alpha(ACCENTS["cyan"], 0.65), glow=ACCENTS["cyan"])
    draw_text(ctx, "RELATIONAL (SQL)", STAGE_X + 335, STAGE_Y + 165, "JetBrains Mono Bold 15", ACCENTS["cyan"], align="center")
    draw_text(ctx, "PostgreSQL / MySQL", STAGE_X + 335, STAGE_Y + 195, "Inter Bold 24", TEXT_PRIMARY, align="center")

    # Mini SQL tables
    draw_card(ctx, STAGE_X + 95, STAGE_Y + 255, 220, 140, radius=10, fill=CARD_BG_ALT, stroke=ACCENTS["cyan"], shadow=False)
    draw_text(ctx, "users", STAGE_X + 112, STAGE_Y + 268, "JetBrains Mono Bold 14", ACCENTS["cyan"])
    draw_text(ctx, "id   PK\nemail TEXT\nplan  ENUM", STAGE_X + 112, STAGE_Y + 298, "JetBrains Mono Regular 13", TEXT_SECONDARY)

    draw_card(ctx, STAGE_X + 370, STAGE_Y + 255, 210, 140, radius=10, fill=CARD_BG_ALT, stroke=ACCENTS["cyan"], shadow=False)
    draw_text(ctx, "orders", STAGE_X + 387, STAGE_Y + 268, "JetBrains Mono Bold 14", ACCENTS["cyan"])
    draw_text(ctx, "id      PK\nuser_id FK\ntotal   DECIMAL", STAGE_X + 387, STAGE_Y + 298, "JetBrains Mono Regular 13", TEXT_SECONDARY)
    draw_connection(ctx, STAGE_X + 318, STAGE_Y + 325, STAGE_X + 368, STAGE_Y + 325, ACCENTS["cyan"], label="JOIN")

    sql_bullets = [
        "✓ Strict schema enforcement",
        "✓ ACID transactions (money/inventory)",
        "✓ Complex relational JOIN queries",
        "• Harder to shard horizontally later",
    ]
    for i, b in enumerate(sql_bullets):
        draw_text(ctx, b, STAGE_X + 95, STAGE_Y + 445 + i * 52, "Inter Medium 17", TEXT_PRIMARY if i < 3 else ACCENTS["amber"])

    # NoSQL Card
    draw_card(ctx, STAGE_X + 665, STAGE_Y + 130, 580, 620, radius=16, fill=CARD_BG, stroke=with_alpha(ACCENTS["indigo"], 0.65), glow=ACCENTS["indigo"])
    draw_text(ctx, "NON-RELATIONAL (NoSQL)", STAGE_X + 955, STAGE_Y + 165, "JetBrains Mono Bold 15", ACCENTS["indigo"], align="center")
    draw_text(ctx, "DynamoDB / Cassandra / MongoDB", STAGE_X + 955, STAGE_Y + 195, "Inter Bold 24", TEXT_PRIMARY, align="center")

    draw_card(ctx, STAGE_X + 715, STAGE_Y + 255, 480, 140, radius=10, fill=CARD_BG_ALT, stroke=ACCENTS["indigo"], shadow=False)
    draw_text(
        ctx,
        '{ "pk": "user#9042", "ts": 173566,\n  "events": ["click", "view"],\n  "meta": { "device": "iOS" } }',
        STAGE_X + 735, STAGE_Y + 278, "JetBrains Mono Regular 14", ACCENTS["emerald"]
    )
    nosql_bullets = [
        "✓ Flexible, schemaless JSON / KV documents",
        "✓ Built-in multi-node horizontal partitioning",
        "✓ Sub-10ms massive write throughput",
        "• Limited joins & eventual consistency defaults",
    ]
    for i, b in enumerate(nosql_bullets):
        draw_text(ctx, b, STAGE_X + 715, STAGE_Y + 445 + i * 52, "Inter Medium 17", TEXT_PRIMARY if i < 3 else ACCENTS["amber"])


# =====================================================================
# CHAPTER 3: Load Balancing & Stateless Tiers
# =====================================================================
def draw_ch03(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    is_failover = cue == "lb_failover"
    is_stateless = cue == "stateless_sessions"
    is_algo = cue == "lb_algorithms"

    title_map = {
        "lb_intro": "Load Balancer: Single Public Entry Point + TLS Termination",
        "lb_algorithms": "Routing Strategies: Round Robin • Least Connections • Weighted",
        "lb_failover": "Live Failover: Health Check Detects Crash -> Zero Downtime",
        "stateless_sessions": "Stateless App Tier: Extract Sessions into Shared Redis Store",
    }
    _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, title_map.get(cue, ""), ACCENTS["red"] if is_failover else ACCENTS["cyan"])

    cli_x, cli_y = STAGE_X + 165, STAGE_Y + 420
    lb_x, lb_y = STAGE_X + 470, STAGE_Y + 420
    app_x = STAGE_X + 835
    app_ys = [STAGE_Y + 220, STAGE_Y + 420, STAGE_Y + 620] if not is_stateless else [STAGE_Y + 195, STAGE_Y + 375, STAGE_Y + 555]
    db_x, db_y = STAGE_X + 1150, STAGE_Y + 360 if is_stateless else STAGE_Y + 420

    draw_arch_node(ctx, cli_x, cli_y, 190, 140, "client", "Users (10K)", "~250 QPS", ACCENTS["cyan"])
    draw_arch_node(ctx, lb_x, lb_y, 210, 155, "lb", "Load Balancer", "L7 Nginx / ALB", ACCENTS["cyan"], badge="TLS OFFLOAD", highlight=True)
    draw_connection(ctx, cli_x + 100, cli_y, lb_x - 112, lb_y, ACCENTS["cyan"], label="HTTPS")
    draw_packet(ctx, cli_x + 100, cli_y, lb_x - 112, lb_y, _loop(t, 0.9), ACCENTS["cyan"])

    # App servers
    active_idx = int(t * 1.8) % 3
    for idx, ay in enumerate(app_ys):
        failed = is_failover and idx == 1
        col = ACCENTS["red"] if failed else (ACCENTS["emerald"] if is_stateless else ACCENTS["cyan"])
        badge = "503 DOWN" if failed else (f"CONN: {[3, 2, 4][idx]}" if is_algo else ("STATELESS" if is_stateless else "200 OK"))
        draw_arch_node(
            ctx, app_x, ay, 215, 138, "server",
            f"App Server {idx + 1}",
            "10.0.1." + str(11 + idx),
            col,
            badge=badge,
            badge_color=ACCENTS["red"] if failed else ACCENTS["emerald"],
            healthy=not failed,
            highlight=(not failed and active_idx == idx),
            load_pct=0.0 if failed else (0.42 if not is_failover else 0.65),
        )

        if not failed:
            draw_connection(ctx, lb_x + 110, lb_y, app_x - 114, ay, col, width=2.4)
            draw_connection(ctx, app_x + 114, ay, db_x - 102, db_y, ACCENTS["indigo"], width=2.0)
            p = _loop(t, 1.3, offset=idx * 0.42)
            draw_packet(ctx, lb_x + 110, lb_y, app_x - 114, ay, p, col)
            draw_packet(ctx, app_x + 114, ay, db_x - 102, db_y, (p + 0.5) % 1.0, ACCENTS["indigo"])
        else:
            draw_connection(ctx, lb_x + 110, lb_y, app_x - 114, ay, ACCENTS["red"], width=2.0, dashed=True, label="HEALTH ✕")

    draw_arch_node(ctx, db_x, db_y, 195, 145, "db", "Database", "PostgreSQL", ACCENTS["indigo"], load_pct=0.55)

    if is_stateless:
        sess_x, sess_y = STAGE_X + 990, STAGE_Y + 735
        draw_arch_node(ctx, sess_x, sess_y, 310, 128, "cache", "Shared Session Store", "Redis Cluster (session:uid)", ACCENTS["emerald"], badge="SHARED STATE", highlight=True)
        for ay in app_ys:
            draw_connection(ctx, app_x + 40, ay + 68, sess_x - 90, sess_y - 58, ACCENTS["emerald"], width=1.8, dashed=True, dash_offset=-t * 25)
        draw_packet(ctx, app_x + 40, app_ys[1] + 68, sess_x - 90, sess_y - 58, _loop(t, 1.5), ACCENTS["emerald"])


# =====================================================================
# CHAPTER 4: Database Replication
# =====================================================================
def draw_ch04(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    if cue == "db_bottleneck":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "50,000 Users: Single Database Hits 98% CPU Wall", ACCENTS["red"])
        draw_arch_node(ctx, STAGE_X + 240, STAGE_Y + 420, 220, 150, "server", "App Fleet (x8)", "~1,200 QPS total", ACCENTS["cyan"])
        draw_arch_node(ctx, STAGE_X + 760, STAGE_Y + 420, 260, 175, "db", "Single Database", "CPU 98%  •  p99: 900ms", ACCENTS["red"], badge="BOTTLENECK", badge_color=ACCENTS["red"], highlight=True, load_pct=0.97)
        for i, off in enumerate((-55, -18, 18, 55)):
            draw_connection(ctx, STAGE_X + 356, STAGE_Y + 420 + off * 0.4, STAGE_X + 622, STAGE_Y + 420 + off * 0.7, ACCENTS["red"], width=2.4)
            draw_packet(ctx, STAGE_X + 356, STAGE_Y + 420 + off * 0.4, STAGE_X + 622, STAGE_Y + 420 + off * 0.7, _loop(t, 1.1, i * 0.25), ACCENTS["red"])

        # Workload mix card
        draw_card(ctx, STAGE_X + 940, STAGE_Y + 265, 310, 310, radius=14, fill=CARD_BG, stroke=ACCENTS["indigo"])
        draw_text(ctx, "WORKLOAD SPLIT", STAGE_X + 1095, STAGE_Y + 292, "JetBrains Mono Bold 14", ACCENTS["indigo"], align="center")
        draw_text(ctx, "85%", STAGE_X + 1095, STAGE_Y + 334, "JetBrains Mono Bold 46", ACCENTS["cyan"], align="center")
        draw_text(ctx, "SELECT / Reads", STAGE_X + 1095, STAGE_Y + 416, "Inter SemiBold 16", TEXT_PRIMARY, align="center")
        draw_text(ctx, "15% INSERT / UPDATE", STAGE_X + 1095, STAGE_Y + 468, "JetBrains Mono Medium 15", ACCENTS["amber"], align="center")
        draw_text(ctx, "-> Split Reads & Writes!", STAGE_X + 1095, STAGE_Y + 518, "Inter Bold 16", ACCENTS["emerald"], align="center")
        return

    is_lag = cue == "replication_lag"
    is_fail = cue == "replica_failover"
    banner = {
        "primary_replica": "Primary-Replica Replication: Writes -> Primary, Reads -> Replicas",
        "replication_lag": "Trade-Off: Async WAL Stream Causes Temporary Replication Lag",
        "replica_failover": "High Availability: Replica Auto-Promotes When Primary Crashes",
    }[cue]
    _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, banner, ACCENTS["amber"] if is_lag else (ACCENTS["red"] if is_fail else ACCENTS["indigo"]))

    app_x, app_y = STAGE_X + 205, STAGE_Y + 430
    pri_x, pri_y = STAGE_X + 640, STAGE_Y + 250
    rep_x = STAGE_X + 1045
    rep_ys = [STAGE_Y + 230, STAGE_Y + 455, STAGE_Y + 680]

    draw_arch_node(ctx, app_x, app_y, 215, 155, "server", "App Tier", "Read/Write Router", ACCENTS["cyan"])

    pri_dead = is_fail
    draw_arch_node(
        ctx, pri_x, pri_y, 235, 150, "db",
        "Primary DB" if not pri_dead else "Old Primary",
        "OFFLINE CRASH" if pri_dead else "Writes Only (15%)",
        ACCENTS["red"] if pri_dead else ACCENTS["amber"],
        badge="DOWN" if pri_dead else "PRIMARY",
        badge_color=ACCENTS["red"] if pri_dead else ACCENTS["amber"],
        healthy=not pri_dead,
        highlight=not pri_dead,
        load_pct=0.0 if pri_dead else 0.35,
    )

    for idx, ry in enumerate(rep_ys):
        promoted = is_fail and idx == 0
        col = ACCENTS["amber"] if promoted else (ACCENTS["red"] if (is_lag and idx == 1) else ACCENTS["cyan"])
        sub = "New Write Primary!" if promoted else ("Lagging ~25ms" if (is_lag and idx == 1) else "Read-Only (SELECT)")
        badge = "PROMOTED" if promoted else ("STALE READ" if (is_lag and idx == 1) else f"REPLICA {idx + 1}")
        draw_arch_node(
            ctx, rep_x, ry, 235, 140, "db",
            f"Replica {idx + 1}" if not promoted else "Replica 1 -> Primary",
            sub,
            col,
            badge=badge,
            badge_color=col,
            highlight=promoted or (is_lag and idx == 1),
            load_pct=0.38,
        )

        # WAL replication stream from Primary to Replicas
        if not pri_dead:
            draw_connection(
                ctx, pri_x + 120, pri_y + 15, rep_x - 122, ry - 15,
                ACCENTS["emerald"], width=2.2, dashed=True, dash_offset=-t * 32,
                label="WAL" if idx == 1 else None
            )
            draw_packet(ctx, pri_x + 120, pri_y + 15, rep_x - 122, ry - 15, _loop(t, 1.8, idx * 0.3), ACCENTS["emerald"])

        # App Read arrows to Replicas
        if not promoted:
            draw_connection(ctx, app_x + 112, app_y + 25, rep_x - 122, ry + 15, ACCENTS["cyan"], width=2.0, curve=25 if idx == 2 else 0, label="READ" if idx == 1 else None)
            draw_packet(ctx, app_x + 112, app_y + 25, rep_x - 122, ry + 15, _loop(t, 1.4, idx * 0.35), ACCENTS["cyan"], curve=25 if idx == 2 else 0)

    # Write arrow
    if not pri_dead:
        draw_connection(ctx, app_x + 112, app_y - 30, pri_x - 122, pri_y, ACCENTS["amber"], width=3.0, label="WRITE")
        draw_packet(ctx, app_x + 112, app_y - 30, pri_x - 122, pri_y, _loop(t, 1.5), ACCENTS["amber"])
    else:
        draw_connection(ctx, app_x + 112, app_y - 35, rep_x - 122, rep_ys[0], ACCENTS["amber"], width=3.2, curve=-85, label="NEW WRITE PATH")
        draw_packet(ctx, app_x + 112, app_y - 35, rep_x - 122, rep_ys[0], _loop(t, 1.3), ACCENTS["amber"], curve=-85)

    if is_lag:
        draw_card(ctx, STAGE_X + 380, STAGE_Y + 625, 470, 145, radius=12, fill=CARD_BG, stroke=ACCENTS["amber"])
        draw_text(ctx, "REPLICATION LAG EXAMPLE", STAGE_X + 405, STAGE_Y + 645, "JetBrains Mono Bold 13", ACCENTS["amber"])
        draw_text(ctx, "1. User updates avatar -> Primary (t=0ms)\n2. User reloads page -> Replica 2 (t=5ms)\n3. Fix: Read-your-own-writes from Primary", STAGE_X + 405, STAGE_Y + 675, "Inter Medium 15", TEXT_PRIMARY)


# =====================================================================
# CHAPTER 5: In-Memory Caching (Redis)
# =====================================================================
def draw_ch05(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    if cue == "ram_vs_disk":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "In-Memory Cache (Redis) Cuts Read Latency 50x - 100x", ACCENTS["emerald"])
        draw_card(ctx, STAGE_X + 80, STAGE_Y + 145, 1130, 290, radius=16, fill=CARD_BG, stroke=BORDER_SUBTLE)
        draw_text(ctx, "READ LATENCY BENCHMARK", STAGE_X + 115, STAGE_Y + 172, "JetBrains Mono Bold 15", ACCENTS["emerald"])

        # Redis bar
        draw_text(ctx, "Redis (RAM)", STAGE_X + 115, STAGE_Y + 235, "Inter Bold 20", ACCENTS["emerald"])
        rounded_rect_path(ctx, STAGE_X + 330, STAGE_Y + 232, 34, 34, 8)
        ctx.set_source_rgba(*ACCENTS["emerald"])
        ctx.fill()
        draw_text(ctx, "0.8 ms  (50x - 100x Faster!)", STAGE_X + 385, STAGE_Y + 236, "JetBrains Mono Bold 18", ACCENTS["emerald"])

        # DB bar
        draw_text(ctx, "Disk SQL DB", STAGE_X + 115, STAGE_Y + 325, "Inter Bold 20", ACCENTS["indigo"])
        bar_w = 780 * ease_out_cubic(min(1.0, bt / 1.0))
        rounded_rect_path(ctx, STAGE_X + 330, STAGE_Y + 322, max(20, bar_w), 34, 8)
        ctx.set_source_rgba(*ACCENTS["indigo"])
        ctx.fill()
        draw_text(ctx, "35.0 ms (SQL parse + disk I/O)", STAGE_X + 348, STAGE_Y + 326, "JetBrains Mono Bold 16", TEXT_PRIMARY)

        # Impact cards
        draw_arch_node(ctx, STAGE_X + 360, STAGE_Y + 620, 320, 170, "cache", "Redis Cache Hit Ratio", "92% served from memory", ACCENTS["emerald"], highlight=True, load_pct=0.25)
        draw_arch_node(ctx, STAGE_X + 930, STAGE_Y + 620, 320, 170, "db", "Database Load Drops", "90% CPU -> 18% CPU", ACCENTS["indigo"], badge="-80% QUERIES", badge_color=ACCENTS["emerald"], load_pct=0.18)
        return

    if cue == "cache_aside":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Cache-Aside (Lazy Loading): Check Redis -> Hit or Fallback to DB", ACCENTS["emerald"])
        app_x, app_y = STAGE_X + 230, STAGE_Y + 430
        cache_x, cache_y = STAGE_X + 760, STAGE_Y + 245
        db_x, db_y = STAGE_X + 760, STAGE_Y + 620

        draw_arch_node(ctx, app_x, app_y, 220, 155, "server", "App Server", "GET /profile/42", ACCENTS["cyan"], highlight=True)
        draw_arch_node(ctx, cache_x, cache_y, 260, 155, "cache", "Redis Cache", "RAM Key-Value Store", ACCENTS["emerald"], badge="HIT: 0.8ms", highlight=True, load_pct=0.32)
        draw_arch_node(ctx, db_x, db_y, 260, 155, "db", "Primary / Replica", "Source of Truth", ACCENTS["indigo"], badge="MISS FALLBACK", badge_color=ACCENTS["amber"], load_pct=0.22)

        draw_connection(ctx, app_x + 115, app_y - 35, cache_x - 135, cache_y, ACCENTS["emerald"], width=3.0, label="1. Check Cache")
        draw_connection(ctx, app_x + 115, app_y + 35, db_x - 135, db_y, ACCENTS["amber"], width=2.4, label="2. On Miss: Read DB")
        draw_connection(ctx, db_x, db_y - 82, cache_x, cache_y + 82, ACCENTS["cyan"], width=2.4, dashed=True, dash_offset=-t * 25, label="3. SET EX 300")

        phase = _loop(t, 4.0)
        if phase < 0.45:
            draw_packet(ctx, app_x + 115, app_y - 35, cache_x - 135, cache_y, phase / 0.45, ACCENTS["emerald"])
        else:
            sub_p = (phase - 0.45) / 0.55
            if sub_p < 0.5:
                draw_packet(ctx, app_x + 115, app_y + 35, db_x - 135, db_y, sub_p / 0.5, ACCENTS["amber"])
            else:
                draw_packet(ctx, db_x, db_y - 82, cache_x, cache_y + 82, (sub_p - 0.5) / 0.5, ACCENTS["cyan"])

        # Flow legend card on right
        draw_card(ctx, STAGE_X + 960, STAGE_Y + 230, 290, 410, radius=14, fill=CARD_BG, stroke=ACCENTS["emerald"])
        draw_text(ctx, "CACHE-ASIDE STEPS", STAGE_X + 1105, STAGE_Y + 260, "JetBrains Mono Bold 14", ACCENTS["emerald"], align="center")
        steps = [
            "1. GET user:42 from Redis",
            "2a. HIT -> return in <1ms",
            "2b. MISS -> query SQL DB",
            "3. SET user:42 + TTL=300s",
            "4. Return result to client",
        ]
        for i, s in enumerate(steps):
            draw_text(ctx, s, STAGE_X + 985, STAGE_Y + 315 + i * 62, "Inter Medium 15", TEXT_PRIMARY)
        return

    if cue == "cache_eviction":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Memory Limits: TTL Expiration & LRU Eviction Policy", ACCENTS["emerald"])
        draw_card(ctx, STAGE_X + 120, STAGE_Y + 150, 1050, 560, radius=16, fill=CARD_BG, stroke=ACCENTS["emerald"])
        draw_text(ctx, "REDIS RAM RING BUFFER (4 SLOTS) — LRU EVICTION", STAGE_X + 645, STAGE_Y + 185, "JetBrains Mono Bold 16", ACCENTS["emerald"], align="center")
        slots = [
            ("user:108", "HOT • 2ms ago", "TTL 240s", ACCENTS["emerald"], False),
            ("feed:top", "HOT • 18ms ago", "TTL 55s", ACCENTS["emerald"], False),
            ("post:912", "WARM • 4s ago", "TTL 180s", ACCENTS["cyan"], False),
            ("old:771", "COLD • 58m ago", "EVICTED ->", ACCENTS["red"], True),
        ]
        for i, (k, age, ttl, col, evict) in enumerate(slots):
            sx = STAGE_X + 170 + i * 245
            draw_card(ctx, sx, STAGE_Y + 260, 215, 250, radius=12, fill=CARD_BG_ALT, stroke=col, glow=col if evict else None)
            draw_text(ctx, k, sx + 107, STAGE_Y + 295, "JetBrains Mono Bold 18", col, align="center")
            draw_text(ctx, age, sx + 107, STAGE_Y + 355, "Inter Medium 15", TEXT_SECONDARY, align="center")
            draw_text(ctx, ttl, sx + 107, STAGE_Y + 415, "JetBrains Mono Bold 15", col, align="center")
        draw_text(
            ctx,
            "New hot key 'trending:news' arrives -> evicts Least Recently Used slot 'old:771'",
            STAGE_X + 645, STAGE_Y + 595, "Inter SemiBold 19", ACCENTS["amber"], align="center"
        )
        return

    # cache_pitfalls
    _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Production Cache Pitfalls & Defenses", ACCENTS["amber"])
    # Top: Stampede
    draw_card(ctx, STAGE_X + 60, STAGE_Y + 125, 1170, 285, radius=14, fill=CARD_BG, stroke=ACCENTS["red"])
    draw_text(ctx, "1. CACHE STAMPEDE (THUNDERING HERD)", STAGE_X + 95, STAGE_Y + 152, "JetBrains Mono Bold 16", ACCENTS["red"])
    draw_text(ctx, "10,000 concurrent requests miss expired viral key at once -> slam DB together", STAGE_X + 95, STAGE_Y + 188, "Inter Medium 17", TEXT_PRIMARY)
    draw_text(ctx, "FIX: Single-flight Mutex Lock (only 1 worker queries DB) + Random TTL Jitter", STAGE_X + 95, STAGE_Y + 230, "Inter Bold 17", ACCENTS["emerald"])
    draw_arch_node(ctx, STAGE_X + 260, STAGE_Y + 335, 220, 114, "client", "10K Requests", "Expired Key", ACCENTS["red"])
    draw_arch_node(ctx, STAGE_X + 645, STAGE_Y + 335, 240, 114, "cache", "Mutex Coalescer", "1 DB Flight Only", ACCENTS["emerald"], highlight=True)
    draw_arch_node(ctx, STAGE_X + 1030, STAGE_Y + 335, 220, 114, "db", "Database Safe", "Protected!", ACCENTS["indigo"])
    draw_connection(ctx, STAGE_X + 375, STAGE_Y + 335, STAGE_X + 520, STAGE_Y + 335, ACCENTS["red"], width=3.0)
    draw_connection(ctx, STAGE_X + 770, STAGE_Y + 335, STAGE_X + 915, STAGE_Y + 335, ACCENTS["emerald"], width=2.2, label="1 req")

    # Bottom: Penetration
    draw_card(ctx, STAGE_X + 60, STAGE_Y + 445, 1170, 285, radius=14, fill=CARD_BG, stroke=ACCENTS["amber"])
    draw_text(ctx, "2. CACHE PENETRATION (MISSING KEY FLOOD)", STAGE_X + 95, STAGE_Y + 472, "JetBrains Mono Bold 16", ACCENTS["amber"])
    draw_text(ctx, "Attackers request fake IDs (id=-999) that never exist in Redis or DB", STAGE_X + 95, STAGE_Y + 508, "Inter Medium 17", TEXT_PRIMARY)
    draw_text(ctx, "FIX: Bloom Filter Gate drops invalid IDs in memory + Cache Null placeholders", STAGE_X + 95, STAGE_Y + 550, "Inter Bold 17", ACCENTS["emerald"])
    draw_arch_node(ctx, STAGE_X + 260, STAGE_Y + 655, 220, 114, "client", "Fake ID: -999", "Bot Traffic", ACCENTS["red"])
    draw_arch_node(ctx, STAGE_X + 645, STAGE_Y + 655, 240, 114, "lb", "Bloom Filter", "Definitely Not Here", ACCENTS["emerald"], highlight=True)
    draw_arch_node(ctx, STAGE_X + 1030, STAGE_Y + 655, 220, 114, "db", "Database", "0 Queries Hit", ACCENTS["indigo"])
    draw_connection(ctx, STAGE_X + 375, STAGE_Y + 655, STAGE_X + 520, STAGE_Y + 655, ACCENTS["red"], label="BLOCKED")


# =====================================================================
# CHAPTER 6: CDN & Global Edge Delivery
# =====================================================================
def draw_ch06(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    is_pops = cue == "cdn_pops"
    is_hdr = cue == "cdn_headers"

    if is_hdr:
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Pull CDN + Immutable Content Hashing (Zero Stale Assets)", ACCENTS["amber"])
        ux, uy = STAGE_X + 190, STAGE_Y + 430
        ex, ey = STAGE_X + 635, STAGE_Y + 430
        ox, oy = STAGE_X + 1080, STAGE_Y + 430

        draw_arch_node(ctx, ux, uy, 210, 150, "client", "Global Browsers", "GET /app.9f2c.js", ACCENTS["cyan"])
        draw_arch_node(ctx, ex, ey, 250, 165, "cdn", "CDN Edge PoP", "max-age=31536000", ACCENTS["amber"], badge="EDGE CACHE", highlight=True)
        draw_arch_node(ctx, ox, oy, 230, 150, "db", "Origin S3 / Blob", "Static Assets", ACCENTS["indigo"])

        draw_connection(ctx, ux + 110, uy, ex - 130, ey, ACCENTS["emerald"], width=3.0, label="2nd..1M Users: 12ms HIT")
        draw_connection(ctx, ex + 130, ey, ox - 120, oy, ACCENTS["amber"], width=2.4, dashed=True, label="1st Miss Only: Pull")
        draw_packet(ctx, ux + 110, uy, ex - 130, ey, _loop(t, 1.3), ACCENTS["emerald"])
        draw_packet(ctx, ex + 130, ey, ox - 120, oy, _loop(t, 3.0), ACCENTS["amber"])

        draw_card(ctx, STAGE_X + 190, STAGE_Y + 625, 910, 120, radius=12, fill=CARD_BG, stroke=ACCENTS["amber"])
        draw_text(
            ctx,
            "HTTP/2 200 OK\nCache-Control: public, max-age=31536000, immutable   |   X-Cache: HIT from NRT57",
            STAGE_X + 225, STAGE_Y + 655, "JetBrains Mono Regular 15", ACCENTS["emerald"]
        )
        return

    _draw_pill_banner(
        ctx, STAGE_CX, STAGE_Y + 34,
        "Global Edge CDN: 15 ms Local Edge vs 200 ms Cross-Ocean Round Trip" if is_pops else "1M Global Users: Speed of Light Bottleneck to Single Origin",
        ACCENTS["amber"] if is_pops else ACCENTS["red"],
    )

    # Stylized Geo Grid
    _draw_zone_box(ctx, STAGE_X + 60, STAGE_Y + 120, 1170, 625, "GLOBAL ANYCAST NETWORK", ACCENTS["amber"] if is_pops else ACCENTS["slate"])

    origin_x, origin_y = STAGE_X + 245, STAGE_Y + 350
    tokyo_user_x, tokyo_user_y = STAGE_X + 1110, STAGE_Y + 415
    london_user_x, london_user_y = STAGE_X + 560, STAGE_Y + 245
    sp_user_x, sp_user_y = STAGE_X + 390, STAGE_Y + 610

    draw_arch_node(ctx, origin_x, origin_y, 215, 145, "server", "Origin (Virginia)", "us-east-1", ACCENTS["indigo"], load_pct=0.25 if is_pops else 0.91)
    draw_arch_node(ctx, tokyo_user_x, tokyo_user_y, 185, 130, "client", "Tokyo User", "ap-northeast", ACCENTS["cyan"])

    if not is_pops:
        draw_connection(
            ctx, tokyo_user_x - 98, tokyo_user_y - 10, origin_x + 112, origin_y + 10,
            ACCENTS["red"], width=3.2, curve=-110, label="210 ms Cross-Ocean RTT!"
        )
        draw_packet(ctx, tokyo_user_x - 98, tokyo_user_y - 10, origin_x + 112, origin_y + 10, _loop(t, 2.5), ACCENTS["red"], curve=-110)
    else:
        pops = [
            (STAGE_X + 795, STAGE_Y + 415, "Tokyo PoP", "15 ms"),
            (london_user_x, london_user_y, "London PoP", "14 ms"),
            (sp_user_x, sp_user_y, "São Paulo PoP", "18 ms"),
        ]
        for px, py, name, lat in pops:
            draw_arch_node(ctx, px, py, 185, 130, "cdn", name, lat, ACCENTS["amber"], badge="EDGE HIT", highlight=True)
            draw_connection(ctx, origin_x + 95, origin_y, px - 95, py, ACCENTS["slate"], width=1.6, dashed=True)
        draw_connection(ctx, tokyo_user_x - 98, tokyo_user_y, STAGE_X + 892, STAGE_Y + 415, ACCENTS["emerald"], width=3.2, label="15 ms!")
        draw_packet(ctx, tokyo_user_x - 98, tokyo_user_y, STAGE_X + 892, STAGE_Y + 415, _loop(t, 1.0), ACCENTS["emerald"])


# =====================================================================
# CHAPTER 7: Async Queues & Workers
# =====================================================================
def draw_ch07(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    if cue == "sync_blocking":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Synchronous Blocking Trap: Heavy Jobs Stall Web Threads", ACCENTS["red"])
        draw_arch_node(ctx, STAGE_X + 210, STAGE_Y + 420, 210, 145, "client", "Upload Burst", "60,000 QPS", ACCENTS["cyan"])
        draw_arch_node(ctx, STAGE_X + 610, STAGE_Y + 420, 240, 160, "server", "API Workers", "Threads Blocked 15s!", ACCENTS["red"], badge="504 TIMEOUT", badge_color=ACCENTS["red"], highlight=True, load_pct=0.98)
        draw_arch_node(ctx, STAGE_X + 1040, STAGE_Y + 280, 230, 135, "server", "Video Encode", "12 sec CPU", ACCENTS["amber"])
        draw_arch_node(ctx, STAGE_X + 1040, STAGE_Y + 560, 230, 135, "server", "SMTP + PDF", "4 sec I/O", ACCENTS["amber"])
        draw_connection(ctx, STAGE_X + 320, STAGE_Y + 420, STAGE_X + 485, STAGE_Y + 420, ACCENTS["red"], width=3.5, label="WAIT 15s -> 504")
        draw_connection(ctx, STAGE_X + 735, STAGE_Y + 390, STAGE_X + 920, STAGE_Y + 280, ACCENTS["red"], width=2.4)
        draw_connection(ctx, STAGE_X + 735, STAGE_Y + 450, STAGE_X + 920, STAGE_Y + 560, ACCENTS["red"], width=2.4)
        return

    is_rel = cue == "queue_reliability"
    _draw_pill_banner(
        ctx, STAGE_CX, STAGE_Y + 34,
        "Load Leveling & Dead Letter Queue (DLQ) Resilience" if is_rel else "Producer -> Message Queue -> Background Worker Pool",
        ACCENTS["emerald"] if is_rel else ACCENTS["cyan"],
    )

    cli_x, cli_y = STAGE_X + 155, STAGE_Y + 355
    api_x, api_y = STAGE_X + 440, STAGE_Y + 355
    q_x, q_y = STAGE_X + 755, STAGE_Y + 355
    w_x = STAGE_X + 1095
    w_ys = [STAGE_Y + 205, STAGE_Y + 365, STAGE_Y + 525]

    draw_arch_node(ctx, cli_x, cli_y, 185, 140, "client", "Users (2.5M)", "Flash Spike!", ACCENTS["cyan"])
    draw_arch_node(ctx, api_x, api_y, 210, 145, "server", "API Producer", "202 Accepted (11ms)", ACCENTS["emerald"], badge="FAST RETURN", highlight=True, load_pct=0.28)
    draw_arch_node(ctx, q_x, q_y, 240, 155, "queue", "Message Queue", "Kafka / SQS Buffer", ACCENTS["amber"], badge="BUFFERING", highlight=True)

    draw_connection(ctx, cli_x + 98, cli_y, api_x - 110, api_y, ACCENTS["cyan"], width=2.8, label="11ms")
    draw_connection(ctx, api_x + 110, api_y, q_x - 125, q_y, ACCENTS["amber"], width=2.8, label="Enqueue")
    draw_packet(ctx, cli_x + 98, cli_y, api_x - 110, api_y, _loop(t, 1.0), ACCENTS["cyan"])
    draw_packet(ctx, api_x + 110, api_y, q_x - 125, q_y, _loop(t, 1.1, 0.3), ACCENTS["amber"])

    for idx, wy in enumerate(w_ys):
        draw_arch_node(ctx, w_x, wy, 200, 128, "server", f"Worker {idx + 1}", "Steady Rate", ACCENTS["indigo"], load_pct=0.55)
        draw_connection(ctx, q_x + 125, q_y, w_x - 105, wy, ACCENTS["indigo"], width=2.2)
        draw_packet(ctx, q_x + 125, q_y, w_x - 105, wy, _loop(t, 1.6, idx * 0.45), ACCENTS["indigo"])

    if is_rel:
        dlq_x, dlq_y = STAGE_X + 755, STAGE_Y + 675
        draw_arch_node(ctx, dlq_x, dlq_y, 290, 136, "queue", "Dead Letter Queue", "Failed 3x -> Isolate", ACCENTS["red"], badge="DLQ", badge_color=ACCENTS["red"])
        draw_connection(ctx, w_x - 95, w_ys[2] + 55, dlq_x + 150, dlq_y, ACCENTS["red"], width=2.2, dashed=True, label="Poison Pill")
        draw_packet(ctx, w_x - 95, w_ys[2] + 55, dlq_x + 150, dlq_y, _loop(t, 2.4), ACCENTS["red"])

        # Spike smoothing mini chart
        draw_card(ctx, STAGE_X + 68, STAGE_Y + 575, 480, 195, radius=12, fill=CARD_BG, stroke=ACCENTS["emerald"])
        draw_text(ctx, "LOAD LEVELING", STAGE_X + 94, STAGE_Y + 595, "JetBrains Mono Bold 13", ACCENTS["emerald"])
        draw_text(ctx, "Incoming Spike: 10x burst", STAGE_X + 94, STAGE_Y + 630, "Inter Medium 14", ACCENTS["amber"])
        draw_text(ctx, "DB Write Rate: Flat & Healthy", STAGE_X + 94, STAGE_Y + 662, "Inter Medium 14", ACCENTS["emerald"])
        draw_text(ctx, "Retries: Exponential backoff + Idempotency", STAGE_X + 94, STAGE_Y + 705, "JetBrains Mono Regular 12", TEXT_SECONDARY)


# =====================================================================
# CHAPTER 8: Database Sharding & Partitioning
# =====================================================================
def draw_ch08(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    if cue == "write_ceiling":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "5M Users: Single Write Primary Hits IOPS & Storage Wall -> Shard!", ACCENTS["red"])
        draw_arch_node(ctx, STAGE_X + 260, STAGE_Y + 420, 240, 165, "db", "Single Primary", "Write IOPS 100% FULL!", ACCENTS["red"], badge="SPLITTING", badge_color=ACCENTS["red"], highlight=True, load_pct=0.98)
        for i in range(4):
            sy = STAGE_Y + 175 + i * 165
            draw_arch_node(ctx, STAGE_X + 920, sy, 250, 130, "db", f"DB Shard {i}", "25% of Users & Writes", ACCENTS["indigo"], badge=f"SHARD {i}", highlight=True, load_pct=0.25)
            draw_connection(ctx, STAGE_X + 388, STAGE_Y + 420, STAGE_X + 790, sy, ACCENTS["indigo"], width=2.4)
            draw_packet(ctx, STAGE_X + 388, STAGE_Y + 420, STAGE_X + 790, sy, _loop(t, 1.4, i * 0.25), ACCENTS["indigo"])
        return

    if cue == "sharding_strategies":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Sharding Strategies: Range (Hotspot Risk) vs Hash (Even Load)", ACCENTS["indigo"])
        # Left: Range Sharding
        _draw_zone_box(ctx, STAGE_X + 55, STAGE_Y + 115, 575, 665, "RANGE SHARDING (e.g. by Date)", ACCENTS["red"])
        for i, (lbl, pct, col) in enumerate([("Jan-Mar", 0.12, ACCENTS["slate"]), ("Apr-Jun", 0.18, ACCENTS["slate"]), ("Jul-Sep", 0.25, ACCENTS["cyan"]), ("Today!", 0.96, ACCENTS["red"])]):
            draw_arch_node(ctx, STAGE_X + 342, STAGE_Y + 225 + i * 142, 320, 124, "db", f"Shard {i} ({lbl})", "Hotspot on latest shard!" if i == 3 else "Mostly idle", col, highlight=(i == 3), load_pct=pct)

        # Right: Hash Sharding
        _draw_zone_box(ctx, STAGE_X + 660, STAGE_Y + 115, 575, 665, "HASH SHARDING  hash(user_id) % 4", ACCENTS["emerald"])
        for i in range(4):
            draw_arch_node(ctx, STAGE_X + 947, STAGE_Y + 225 + i * 142, 320, 124, "db", f"Shard {i}", "~25% balanced writes", ACCENTS["emerald"], highlight=True, load_pct=0.38)
        return

    if cue == "consistent_hashing":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Consistent Hashing Ring: Adding Shard 4 Moves Only ~1/N Keys", ACCENTS["cyan"])
        ring_cx, ring_cy, ring_r = STAGE_X + 415, STAGE_Y + 455, 245
        ctx.new_sub_path()
        ctx.arc(ring_cx, ring_cy, ring_r, 0, 2 * math.pi)
        ctx.set_source_rgba(*with_alpha(ACCENTS["cyan"], 0.45))
        ctx.set_line_width(4.0)
        ctx.stroke()

        add_s4 = bt > 2.5
        shards = [
            (0.0, "S0", ACCENTS["cyan"], False),
            (math.pi * 0.5, "S1", ACCENTS["indigo"], False),
            (math.pi, "S2", ACCENTS["emerald"], False),
            (math.pi * 1.5, "S3", ACCENTS["amber"], False),
        ]
        if add_s4:
            shards.append((math.pi * 0.25, "S4", ACCENTS["pink"], True))

        for ang, name, col, is_new in shards:
            sx = ring_cx + ring_r * math.cos(ang - math.pi / 2)
            sy = ring_cy + ring_r * math.sin(ang - math.pi / 2)
            ctx.new_sub_path()
            ctx.arc(sx, sy, 28, 0, 2 * math.pi)
            ctx.set_source_rgba(*CARD_BG_ALT)
            ctx.fill_preserve()
            ctx.set_source_rgba(*col)
            ctx.set_line_width(3.0)
            ctx.stroke()
            draw_text(ctx, name, sx, sy, "JetBrains Mono Bold 15", col, align="center", valign="center")
            if is_new:
                draw_text(ctx, "NEW!", sx + 48, sy - 34, "JetBrains Mono Bold 12", ACCENTS["pink"], align="center")

        # Keys around ring
        for i in range(12):
            ka = (i / 12.0) * 2 * math.pi
            kx = ring_cx + (ring_r - 38) * math.cos(ka - math.pi / 2)
            ky = ring_cy + (ring_r - 38) * math.sin(ka - math.pi / 2)
            moved = add_s4 and (0.0 < ka <= math.pi * 0.25)
            kc = ACCENTS["pink"] if moved else ACCENTS["slate"]
            ctx.new_sub_path()
            ctx.arc(kx, ky, 7.5, 0, 2 * math.pi)
            ctx.set_source_rgba(*kc)
            ctx.fill()

        # Explanation card on right
        draw_card(ctx, STAGE_X + 745, STAGE_Y + 210, 495, 470, radius=16, fill=CARD_BG, stroke=ACCENTS["cyan"])
        draw_text(ctx, "WHY A HASH RING?", STAGE_X + 780, STAGE_Y + 245, "JetBrains Mono Bold 15", ACCENTS["cyan"])
        draw_text(ctx, "Naive hash(k) % N:\nAdding 1 shard moves ~80% of keys!\n\nConsistent Hashing Ring:\n• Keys walk clockwise to next shard\n• Adding S4 only moves keys in\n  the pink arc (~20% of data)\n• Virtual nodes balance ring evenly", STAGE_X + 780, STAGE_Y + 295, "Inter Medium 17", TEXT_PRIMARY)
        return

    # sharding_tradeoffs
    _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Sharding Trade-Offs: Scatter-Gather Joins & Distributed Sagas", ACCENTS["amber"])
    draw_arch_node(ctx, STAGE_X + 230, STAGE_Y + 420, 220, 150, "server", "Query Router", "Cross-Shard JOIN!", ACCENTS["amber"], highlight=True)
    for i in range(4):
        sy = STAGE_Y + 175 + i * 165
        draw_arch_node(ctx, STAGE_X + 740, sy, 230, 125, "db", f"Shard {i}", "Scatter-Gather", ACCENTS["indigo"])
        draw_connection(ctx, STAGE_X + 345, STAGE_Y + 420, STAGE_X + 620, sy, ACCENTS["amber"], width=2.2, dashed=True)
        draw_packet(ctx, STAGE_X + 345, STAGE_Y + 420, STAGE_X + 620, sy, _loop(t, 1.3), ACCENTS["amber"])
    draw_card(ctx, STAGE_X + 910, STAGE_Y + 220, 340, 410, radius=14, fill=CARD_BG, stroke=ACCENTS["amber"])
    draw_text(ctx, "SHARDING COMPLEXITY", STAGE_X + 938, STAGE_Y + 250, "JetBrains Mono Bold 14", ACCENTS["amber"])
    draw_text(ctx, "• No native multi-shard JOINs\n• Two-phase commit is slow\n• Use Saga event workflows\n• Rebalancing live data hurts\n• Exhaust indexes & caching first!", STAGE_X + 938, STAGE_Y + 305, "Inter Medium 16", TEXT_PRIMARY)


# =====================================================================
# CHAPTER 9: Protection, Services & Observability
# =====================================================================
def draw_ch09(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    if cue == "rate_limiting":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "API Gateway Rate Limiting: Token Bucket Protects Origin", ACCENTS["emerald"])
        draw_arch_node(ctx, STAGE_X + 195, STAGE_Y + 280, 210, 135, "client", "Legit Users", "Normal Pace", ACCENTS["cyan"])
        draw_arch_node(ctx, STAGE_X + 195, STAGE_Y + 560, 210, 135, "client", "Bot Flood", "10,000 req/s", ACCENTS["red"], badge="ABUSE", badge_color=ACCENTS["red"])
        draw_arch_node(ctx, STAGE_X + 625, STAGE_Y + 420, 260, 180, "lb", "API Gateway", "Redis Token Bucket", ACCENTS["emerald"], badge="RATE LIMITER", highlight=True)
        draw_arch_node(ctx, STAGE_X + 1070, STAGE_Y + 420, 230, 160, "server", "Core Services", "Protected & Healthy", ACCENTS["emerald"], load_pct=0.35)

        draw_connection(ctx, STAGE_X + 305, STAGE_Y + 280, STAGE_X + 490, STAGE_Y + 390, ACCENTS["cyan"], width=2.8, label="Tokens OK")
        draw_connection(ctx, STAGE_X + 305, STAGE_Y + 560, STAGE_X + 490, STAGE_Y + 455, ACCENTS["red"], width=2.8, dashed=True, label="429 DROPPED")
        draw_connection(ctx, STAGE_X + 760, STAGE_Y + 420, STAGE_X + 950, STAGE_Y + 420, ACCENTS["emerald"], width=3.0, label="200 OK")

        draw_packet(ctx, STAGE_X + 305, STAGE_Y + 280, STAGE_X + 490, STAGE_Y + 390, _loop(t, 1.2), ACCENTS["cyan"])
        draw_packet(ctx, STAGE_X + 760, STAGE_Y + 420, STAGE_X + 950, STAGE_Y + 420, _loop(t, 1.2, 0.4), ACCENTS["emerald"])
        draw_packet(ctx, STAGE_X + 305, STAGE_Y + 560, STAGE_X + 430, STAGE_Y + 490, _loop(t, 0.7), ACCENTS["red"], label="429")
        return

    if cue == "microservices_cb":
        _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Microservices + Circuit Breaker Prevent Cascading Failures", ACCENTS["indigo"])
        draw_arch_node(ctx, STAGE_X + 200, STAGE_Y + 420, 210, 150, "lb", "API Gateway", "Domain Router", ACCENTS["cyan"])
        svcs = [
            (STAGE_Y + 215, "Auth Service", "JWT & OAuth", ACCENTS["emerald"], True),
            (STAGE_Y + 420, "Feed Service", "Timeline + Fallback", ACCENTS["cyan"], True),
            (STAGE_Y + 625, "Billing Service", "ACID Ledger", ACCENTS["indigo"], True),
        ]
        for sy, name, sub, col, ok in svcs:
            draw_arch_node(ctx, STAGE_X + 590, sy, 230, 130, "server", name, sub, col, highlight=True)
            draw_connection(ctx, STAGE_X + 310, STAGE_Y + 420, STAGE_X + 470, sy, col, width=2.3)
            draw_packet(ctx, STAGE_X + 310, STAGE_Y + 420, STAGE_X + 470, sy, _loop(t, 1.4), col)

        is_open = (t % 5.0) > 1.8
        cb_col = ACCENTS["red"] if is_open else ACCENTS["emerald"]
        draw_arch_node(
            ctx, STAGE_X + 1045, STAGE_Y + 420, 240, 150, "server",
            "ML Ranker Service",
            "Timeout -> Fast Fallback!" if is_open else "Healthy",
            cb_col,
            badge="CIRCUIT OPEN" if is_open else "CIRCUIT CLOSED",
            badge_color=cb_col,
            healthy=not is_open,
        )
        draw_connection(
            ctx, STAGE_X + 710, STAGE_Y + 420, STAGE_X + 920, STAGE_Y + 420,
            cb_col, width=2.8, dashed=is_open, label="OPEN -> Cached Feed" if is_open else "gRPC"
        )
        return

    # observability
    _draw_pill_banner(ctx, STAGE_CX, STAGE_Y + 34, "Observability: Metrics • Structured Logs • Distributed Traces", ACCENTS["emerald"])
    # Metrics card
    draw_card(ctx, STAGE_X + 55, STAGE_Y + 135, 580, 270, radius=14, fill=CARD_BG, stroke=ACCENTS["cyan"])
    draw_text(ctx, "1. METRICS (SLOs & TAIL LATENCY)", STAGE_X + 85, STAGE_Y + 162, "JetBrains Mono Bold 14", ACCENTS["cyan"])
    draw_text(ctx, "p50: 12ms   p95: 28ms   p99: 45ms   Err: 0.02%", STAGE_X + 85, STAGE_Y + 198, "JetBrains Mono Medium 13", ACCENTS["emerald"])
    # Sparkline
    ctx.save()
    ctx.set_source_rgba(*ACCENTS["cyan"])
    ctx.set_line_width(2.5)
    for idx in range(28):
        px = STAGE_X + 85 + idx * 18.5
        py = STAGE_Y + 335 - 38 * (0.5 + 0.45 * math.sin(idx * 0.55 + t * 2.5))
        if idx == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.stroke()
    ctx.restore()

    # Logs card
    draw_card(ctx, STAGE_X + 660, STAGE_Y + 135, 580, 270, radius=14, fill=CARD_BG, stroke=ACCENTS["amber"])
    draw_text(ctx, "2. STRUCTURED LOGS", STAGE_X + 690, STAGE_Y + 162, "JetBrains Mono Bold 14", ACCENTS["amber"])
    draw_text(
        ctx,
        '{"ts":"17:42:01Z","level":"WARN",\n "trace_id":"8f9a2c","svc":"feed",\n "shard":2,"msg":"replica lag 28ms",\n "user_id":"u_49201"}',
        STAGE_X + 690, STAGE_Y + 210, "JetBrains Mono Regular 15", TEXT_PRIMARY
    )

    # Distributed trace waterfall
    draw_card(ctx, STAGE_X + 55, STAGE_Y + 435, 1185, 315, radius=14, fill=CARD_BG, stroke=ACCENTS["emerald"])
    draw_text(ctx, "3. DISTRIBUTED TRACE WATERFALL  (trace_id: 8f9a2c — Total 31 ms)", STAGE_X + 85, STAGE_Y + 462, "JetBrains Mono Bold 15", ACCENTS["emerald"])
    spans = [
        ("API Gateway", 0.0, 0.08, "2 ms", ACCENTS["cyan"]),
        ("Auth Service", 0.08, 0.16, "5 ms", ACCENTS["emerald"]),
        ("Feed Service", 0.24, 0.48, "15 ms", ACCENTS["indigo"]),
        ("Redis Cache", 0.28, 0.05, "1 ms", ACCENTS["emerald"]),
        ("DB Shard 2", 0.36, 0.28, "8 ms", ACCENTS["amber"]),
    ]
    for i, (sname, s0, sw, dur_s, scol) in enumerate(spans):
        sy = STAGE_Y + 510 + i * 44
        draw_text(ctx, sname, STAGE_X + 85, sy + 5, "JetBrains Mono Medium 14", TEXT_PRIMARY)
        bx = STAGE_X + 280 + s0 * 780
        bw = max(18.0, sw * 780)
        rounded_rect_path(ctx, bx, sy, bw, 26, 6)
        ctx.set_source_rgba(*scol)
        ctx.fill()
        draw_text(ctx, dur_s, bx + bw + 12, sy + 4, "JetBrains Mono Bold 13", scol)


# =====================================================================
# CHAPTER 10: Capacity Math, Full Blueprint & Golden Rules
# =====================================================================
def draw_ch10(ctx: cairo.Context, cue: str, bt: float, t: float, accent: tuple):
    if cue in ("capacity_math", "storage_bandwidth"):
        is_store = cue == "storage_bandwidth"
        _draw_pill_banner(
            ctx, STAGE_CX, STAGE_Y + 34,
            "Back-of-the-Envelope Storage & Hot Cache Math" if is_store else "Back-of-the-Envelope QPS Capacity Estimation",
            ACCENTS["amber"],
        )
        draw_card(ctx, STAGE_X + 80, STAGE_Y + 135, 1130, 600, radius=18, fill=CARD_BG, stroke=ACCENTS["amber"], glow=ACCENTS["amber"])
        rows = (
            [
                ("Write Ratio", "10% of 200M reqs  =  20,000,000 writes / day", ACCENTS["cyan"]),
                ("Daily Storage", "20M x 2 KB payload  =  40 GB / day", ACCENTS["indigo"]),
                ("Annual Data", "40 GB x 365 days  ~=  14.6 TB / year", ACCENTS["amber"]),
                ("3x Replication", "14.6 TB x 3 copies + indexes  ~=  45 TB raw", ACCENTS["pink"]),
                ("80/20 Hot Cache", "20% daily hot reads  ~=  160 GB Redis RAM", ACCENTS["emerald"]),
            ]
            if is_store
            else [
                ("Daily Active Users", "DAU  =  10,000,000 users", ACCENTS["cyan"]),
                ("Requests / Day", "10M users x 20 actions  =  200,000,000 req / day", ACCENTS["indigo"]),
                ("Seconds / Day", "24 x 3600  =  86,400 sec  (~10^5 quick mental math)", TEXT_SECONDARY),
                ("Average QPS", "200,000,000 / 86,400  ~=  2,315 req / sec", ACCENTS["emerald"]),
                ("Peak QPS (4.5x)", "2,315 x 4.5  ~=  10,400+ Peak API QPS (+ CDN)", ACCENTS["amber"]),
            ]
        )
        for i, (lbl, eq, col) in enumerate(rows):
            a = ease_out_cubic(clamp((bt - i * 0.6) / 0.55))
            ry = STAGE_Y + 190 + i * 102
            draw_card(ctx, STAGE_X + 125, ry, 1040, 82, radius=12, fill=with_alpha(CARD_BG_ALT, a), stroke=with_alpha(col, 0.55 * a), shadow=False)
            draw_text(ctx, lbl, STAGE_X + 155, ry + 41, "Inter Bold 18", with_alpha(col, a), valign="center")
            draw_text(ctx, eq, STAGE_X + 430, ry + 41, "JetBrains Mono Bold 18", with_alpha(TEXT_PRIMARY, a), valign="center")
        return

    # full_blueprint or golden_rules
    _draw_pill_banner(
        ctx, STAGE_CX, STAGE_Y + 34,
        "Five Golden Rules of System Design" if cue == "golden_rules" else "Complete 10,000,000-User Production Blueprint",
        ACCENTS["emerald"] if cue == "golden_rules" else ACCENTS["cyan"],
    )

    dim = 0.25 if cue == "golden_rules" else 1.0
    # Compact full end-to-end architecture
    nodes = [
        (STAGE_X + 135, STAGE_Y + 380, 175, 130, "client", "10M Users", "Global", ACCENTS["cyan"]),
        (STAGE_X + 365, STAGE_Y + 215, 195, 125, "cdn", "CDN + DNS", "Static / Edge", ACCENTS["amber"]),
        (STAGE_X + 365, STAGE_Y + 465, 195, 135, "lb", "Gateway + LB", "Rate Limit/TLS", ACCENTS["cyan"]),
        (STAGE_X + 640, STAGE_Y + 465, 205, 140, "server", "Stateless API", "Auto-Scaled", ACCENTS["indigo"]),
        (STAGE_X + 915, STAGE_Y + 215, 200, 125, "cache", "Redis Cache", "<1ms Reads", ACCENTS["emerald"]),
        (STAGE_X + 915, STAGE_Y + 675, 205, 125, "queue", "Kafka + Workers", "Async + DLQ", ACCENTS["amber"]),
        (STAGE_X + 1150, STAGE_Y + 410, 205, 130, "db", "Sharded DB", "Primary Shards", ACCENTS["indigo"]),
        (STAGE_X + 1150, STAGE_Y + 590, 205, 120, "db", "Read Replicas", "WAL Sync", ACCENTS["cyan"]),
    ]
    conns = [
        (STAGE_X + 225, STAGE_Y + 350, STAGE_X + 265, STAGE_Y + 235, ACCENTS["amber"]),
        (STAGE_X + 225, STAGE_Y + 410, STAGE_X + 265, STAGE_Y + 465, ACCENTS["cyan"]),
        (STAGE_X + 465, STAGE_Y + 465, STAGE_X + 535, STAGE_Y + 465, ACCENTS["cyan"]),
        (STAGE_X + 745, STAGE_Y + 425, STAGE_X + 812, STAGE_Y + 245, ACCENTS["emerald"]),
        (STAGE_X + 745, STAGE_Y + 505, STAGE_X + 810, STAGE_Y + 655, ACCENTS["amber"]),
        (STAGE_X + 745, STAGE_Y + 465, STAGE_X + 1045, STAGE_Y + 410, ACCENTS["indigo"]),
        (STAGE_X + 745, STAGE_Y + 485, STAGE_X + 1045, STAGE_Y + 585, ACCENTS["cyan"]),
        (STAGE_X + 1150, STAGE_Y + 478, STAGE_X + 1150, STAGE_Y + 528, ACCENTS["emerald"]),
    ]
    for x1, y1, x2, y2, col in conns:
        draw_connection(ctx, x1, y1, x2, y2, col, width=2.4, alpha=dim)
        if cue == "full_blueprint":
            draw_packet(ctx, x1, y1, x2, y2, _loop(t, 1.4), col, alpha=dim)

    for nx, ny, nw, nh, kind, title, sub, col in nodes:
        draw_arch_node(ctx, nx, ny, nw, nh, kind, title, sub, col, highlight=(cue == "full_blueprint"), alpha=dim)

    if cue == "golden_rules":
        rules = [
            ("1. Measure Before Optimizing", "Start simple; solve the bottleneck your metrics prove today.", ACCENTS["cyan"]),
            ("2. Eliminate Single Points of Failure", "Redundancy at Load Balancers, App Nodes, Caches & DBs.", ACCENTS["emerald"]),
            ("3. Push Work Outward", "Serve static at CDN, hot reads in Redis, heavy jobs in Queues.", ACCENTS["amber"]),
            ("4. Design for Graceful Degradation", "Circuit breakers, DLQs, and rate limits isolate bad failures.", ACCENTS["indigo"]),
            ("5. Everything Is a Trade-Off", "Balance latency, consistency, complexity, and cost intentionally.", ACCENTS["pink"]),
        ]
        for i, (r_title, r_desc, col) in enumerate(rules):
            a = ease_out_cubic(clamp((bt - i * 0.45) / 0.5))
            ry = STAGE_Y + 135 + i * 122
            draw_card(ctx, STAGE_X + 110, ry, 1070, 98, radius=14, fill=with_alpha(CARD_BG, 0.96 * a), stroke=with_alpha(col, 0.75 * a), glow=with_alpha(col, a))
            draw_text(ctx, r_title, STAGE_X + 145, ry + 20, "Inter Bold 21", with_alpha(col, a))
            draw_text(ctx, r_desc, STAGE_X + 145, ry + 54, "Inter Regular 17", with_alpha(TEXT_PRIMARY, a))


CHAPTER_DRAWERS = {
    1: draw_ch01,
    2: draw_ch02,
    3: draw_ch03,
    4: draw_ch04,
    5: draw_ch05,
    6: draw_ch06,
    7: draw_ch07,
    8: draw_ch08,
    9: draw_ch09,
    10: draw_ch10,
}


def render_frame(
    ctx: cairo.Context,
    timeline: dict,
    chapter: dict,
    t: float,
):
    w = timeline["width"]
    h = timeline["height"]
    total_dur = timeline["total_duration"]
    accent = ACCENTS.get(chapter["accent"], ACCENTS["cyan"])

    # 1. Background
    draw_background(ctx, w, h, accent, t)

    # 2. Top Header Chrome (y=0..82)
    draw_card(ctx, 48, 18, w - 96, 68, radius=14, fill=(13 / 255, 19 / 255, 36 / 255, 0.95), stroke=BORDER_SUBTLE, shadow=False)

    # Chapter Badge
    draw_card(ctx, 64, 30, 128, 44, radius=10, fill=with_alpha(accent, 0.16), stroke=with_alpha(accent, 0.75), shadow=False)
    draw_text(ctx, f"CH {chapter['code']} / 10", 128, 52, "JetBrains Mono Bold 15", accent, align="center", valign="center")

    draw_text(ctx, chapter["title"], 212, 24, "Inter Bold 20", TEXT_PRIMARY)
    draw_text(ctx, chapter["subtitle"], 212, 54, "Inter Regular 13", TEXT_SECONDARY)

    # Live Scale Telemetry Pills on Top Right
    pills = [
        ("USERS", chapter["users_label"], ACCENTS["cyan"]),
        ("THROUGHPUT", chapter["qps_label"], ACCENTS["emerald"]),
        ("LATENCY", chapter["latency_label"], ACCENTS["amber"]),
    ]
    px = w - 64
    for lbl, val, col in reversed(pills):
        pw = 162
        px -= pw
        draw_card(ctx, px, 27, pw, 50, radius=10, fill=CARD_BG_ALT, stroke=with_alpha(col, 0.45), shadow=False)
        draw_text(ctx, lbl, px + pw / 2.0, 35, "JetBrains Mono Bold 10", TEXT_MUTED, align="center")
        draw_text(ctx, val, px + pw / 2.0, 52, "JetBrains Mono Bold 14", col, align="center")
        px -= 12

    # 3. Determine active beat inside chapter
    beats = chapter["beats"]
    active_beat = beats[0]
    for b in beats:
        if t >= b["start"]:
            active_beat = b
    bt = max(0.0, t - active_beat["start"])

    # 4. Draw Main Stage
    draw_card(ctx, STAGE_X, STAGE_Y, STAGE_W, STAGE_H, radius=18, fill=(12 / 255, 17 / 255, 34 / 255, 0.72), stroke=BORDER_SUBTLE, shadow=False)
    ctx.save()
    rounded_rect_path(ctx, STAGE_X, STAGE_Y, STAGE_W, STAGE_H, 18)
    ctx.clip()
    CHAPTER_DRAWERS[chapter["id"]](ctx, active_beat["cue"], bt, t, accent)
    ctx.restore()

    # 5. Right Inspector Panel (x=1368..1872, y=104..928)
    px0, py0, pw0, ph0 = 1368.0, 104.0, 504.0, 824.0
    draw_card(ctx, px0, py0, pw0, ph0, radius=18, fill=(14 / 255, 20 / 255, 40 / 255, 0.92), stroke=BORDER_SUBTLE)

    draw_text(ctx, "KEY INSIGHTS", px0 + 26, py0 + 24, "JetBrains Mono Bold 12", accent)
    draw_text(ctx, active_beat["panel_title"], px0 + 26, py0 + 46, "Inter Bold 22", TEXT_PRIMARY, max_width=pw0 - 52)

    for idx, (k, v) in enumerate(active_beat["panel_items"]):
        a = ease_out_cubic(clamp((bt - idx * 0.14) / 0.4))
        iy = py0 + 102 + idx * 96
        draw_card(
            ctx,
            px0 + 22,
            iy,
            pw0 - 44,
            82,
            radius=12,
            fill=with_alpha(CARD_BG_ALT, a),
            stroke=with_alpha(accent if idx == 0 else BORDER_SUBTLE, a * 0.85),
            shadow=False,
        )
        draw_text(ctx, k.upper(), px0 + 38, iy + 14, "JetBrains Mono Bold 12", with_alpha(accent, a))
        draw_text(ctx, v, px0 + 38, iy + 40, "Inter Medium 16", with_alpha(TEXT_PRIMARY, a), max_width=pw0 - 76)

    # Bottom Stack Evolution Checklist inside Right Panel
    chk_y = py0 + 505
    ctx.set_source_rgba(*BORDER_SUBTLE)
    ctx.set_line_width(1.0)
    ctx.move_to(px0 + 24, chk_y - 12)
    ctx.line_to(px0 + pw0 - 24, chk_y - 12)
    ctx.stroke()
    draw_text(ctx, "ARCHITECTURE EVOLUTION", px0 + 26, chk_y, "JetBrains Mono Bold 12", TEXT_MUTED)
    for ch_num, ch_lbl in EVOLUTION_LAYERS:
        ly = chk_y + 28 + (ch_num - 1) * 27
        done = ch_num < chapter["id"]
        cur = ch_num == chapter["id"]
        dot_c = ACCENTS["emerald"] if done else (accent if cur else (60 / 255, 72 / 255, 100 / 255, 0.7))
        ctx.new_sub_path()
        ctx.arc(px0 + 36, ly + 9, 5.5 if cur else 4.5, 0, 2 * math.pi)
        ctx.set_source_rgba(*dot_c)
        ctx.fill()
        txt_c = TEXT_PRIMARY if cur else (ACCENTS["emerald"] if done else TEXT_MUTED)
        font = "Inter Bold 14" if cur else "Inter Regular 13"
        prefix = "▶ " if cur else ("✓ " if done else "  ")
        draw_text(ctx, f"{prefix}{ch_num:02d}. {ch_lbl}", px0 + 52, ly, font, txt_c)

    # 6. Subtitles / Captions Bar (y=944..1046)
    active_cap = None
    for cap in active_beat["captions"]:
        if cap["start"] <= t <= cap["end"]:
            active_cap = cap["text"]
            break

    if active_cap:
        draw_card(
            ctx,
            240,
            946,
            w - 480,
            90,
            radius=14,
            fill=(7 / 255, 10 / 255, 22 / 255, 0.92),
            stroke=with_alpha(accent, 0.45),
            stroke_width=1.3,
            shadow=True,
        )
        draw_text(
            ctx,
            active_cap,
            w / 2.0,
            991,
            font_desc="Inter Medium 21",
            color=TEXT_PRIMARY,
            max_width=w - 540,
            align="center",
            valign="center",
        )

    # 7. Chapter Intro Sweep Overlay (first ~1.35s of each chapter)
    if t < chapter["intro_end"]:
        local_t = t - chapter["start"]
        dur = chapter["intro_end"] - chapter["start"]
        alpha = ease_out_cubic(min(1.0, local_t / 0.30)) * (1.0 - ease_in_out_cubic(clamp((local_t - (dur - 0.38)) / 0.38)))
        if alpha > 0.01:
            ctx.rectangle(0, 0, w, h)
            ctx.set_source_rgba(7 / 255, 11 / 255, 24 / 255, 0.92 * alpha)
            ctx.fill()
            draw_card(
                ctx, w / 2.0 - 540, h / 2.0 - 195, 1080, 390, radius=24,
                fill=with_alpha(CARD_BG, alpha),
                stroke=with_alpha(accent, 0.8 * alpha),
                stroke_width=2.5,
                glow=with_alpha(accent, alpha),
            )
            draw_text(ctx, f"CHAPTER {chapter['code']}  •  SCALE TARGET: {chapter['users_label']} USERS", w / 2.0, h / 2.0 - 132, "JetBrains Mono Bold 17", with_alpha(accent, alpha), align="center")
            _, title_h = draw_text(ctx, chapter["title"], w / 2.0, h / 2.0 - 74, "Inter Bold 40", with_alpha(TEXT_PRIMARY, alpha), max_width=980, align="center")
            sub_y = h / 2.0 - 74 + title_h + 22
            _, sub_h = draw_text(ctx, chapter["subtitle"], w / 2.0, sub_y, "Inter Regular 21", with_alpha(TEXT_SECONDARY, alpha), max_width=920, align="center")
            draw_text(ctx, f"Throughput: {chapter['qps_label']}   |   Target Latency: {chapter['latency_label']}", w / 2.0, max(h / 2.0 + 108, sub_y + sub_h + 26), "JetBrains Mono SemiBold 16", with_alpha(ACCENTS["emerald"], alpha), align="center")

    # 8. Bottom Timeline Progress Strip (y=1070..1080)
    ctx.rectangle(0, h - 8, w, 8)
    ctx.set_source_rgba(20 / 255, 28 / 255, 52 / 255, 0.9)
    ctx.fill()
    prog_w = w * clamp(t / max(0.01, total_dur))
    ctx.rectangle(0, h - 8, prog_w, 8)
    ctx.set_source_rgba(*accent)
    ctx.fill()

    for ch in timeline["chapters"][1:]:
        tx = w * (ch["start"] / max(0.01, total_dur))
        ctx.rectangle(tx - 1, h - 10, 2, 10)
        ctx.set_source_rgba(1, 1, 1, 0.45)
        ctx.fill()
