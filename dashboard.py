#!/usr/bin/env python3
"""step-on dashboard — read ~/.step-on/ and emit a single self-contained HTML file.

Renders one plain-language 进展卡 per project (mirrors `show update`): header +
本周过关 + 下一步 + 剩余天数. No phase/loop/iter IDs, no evidence paths.

Run: python3 dashboard.py
Output: ~/.step-on/dashboard.html
"""

from __future__ import annotations

import datetime as dt
import html
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    sys.stderr.write("pyyaml missing. install with: pip install --user pyyaml\n")
    sys.exit(1)

ROOT = Path.home() / ".step-on"
OUT = ROOT / "dashboard.html"

FM_RE = re.compile(r"^---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
LOG_ENTRY_RE = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s*[—\-–]\s*(.+?)$", re.MULTILINE)
LOG_TYPE_RE = re.compile(r"^(adjust|loop-iter|milestone|milestone-pass|note|check-in)\b", re.IGNORECASE)
ITER_HEADER_RE = re.compile(
    r"loop-iter\s+#(\d+)\s*\(phase\s*(\d+)\)\s*[—\-–]\s*([a-zA-Z-]+)",
    re.IGNORECASE,
)
OPEN_ITER_STATES = {"issued", "partial", "resumed", "awaiting-verify"}

STATUS_ORDER = {"active": 0, "paused": 1, "completed": 2, "abandoned": 3}

# Jargon patterns to strip from extracted narrative lines
JARGON_PATTERNS = [
    re.compile(r"\bloop(-iter)?\s*#\d+\b", re.IGNORECASE),
    re.compile(r"\bphase\s*\d+\b", re.IGNORECASE),
    re.compile(r"\bPhase-?\d+\b"),
    re.compile(r"\bP\d+\b"),
    re.compile(r"\biter\s*#?\d+\b", re.IGNORECASE),
    re.compile(r"\bmilestone(-pass)?\s*M?\d+\b", re.IGNORECASE),
    re.compile(r"\bM\d+\b"),
]


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    m = FM_RE.match(text)
    if not m:
        return {}, text
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        fm = {}
    return fm, m.group(2)


def parse_log(log_text: str) -> list[dict[str, Any]]:
    matches = list(LOG_ENTRY_RE.finditer(log_text))
    entries: list[dict[str, Any]] = []
    for i, m in enumerate(matches):
        date = m.group(1)
        header = m.group(2).strip()
        t_match = LOG_TYPE_RE.match(header)
        entry_type = t_match.group(1).lower() if t_match else "other"
        if entry_type == "milestone-pass":
            entry_type = "milestone"
        end = matches[i + 1].start() if i + 1 < len(matches) else len(log_text)
        body = log_text[m.end():end].strip()
        entries.append({"date": date, "header": header, "type": entry_type, "body": body})
    return entries


def load_project(slug: str) -> dict[str, Any]:
    d = ROOT / slug
    profile_text = (d / "profile.md").read_text(encoding="utf-8") if (d / "profile.md").exists() else ""
    log_text = (d / "log.md").read_text(encoding="utf-8") if (d / "log.md").exists() else ""
    fm, _ = parse_frontmatter(profile_text)
    entries = parse_log(log_text)
    return {"slug": slug, "fm": fm, "entries": entries}


def parse_date(s: Any) -> dt.date | None:
    if not s:
        return None
    try:
        return dt.date.fromisoformat(str(s))
    except ValueError:
        return None


def strip_jargon(s: str) -> str:
    for pat in JARGON_PATTERNS:
        s = pat.sub("", s)
    return re.sub(r"\s+", " ", s).strip(" ,.-—·")


def clean_narrative_line(raw: str) -> str:
    s = raw.strip().lstrip("-·•").strip()
    low = s.lower()
    for prefix in ("verdict:", "verdict：", "裁定:", "裁定：",
                   "note:", "备注:", "备注：", "verdict -"):
        if low.startswith(prefix):
            s = s[len(prefix):].strip()
            break
    return strip_jargon(s)


def extract_pass_narrative(entry: dict[str, Any]) -> str:
    """Pick a readable one-line narrative from a closed-loop / milestone body."""
    body = entry["body"]
    candidates: list[str] = []
    verdict: str | None = None
    for raw in body.splitlines():
        s = raw.strip().lstrip("-·•").strip()
        if not s:
            continue
        low = s.lower()
        # skip evidence / file-path / submission-form lines
        if low.startswith(("evidence:", "证据:", "证据：", "submission:",
                           "action:", "动作:", "动作：", "action：",
                           "commit ", "仓库:", "仓库：", "链接:", "链接：")):
            continue
        if re.match(r"^[\w./\-]+\.(jpg|jpeg|png|mp4|md|py|html)\b", s, re.IGNORECASE):
            continue
        if s.startswith(("http://", "https://", "file://", "./", "/")):
            continue
        if low.startswith(("verdict:", "verdict：", "裁定:", "裁定：")):
            verdict = clean_narrative_line(s)
            continue
        cleaned = clean_narrative_line(s)
        if cleaned and len(cleaned) >= 6:
            candidates.append(cleaned)
    chosen = verdict or (candidates[0] if candidates else "")
    if len(chosen) > 80:
        chosen = chosen[:77].rstrip("，。,.—·") + "…"
    return chosen


def extract_issued_action(entry: dict[str, Any]) -> str:
    body = entry["body"]
    for raw in body.splitlines():
        s = raw.strip().lstrip("-·•").strip()
        if not s:
            continue
        low = s.lower()
        for prefix in ("action:", "action：", "动作:", "动作：", "下一步:", "下一步："):
            if low.startswith(prefix):
                s = s[len(prefix):].strip()
                return strip_jargon(s)[:160]
        # fallback: first non-meta line
        if not low.startswith(("submission:", "deadline:", "evidence:", "证据:", "证据：")):
            return strip_jargon(s)[:160]
    return ""


def last_week_passes(entries: list[dict[str, Any]], today: dt.date) -> list[dict[str, Any]]:
    cutoff = today - dt.timedelta(days=7)
    out: list[dict[str, Any]] = []
    for e in entries:
        d = parse_date(e["date"])
        if not d or d < cutoff:
            continue
        if e["type"] == "milestone":
            out.append(e)
            continue
        if e["type"] == "loop-iter":
            m = ITER_HEADER_RE.search(e["header"])
            if m and m.group(3).lower() == "pass":
                out.append(e)
    return out


def latest_open_action(entries: list[dict[str, Any]]) -> str:
    """Action text of the most recently open loop-iter, or ''."""
    per_iter: dict[tuple[int, int], dict[str, Any]] = {}
    for idx, e in enumerate(entries):
        if e["type"] != "loop-iter":
            continue
        m = ITER_HEADER_RE.search(e["header"])
        if not m:
            continue
        phase_n, iter_n, state = int(m.group(2)), int(m.group(1)), m.group(3).lower()
        slot = per_iter.setdefault((phase_n, iter_n), {"issued": None, "latest": None})
        slot["latest"] = (idx, e, state)
        if state in ("issued", "resumed"):
            slot["issued"] = (idx, e, state)
    open_iters = [(k, s) for k, s in per_iter.items()
                  if s["latest"] and s["latest"][2] in OPEN_ITER_STATES]
    if not open_iters:
        return ""
    open_iters.sort(key=lambda kv: (kv[1]["latest"][1]["date"], kv[1]["latest"][0]), reverse=True)
    _, slot = open_iters[0]
    source = slot["issued"][1] if slot["issued"] else slot["latest"][1]
    return extract_issued_action(source)


def weeks_since(created: dt.date | None, today: dt.date) -> int:
    if not created:
        return 1
    return max(1, (today - created).days // 7 + 1)


def goal_plain(goal_b: str) -> str:
    """Keep goal_b as-is but trim parenthetical档次/level qualifiers for shareability."""
    s = strip_jargon(goal_b)
    return s


CSS = """
:root {
  --bg: #0f1114;
  --card: #1a1d22;
  --card-2: #232830;
  --line: #2d333c;
  --ink: #eef1f4;
  --ink-dim: #a8b0ba;
  --ink-faint: #6b7380;
  --accent: #f59e0b;
  --good: #34d399;
  --warn: #fbbf24;
  --muted: #6b7280;
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: var(--bg); color: var(--ink);
  font: 15px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", Roboto, sans-serif; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 36px 24px 80px; }

header.top { display: flex; align-items: baseline; justify-content: space-between;
  margin-bottom: 28px; padding-bottom: 14px; border-bottom: 1px solid var(--line); }
header.top h1 { margin: 0; font-size: 18px; font-weight: 600; letter-spacing: 0.3px; }
header.top .date { color: var(--ink-faint); font-size: 12.5px;
  font-family: ui-monospace, "SF Mono", Consolas, monospace; }

.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(440px, 1fr)); gap: 22px; }

.card { background: var(--card); border: 1px solid var(--line); border-radius: 14px;
  padding: 22px 24px; display: flex; flex-direction: column; gap: 16px; }

.card .head { display: flex; align-items: flex-start; justify-content: space-between; gap: 14px; }
.card .title { min-width: 0; flex: 1; }
.card .title .goal { font-size: 17px; font-weight: 600; line-height: 1.35; color: var(--ink); }
.card .title .meta { margin-top: 6px; color: var(--ink-dim); font-size: 12.5px; }
.card .title .meta .dot { color: var(--ink-faint); margin: 0 6px; }
.badge { display: inline-flex; align-items: center; font-size: 10.5px; padding: 2px 8px;
  border-radius: 999px; border: 1px solid var(--line); color: var(--ink-faint);
  text-transform: uppercase; letter-spacing: 0.6px; font-weight: 500; flex-shrink: 0; }
.badge.active { color: var(--good); border-color: rgba(52,211,153,0.35); background: rgba(52,211,153,0.08); }
.badge.paused { color: var(--warn); border-color: rgba(251,191,36,0.35); background: rgba(251,191,36,0.08); }
.badge.completed { color: var(--accent); border-color: rgba(245,158,11,0.35); background: rgba(245,158,11,0.1); }
.badge.abandoned { color: var(--muted); }

.section { display: flex; flex-direction: column; gap: 6px; }
.section .lbl { color: var(--ink-faint); font-size: 11px; text-transform: uppercase;
  letter-spacing: 0.9px; font-weight: 600; }
.section .body { color: var(--ink-dim); font-size: 14px; line-height: 1.6; }
.section .body ul { margin: 0; padding-left: 18px; }
.section .body li { margin: 3px 0; color: var(--ink); }
.section .body li + li { margin-top: 4px; }
.section.next .body { color: var(--ink); background: rgba(245,158,11,0.08);
  border-left: 3px solid var(--accent); padding: 10px 14px; border-radius: 0 8px 8px 0; }
.section .empty { color: var(--ink-faint); font-style: normal; }

.foot { display: flex; align-items: baseline; justify-content: space-between;
  margin-top: auto; padding-top: 12px; border-top: 1px dashed var(--line);
  font-variant-numeric: tabular-nums; }
.foot .remain { font-size: 14px; color: var(--ink); }
.foot .remain .n { font-size: 20px; font-weight: 600; }
.foot .remain .n.urgent { color: #f87171; }
.foot .remain .n.soon { color: var(--warn); }
.foot .deadline { color: var(--ink-faint); font-size: 12px;
  font-family: ui-monospace, "SF Mono", Consolas, monospace; }

.empty-state { color: var(--ink-faint); text-align: center; padding: 60px 20px; font-size: 14px; }

footer.bot { margin-top: 56px; color: var(--ink-faint); font-size: 11.5px; text-align: center; }
"""


def h(s: Any) -> str:
    return html.escape("" if s is None else str(s))


def render_card(p: dict[str, Any], today: dt.date) -> str:
    fm = p["fm"]
    status = str(fm.get("status", "active")).lower()
    goal = goal_plain(str(fm.get("goal_b", p["slug"])))
    created = parse_date(fm.get("created"))
    deadline = parse_date(fm.get("deadline"))
    entries = p["entries"]

    wk = weeks_since(created, today)
    meta_parts = [f"第 {wk} 周"]
    if fm.get("slug"):
        meta_parts.append(h(str(fm["slug"])))

    passes = last_week_passes(entries, today)
    if passes:
        bullets = []
        for e in passes[-4:]:  # last 4 from the last week
            narr = extract_pass_narrative(e)
            if narr:
                bullets.append(f"<li>{h(narr)}</li>")
        if bullets:
            passes_html = f'<ul>{"".join(bullets)}</ul>'
        else:
            passes_html = '<div class="empty">本周在推进中，暂无可汇报成果。</div>'
    else:
        # look for the latest issued action as "what's being worked on"
        issued_recent = ""
        cutoff = today - dt.timedelta(days=7)
        for e in entries:
            d = parse_date(e["date"])
            if d and d >= cutoff and e["type"] == "loop-iter":
                m = ITER_HEADER_RE.search(e["header"])
                if m and m.group(3).lower() in ("issued", "partial"):
                    issued_recent = extract_issued_action(e)
        if issued_recent:
            passes_html = f'<div class="empty">本周没过关，但在推进：{h(issued_recent[:80])}</div>'
        else:
            passes_html = '<div class="empty">本周没有新进展。</div>'

    next_action = latest_open_action(entries)
    if next_action:
        next_html = f'<div class="body">{h(next_action)}</div>'
    else:
        next_html = '<div class="body empty">暂未安排下一步。</div>'

    if deadline:
        days_left = (deadline - today).days
        if days_left < 0:
            klass, remain_n = "urgent", f"逾期 {-days_left}"
        elif days_left <= 7:
            klass, remain_n = "urgent", str(days_left)
        elif days_left <= 30:
            klass, remain_n = "soon", str(days_left)
        else:
            klass, remain_n = "", str(days_left)
        foot_html = (
            f'<div class="foot">'
            f'<div class="remain">剩余 <span class="n {klass}">{h(remain_n)}</span> 天</div>'
            f'<div class="deadline">截止 {h(deadline.isoformat())}</div>'
            f'</div>'
        )
    else:
        foot_html = ""

    return f'''<article class="card">
  <div class="head">
    <div class="title">
      <div class="goal">{h(goal)}</div>
      <div class="meta">{" · ".join(meta_parts)}</div>
    </div>
    <span class="badge {h(status)}">{h(status)}</span>
  </div>
  <div class="section">
    <div class="lbl">本周过关</div>
    <div class="body">{passes_html}</div>
  </div>
  <div class="section next">
    <div class="lbl">下一步</div>
    {next_html}
  </div>
  {foot_html}
</article>'''


def render(projects: list[dict[str, Any]]) -> str:
    today = dt.date.today()
    projects = sorted(
        projects,
        key=lambda p: (
            STATUS_ORDER.get(str(p["fm"].get("status", "active")).lower(), 9),
            parse_date(p["fm"].get("deadline")) or dt.date(9999, 1, 1),
        ),
    )
    cards_html = "\n".join(render_card(p, today) for p in projects) \
        or '<div class="empty-state">还没有项目。</div>'
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>step-on · 进展</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <h1>step-on · 进展</h1>
    <div class="date">{h(today.isoformat())}</div>
  </header>
  <section class="grid">
{cards_html}
  </section>
  <footer class="bot">generated {h(dt.datetime.now().isoformat(timespec='seconds'))} · ~/.step-on/dashboard.html</footer>
</div>
</body>
</html>
"""


def main() -> int:
    if not ROOT.exists():
        sys.stderr.write(f"No step-on data at {ROOT}\n")
        return 1
    projects = [load_project(d.name) for d in sorted(ROOT.iterdir()) if d.is_dir()]
    OUT.write_text(render(projects), encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"open: file://{OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
