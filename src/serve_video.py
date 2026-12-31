#!/usr/bin/python3
"""Lightweight threaded HTTP server with byte-range (206) support for streaming
and downloading the System Design 1080p MP4 video and interactive chapter player.
"""

import html
import http.server
import json
import os
import re
import socketserver
from pathlib import Path

BASE_DIR = Path("/home/antigravity/system_design_video")
MP4_PATH = BASE_DIR / "system_design_1_to_10M_users.mp4"
SRT_PATH = BASE_DIR / "system_design_1_to_10M_users.srt"
TIMELINE_PATH = BASE_DIR / "timeline.json"
PORT = 8765


def build_vtt() -> bytes:
    if not SRT_PATH.exists():
        return b"WEBVTT\n\n"
    srt_text = SRT_PATH.read_text()
    vtt_text = "WEBVTT\n\n" + re.sub(r"(\d{2}:\d{2}:\d{2}),(\d{3})", r"\1.\2", srt_text)
    return vtt_text.encode("utf-8")


def build_html() -> bytes:
    timeline = json.loads(TIMELINE_PATH.read_text())
    chapters_json = json.dumps([
        {
            "code": ch["code"],
            "title": ch["title"],
            "subtitle": ch["subtitle"],
            "start": ch["start"],
            "end": ch["end"],
            "users": ch["users_label"],
            "qps": ch["qps_label"],
            "latency": ch["latency_label"],
        }
        for ch in timeline["chapters"]
    ])

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>System Design: Scaling a Web App from 1 to 10M Users</title>
  <style>
    :root {{
      --bg: #090d1a;
      --card: #11182c;
      --card-2: #17213b;
      --border: #253459;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --cyan: #38bdf8;
      --emerald: #34d399;
      --amber: #fbbf24;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at 25% 15%, #16203d 0%, var(--bg) 68%);
      color: var(--text);
      min-height: 100vh;
      padding: 20px;
    }}
    .wrap {{
      max-width: 1280px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: minmax(0, 1fr) 360px;
      gap: 20px;
      align-items: start;
    }}
    @media (max-width: 980px) {{
      .wrap {{ grid-template-columns: 1fr; }}
    }}
    .panel {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
    }}
    .video-box {{
      position: relative;
      background: #000;
      aspect-ratio: 16 / 9;
      width: 100%;
    }}
    video {{
      width: 100%;
      height: 100%;
      display: block;
      outline: none;
    }}
    .meta {{
      padding: 18px 22px;
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      align-items: center;
      justify-content: space-between;
      border-top: 1px solid var(--border);
    }}
    h1 {{
      margin: 0 0 6px;
      font-size: 20px;
      line-height: 1.3;
    }}
    .sub {{
      color: var(--muted);
      font-size: 13px;
    }}
    .actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--card-2);
      color: var(--text);
      transition: transform 0.12s ease, border-color 0.15s ease;
    }}
    .btn:hover {{
      transform: translateY(-1px);
      border-color: var(--cyan);
    }}
    .btn-primary {{
      background: linear-gradient(135deg, #0284c7, #2563eb);
      border-color: #38bdf8;
      color: #fff;
    }}
    .chapters-head {{
      padding: 16px 18px;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .chapters-head h2 {{
      margin: 0;
      font-size: 15px;
      letter-spacing: 0.02em;
    }}
    .badge {{
      font-size: 11px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      color: var(--cyan);
      background: rgba(56, 189, 248, 0.12);
      border: 1px solid rgba(56, 189, 248, 0.35);
      padding: 3px 8px;
      border-radius: 999px;
    }}
    .chap-list {{
      max-height: 620px;
      overflow-y: auto;
      padding: 10px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .chap {{
      text-align: left;
      width: 100%;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 10px;
      padding: 10px 12px;
      color: var(--text);
      cursor: pointer;
      transition: background 0.15s ease, border-color 0.15s ease;
    }}
    .chap:hover {{
      background: var(--card-2);
      border-color: var(--border);
    }}
    .chap.active {{
      background: rgba(56, 189, 248, 0.12);
      border-color: rgba(56, 189, 248, 0.65);
    }}
    .chap-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      color: var(--cyan);
      margin-bottom: 3px;
    }}
    .chap-title {{
      font-size: 13.5px;
      font-weight: 600;
      margin-bottom: 2px;
    }}
    .chap-meta {{
      font-size: 11.5px;
      color: var(--muted);
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="panel">
      <div class="video-box">
        <video id="player" controls preload="metadata" playsinline>
          <source src="/system_design_1_to_10M_users.mp4" type="video/mp4" />
          <track kind="subtitles" src="/captions.vtt" srclang="en" label="English" default />
        </video>
      </div>
      <div class="meta">
        <div>
          <h1>System Design: Scaling a Web App from 1 to 10M Users</h1>
          <div class="sub">1920x1080 H.264 &bull; 10m 29s &bull; 10 Chapters &bull; Neural Voiceover &amp; Captions</div>
        </div>
        <div class="actions">
          <a class="btn btn-primary" href="/system_design_1_to_10M_users.mp4?download=1" download="system_design_1_to_10M_users.mp4" target="_blank" rel="noopener">
            Download MP4 (85 MB)
          </a>
          <a class="btn" href="/system_design_1_to_10M_users.srt?download=1" download="system_design_1_to_10M_users.srt" target="_blank" rel="noopener">
            Download SRT
          </a>
        </div>
      </div>
    </div>

    <div class="panel">
      <div class="chapters-head">
        <h2>Chapters</h2>
        <span class="badge">10:29 TOTAL</span>
      </div>
      <div class="chap-list" id="chapList"></div>
    </div>
  </div>

  <script>
    const chapters = {chapters_json};
    const player = document.getElementById('player');
    const list = document.getElementById('chapList');

    function fmt(sec) {{
      const m = Math.floor(sec / 60);
      const s = Math.floor(sec % 60);
      return String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0');
    }}

    chapters.forEach((ch, idx) => {{
      const btn = document.createElement('button');
      btn.className = 'chap' + (idx === 0 ? ' active' : '');
      btn.dataset.idx = idx;
      btn.innerHTML = `
        <div class="chap-top">
          <span>CH ${{ch.code}} &bull; ${{ch.users}}</span>
          <span>${{fmt(ch.start)}}</span>
        </div>
        <div class="chap-title">${{ch.title}}</div>
        <div class="chap-meta">${{ch.qps}} &bull; ${{ch.latency}}</div>
      `;
      btn.addEventListener('click', () => {{
        player.currentTime = ch.start + 0.05;
        player.play().catch(() => {{}});
      }});
      list.appendChild(btn);
    }});

    player.addEventListener('timeupdate', () => {{
      const t = player.currentTime;
      let activeIdx = 0;
      for (let i = 0; i < chapters.length; i++) {{
        if (t >= chapters[i].start) activeIdx = i;
      }}
      document.querySelectorAll('.chap').forEach((el, i) => {{
        el.classList.toggle('active', i === activeIdx);
      }});
    }});
  </script>
</body>
</html>"""
    return page.encode("utf-8")


class VideoRangeHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        pass

    def _serve_file_range(self, path: Path, content_type: str, head_only: bool = False, attachment: bool = False):
        if not path.exists():
            self.send_error(404, "File not found")
            return
        size = path.stat().st_size
        range_hdr = self.headers.get("Range")
        start = 0
        end = size - 1
        status = 200

        if range_hdr:
            m = re.match(r"bytes=(\d*)-(\d*)", range_hdr.strip())
            if m:
                s_str, e_str = m.groups()
                if s_str:
                    start = int(s_str)
                    end = int(e_str) if e_str else size - 1
                elif e_str:
                    suffix = int(e_str)
                    start = max(0, size - suffix)
                    end = size - 1
                end = min(end, size - 1)
                if start >= size or start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                status = 206

        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-cache")
        if attachment:
            self.send_header("Content-Disposition", f'attachment; filename="{path.name}"')
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()

        if head_only:
            return

        with path.open("rb") as f:
            f.seek(start)
            remaining = length
            chunk_size = 256 * 1024
            while remaining > 0:
                chunk = f.read(min(chunk_size, remaining))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except BrokenPipeError:
                    break
                remaining -= len(chunk)

    def _serve_bytes(self, data: bytes, content_type: str, head_only: bool = False):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if not head_only:
            self.wfile.write(data)

    def _dispatch(self, head_only: bool = False):
        path_only, _, query = self.path.partition("?")
        attachment = "download=1" in query
        if path_only in ("/", "/index.html"):
            self._serve_bytes(build_html(), "text/html; charset=utf-8", head_only=head_only)
        elif path_only == "/system_design_1_to_10M_users.mp4":
            self._serve_file_range(MP4_PATH, "video/mp4", head_only=head_only, attachment=attachment)
        elif path_only == "/system_design_1_to_10M_users.srt":
            self._serve_file_range(SRT_PATH, "application/x-subrip; charset=utf-8", head_only=head_only, attachment=attachment)
        elif path_only == "/captions.vtt":
            self._serve_bytes(build_vtt(), "text/vtt; charset=utf-8", head_only=head_only)
        else:
            self.send_error(404, "Not found")

    def do_HEAD(self):
        self._dispatch(head_only=True)

    def do_GET(self):
        self._dispatch(head_only=False)


class ReusableThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    srv = ReusableThreadingServer(("0.0.0.0", PORT), VideoRangeHandler)
    print(f"Serving System Design video player on port {PORT}", flush=True)
    srv.serve_forever()
