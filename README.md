# System Design: Scaling a Web App from 1 to 10 Million Users

An animated **10m 29s** System Design explainer video with neural narration, synced subtitles, live packet/traffic simulations, and back-of-the-envelope capacity math.

## Direct Downloads

- **1080p Full HD MP4 (85 MB):** [`system_design_1_to_10M_users.mp4`](https://github.com/Proactive-Coder/system-design-explainer-video/raw/add-system-design-video/system_design_1_to_10M_users.mp4) *(if 1080p asset is present on branch)*
- **720p Compact MP4 (7.2 MB):** [`system_design_1_to_10M_users_720p.mp4`](https://github.com/Proactive-Coder/system-design-explainer-video/raw/add-system-design-video/system_design_1_to_10M_users_720p.mp4)
- **Subtitles (.srt):** [`system_design_1_to_10M_users.srt`](https://github.com/Proactive-Coder/system-design-explainer-video/raw/add-system-design-video/system_design_1_to_10M_users.srt)

## Chapters (`10:29`)

| Time | Chapter | Topics Covered | Scale |
|---|---|---|---|
| `00:00` | **01. The Single-Server Starting Point** | DNS A-record lookup, HTTP lifecycle, single-box SPOF | `1 - 100` |
| `01:04` | **02. Separating Tiers & Scaling Basics** | Web vs DB separation, vertical vs horizontal, SQL vs NoSQL | `1,000` |
| `02:09` | **03. Load Balancing & Stateless Tiers** | L7 routing, health probes, failover, shared Redis sessions | `10,000` |
| `03:12` | **04. Database Replication** | Primary-Replica WAL sync, read/write split, replication lag | `50,000` |
| `04:21` | **05. In-Memory Caching** | Redis Cache-Aside, TTL/LRU eviction, stampede & penetration | `250,000` |
| `05:32` | **06. CDN & Global Edge Delivery** | Anycast DNS, Edge PoPs, `Cache-Control` & content hashing | `1,000,000` |
| `06:24` | **07. Async Queues & Workers** | Kafka/SQS decoupling, load leveling, retries & DLQ | `2,500,000` |
| `07:17` | **08. Database Sharding & Partitioning** | Range vs hash sharding, consistent hashing ring, trade-offs | `5,000,000` |
| `08:25` | **09. Protection, Services & Observability** | Token bucket rate limit, circuit breakers, metrics/logs/traces | `10,000,000` |
| `09:19` | **10. Capacity Math & Golden Rules** | QPS/storage math, full 10M blueprint, 5 Golden Rules | `10,000,000+` |

## Reproducible Pipeline (`src/`)

- `src/script_data.py` — 10-chapter / 37-beat narration script and visual timeline cues
- `src/build_audio.py` — Neural TTS synthesis (`edge-tts`), caption alignment, and audio mix
- `src/gfx_lib.py` — Cairo + PangoCairo vector components and Bezier packet animations
- `src/scenes.py` — Per-chapter animated architecture diagrams and subtitle/header composer
- `src/render_video.py` — Parallel 24fps MP4 renderer, chapter marker muxer, and `.srt` exporter
