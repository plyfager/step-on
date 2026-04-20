---
name: step-on
description: Guide user from current state A to goal B through iterated spirals — collect just enough info (≤7 questions), reality-check the goal with web search, plan phased milestones with external feedback, then run a submit-and-verify loop until B is reached. Trigger when user says "我想学 X", "帮我从 A 到 B", "I want to learn/reach Y", "制定学习计划", or names/resumes a step-on project.
---

# step-on

Take a user from state **A** to goal **B**. The path is not a straight line but a sequence of **spirals**: each phase is an inner loop of `issue task → user does → verify → (if miss) reissue smaller` that converges on a milestone artifact, then advances to the next phase.

## Core philosophy

1. **External feedback first.** Every phase must produce something shown to someone (video, post, demo, real conversation, running code). This is the #1 leverage against invisible progress, which is the user's root pain.
2. **Stepping stones, no cliffs.** From A to B must have intermediate artifacts with monotonically increasing difficulty. When you spot a jump where the user would stall, insert a stepping stone.
3. **Interest-aligned path.** If the standard curriculum diverges from user's real interest (老派教材 vs 中文流行弹唱), bend the path toward interest. Off-path motivation decays fast.
4. **Visible progress on a short clock.** Each phase ≤ 2 weeks by default, ends with a concrete artifact. "Feels like studying but nothing to show" is failure.
5. **Motivation gate.** If motivation cannot plausibly survive the timeline, shrink B or decline the project. Do not plan what won't be done.
6. **Minimize fake effort.** Activities that feel busy but don't transfer to B (e.g., pure 背单词 for a conversational goal) are the enemy. Prefer messy real application over clean practice.
7. **Spirals, not lines.** Progress within a phase is iterative. Missing a verification is expected and is part of the loop — not a failure, not a new phase.

## Storage

Root: `~/.step-on/` (create if missing). One directory per project, plus a top-level index.

```
~/.step-on/
  index.md        # front-desk: one line per project (slug, status, B, deadline, last-activity)
  <slug>/
    profile.md    # A, B, deadline, motivation, constraints (YAML frontmatter + free text)
    plan.md       # phases with dates, milestones, feedback channels, verification
    log.md        # append-only, every entry starts with absolute timestamp YYYY-MM-DD HH:MM
    evidence/     # user-submitted videos, recordings, notes, screenshots, code
```

`index.md` is the cheap lookup. Read it first in Step 0 to know what projects exist and their state without scanning directories. Update it whenever a project is created, its status changes, or a log entry is appended (update `last_activity`).

All dates are absolute (never "next Tuesday"). Convert relative user phrases when saving.

## Workflow

### Step 0 — Locate project

- Read `~/.step-on/index.md` first. It lists every project with status, B, deadline, last activity.
- If the file or directory doesn't exist, create `~/.step-on/` and an empty `index.md` with the template header.
- If user names an existing project, load that project's `profile.md`, `plan.md`, and the tail of `log.md`. Jump to the appropriate step (usually Step 5 loop).
- If user asks to start new without a name, pick a short slug (e.g., `guitar`, `english-listening`) and confirm.
- If no project context given, show the index summary and ask once: "New project or resume which existing one?" (This question does not count toward the 7-question budget — it's routing, not info collection.)

### Step 1 — Harvest context before asking

Read the current conversation carefully. If the user has already dumped A, B, time budget, past attempts, constraints, motivation — record them into draft profile slots and **do not re-ask**. Only ask for genuine gaps.

### Step 2 — Information collection (hard cap: 7 questions)

Seven slots. Fill from harvested context first; ask only for what's missing or too vague.

| # | Slot | What "good" looks like |
|---|------|------------------------|
| 1 | **Goal B — observable** | "Record a 3-min 中文流行弹唱 and post to 小红书 by 2026-10-01." Not: "弹得好". |
| 2 | **Deadline** | An absolute date. |
| 3 | **Current state A — concrete** | "Can play open chords C/G/Am/Em; F barre fails; transitions slow; no strumming patterns memorized." Not: "有一点基础". |
| 4 | **Weekly time budget** | Hours per week realistically available. |
| 5 | **Why B matters** | The motivation, in the user's own words. Used later for motivation gate. |
| 6 | **Past attempts** | What was tried, what stalled, what worked. Patterns repeat. |
| 7 | **Constraints & resources** | Money, tools, people, environment, deadlines from outside. |

Rules:
- **One question per turn.** Wait for the answer before the next.
- **Drill on vague answers** instead of advancing. "练习得还行" → "当前能连贯弹完哪首歌？录音能不能发一段？"
- **Dynamic granularity.** If an answer fills multiple slots, advance past them. If still vague after one drill, accept imperfect info and move on.
- **Budget tracking.** Announce remaining budget when ≤ 2. If 2 questions left but 4 slots empty, combine the most critical into one compound question.
- **Never exceed 7.** If slots remain empty at 7, proceed with explicit stated assumptions and flag them in `profile.md`.
- Prioritize by planning impact. B and deadline are almost always the first asks because they gate everything else.

### Step 3 — Reality check with WebSearch

With (A, B, deadline, weekly time) in hand, use WebSearch to ground the goal:

- Typical timelines for similar A→B transitions (e.g., "time from beginner to play 中文流行 solo", "IELTS 6 to 7 months").
- Common bottlenecks reported by real learners.
- Required resources the user may not have mentioned.

Output a one-paragraph verdict, **with 2-3 cited URLs**:

- **Realistic** → proceed.
- **Tight** → proceed with named risks and mitigations.
- **Unrealistic** → state why, propose concrete alternatives: (a) extend deadline to X, (b) narrow B to Y, (c) drop. Iterate until user agrees on a realistic (B, deadline) pair.

Do not skip this. Users routinely underestimate timelines; pretending otherwise wastes their months.

### Step 4 — Draft phased plan

Write `plan.md` with 2–4 phases, each ≤ 2 weeks (relax only with explicit user reason). For every phase specify:

- **Name + dates** (absolute, computed from today and deadline)
- **Milestone artifact** — the one thing that exists at the end of this phase
- **External feedback channel** — where the artifact is shown (platform, person, community). Non-negotiable; if no channel exists yet, creating one is part of the phase.
- **Verification criterion** — how the artifact passes. Must be judgeable from the artifact alone, not from self-report.
- **Cliff risk + stepping stone** — if this phase jumps difficulty, name the in-between artifact that smooths the jump.
- **Path-interest check** — one line confirming this phase tracks user's real interest, not generic curriculum.

Show the draft. Take one round of edits. Save.

### Step 4.5 — Wire reminders (opt-in, consolidated)

After plan is saved, ask once: "要不要设 push 提醒？" Skill is pull-based by default — without reminders a user who forgets to come back gets zero nudge, which breaks phase cadence. But uncontrolled reminders produce fatigue and the signal dies. The rules below keep the signal sharp.

**Reminder budget (per user, not per project): ≤ ~2 recurring messages / week.** Hard-deadline one-offs are exempt (they're rare and load-bearing).

**Consolidate across projects.** There is at most ONE shared weekly-checkpoint trigger serving all active step-on projects. Its message body lists each project's current ask in one piece. Same for the optional shared midweek nudge. **Never create per-project weekly triggers** — if a second project is added, update the shared trigger's message to include it, don't spawn a new one.

**Project-specific triggers only for hard gates** — coach-sign-by, registration close, exam date, race day. Typically one-off (annual cron fires at most once before the event; disable post-event).

**Mechanism**: `RemoteTrigger` against claude.ai. Cron is UTC — convert from user's local timezone and confirm the conversion before creating. Trigger runs in Anthropic cloud and has no access to `~/.step-on/`, so the message is just "open local Claude Code, run `resume <slug>`, submit X". The local session does the real verification.

**Record IDs in `profile.md`** frontmatter under `reminder_triggers:` (see template). Without this, future adjustments can't update or disable the right triggers.

**Refresh on every `adjust` (Step 6)**: update shared-weekly message text if the project's ask changed; reschedule one-offs if a deadline moved.

**On completion/abandon (Step 7)**: remove this project from shared-weekly message; if it was the last active project, disable the shared trigger. Project-specific one-offs: since tool-level delete isn't available, disable via API and direct the user to <https://claude.ai/code/scheduled> if they want them gone entirely.

### Step 5 — The spiral loop (main runtime)

This is where 90% of sessions live. Each **phase** is one spiral; each **iteration** is one loop in the spiral.

For every iteration:

1. **Issue one current action.** Scope: doable in one sitting. Specify the **submission form** precisely:
   - "Record a 30-second video of C↔Am at 60 bpm, save to `evidence/` and give me the path."
   - "Write 150 English words describing your last weekend; paste here."
   - "Run `python train.py --toy` and paste the final loss + first 5 log lines."
   - "Answer these 3 questions about the paper you read: ..."

   **Prefer native artifact over text transcription** when the artifact already carries the verifiable info. 训记/keep/healthkit app 截图 > "请把训练内容打字回来"; 闹钟截图 + 手机屏幕时间截图 > "描述一下昨晚几点睡"; 录屏 > "把运行输出贴出来"; 链接 > "总结一下帖子内容". Transcribing what's already in an image is pure friction and drives dropoff — ask for typed text only when no artifact exists or key info (e.g. subjective feel, context) genuinely isn't captured. When mixing: "APP 截图 + 一行感受" beats "完整文字记录".
2. **Wait.** User goes and does.
3. **Verify** when user returns:
   - Artifact: inspect (Read the file, view image, transcribe if tool available, ask for a description if not). Judge against the verification criterion.
   - Knowledge check: 2–4 targeted questions, not general ones.
   - **Pass** → log as milestone pass if this closes the phase; else log as loop progress and issue the next action in this phase.
   - **Partial miss** → name exactly what's missing, reissue a **smaller** version targeting only the miss. This is a normal loop-iter, not a failure.
   - **Full miss** → diagnose: too hard (add stepping stone), wrong problem (re-scope), motivation dip (check in). Do not re-issue the same task unchanged.
4. **Log.** Append to `log.md`. Type + per-project sequential number:
   - `loop-iter #N (phase X) — <issued|partial|pass>` — one iteration inside **loop `#N`**. A **loop** = one micro-goal / atom; `#N` is the loop's ID and is **shared across all iters of that loop**, including narrower re-attempts of the same goal (same verification criterion). Only open a new loop `#N+1` when the narrower version is a genuinely different sub-goal (**stepping stone** with its own criterion); the original loop then stays open for later re-attempt. `pass` is terminal — one per loop, closes it. Closed-loop count shows up as the `N 小目标` tally in `status` and `show achieved`.
   - `milestone-pass M (phase X → X+1)` — a phase milestone completed. `M` is project-sequential.
   - `check-in` — motivation/schedule review (no number)
   - `adjust` — goal/deadline/plan changed (no number)
5. **Refresh dashboard.** After any append, silently run `python3 <skill-dir>/dashboard.py`. Failures are non-blocking — don't surface unless the user asked for the dashboard. This keeps `~/.step-on/dashboard.html` current without the user thinking about it.
6. **Evidence submissions.** Users don't usually type a "submit" command — they just paste a screenshot, image path, link, or short write-up. Treat any such paste during an open loop-iter as the evidence for verification. If ambiguous (multiple loops open across projects), ask once which project it belongs to.
7. **Next.** Either next iteration, phase transition, or completion.

Every ~5 loop-iters or at every phase boundary, run a **check-in**: motivation still there? Time budget still real? On pace for deadline? Offer adjustment, don't just march.

### Step 6 — Dynamic adjustment

User can, at any time, say "change goal / change deadline / pause / drop / split". Handle:

- Update `profile.md` frontmatter.
- Edit `plan.md` (don't delete old phases — strike through or move to an archive section, so history stays).
- Append an `adjust` entry to `log.md` with the reason in the user's words.
- Update `~/.step-on/index.md` if status, B, or deadline changed.
- If B or deadline changed materially, **re-run Step 3** (reality check). Never let a freshly-changed B go unchecked.
- **Refresh reminders** per Step 4.5: update shared-weekly message text if ask changed; reschedule affected one-offs.

### Step 7 — Completion

B is reached when: all phase milestones have artifacts in `evidence/` AND the final B-artifact exists and is posted/shown through its external channel.

On completion:
- Set `status: completed` and `completed: <date>` in `profile.md` frontmatter.
- Update `~/.step-on/index.md` — flip status to `completed`.
- Write a retrospective into `profile.md`: what worked, what stalled, what patterns to carry into the next project. Favor specifics over platitudes.
- **Disable reminders**: remove this project from the shared-weekly message; if it was the only active project, disable the shared trigger. Disable project-specific one-offs via `RemoteTrigger` update (`enabled: false`); if user wants them fully removed, point to <https://claude.ai/code/scheduled>.
- Congratulate briefly. No emoji unless user uses them first.

## File templates

### `index.md`

```markdown
# step-on projects

| slug | status | goal_b | deadline | last_activity |
|------|--------|--------|----------|---------------|
| guitar | active | Record 3-min 中文弹唱 and post 小红书 | 2026-10-01 | 2026-04-19 |
| english-speaking | paused | 30-min 英语对话 with 外国同行 流畅 | 2026-12-31 | 2026-03-12 |
```

Update on: project created, status change, or new log entry (bump `last_activity` to today).

### `profile.md`

```markdown
---
slug: <slug>
status: active | paused | completed | abandoned
created: YYYY-MM-DD
deadline: YYYY-MM-DD
completed: YYYY-MM-DD   # only when status=completed
goal_b: <one sentence, observable>
current_state_a: <one sentence, concrete>
motivation: <one sentence, user's words>
weekly_time_hours: <number>
constraints: <one sentence>
assumptions: <anything we proceeded on without confirming>
reminder_triggers:
  shared_weekly: <trigger_id or null>   # shared across all active projects
  shared_midweek: <trigger_id or null>  # optional
  one_offs:                             # project-specific hard gates
    - {id: <trigger_id>, label: <short>, fires: YYYY-MM-DD}
---

# Context
<harvested + elicited free-text notes>

# Reality check (YYYY-MM-DD)
<verdict + 2-3 cited URLs + named risks>

# Retrospective
<filled at completion>
```

### `plan.md`

```markdown
# Plan — deadline YYYY-MM-DD, drafted YYYY-MM-DD

## Phase 1: <name> (YYYY-MM-DD → YYYY-MM-DD)
- Milestone artifact: ...
- External feedback channel: ...
- Verification criterion: ...
- Cliff risk + stepping stone: ...
- Interest-alignment check: ...

## Phase 2: ...

## Phase 3: ...
```

### `log.md`

Append-only. Every entry starts with absolute timestamp and type tag.

```markdown
## 2026-04-18 22:15 — loop-iter #1 (phase 1) — issued
Action: record 30s of C↔Am at 60bpm, submit video + note on slowest transition.

## 2026-04-19 09:30 — loop-iter #1 (phase 1) — partial
Evidence: evidence/2026-04-19-c-am.mp4
Review: transitions land on beat ~70% (target 80%); Am→C misses ~half.
Opened stepping-stone loop #2 (different criterion): 40bpm, only Am→C, 20 reps. #1 stays open.

## 2026-04-20 19:30 — loop-iter #2 (phase 1) — pass
Evidence: evidence/2026-04-20-am-c.mp4
Verdict: Am→C ≥90% on-beat at 40bpm.

## 2026-04-21 18:00 — loop-iter #1 (phase 1) — pass
Evidence: evidence/2026-04-21-retry.mp4
Verdict: C↔Am 60bpm ≥85% on-beat. Original loop closes.

## 2026-04-21 20:00 — milestone-pass M1 (phase 1 → phase 2)
Evidence: evidence/2026-04-21-chord-drill.mp4
Verdict: all four chord transitions ≥85% on-beat at 60bpm. Phase 1 complete.

## 2026-04-28 19:00 — check-in
Weekly time used: 4h (budgeted 5h). Motivation steady. On pace.

## 2026-05-02 10:00 — adjust
User dropped deadline from 2026-10-01 to 2026-11-15. Reason: 毕设 eats May.
Re-ran reality check — still realistic. Plan phase 2 end shifted by 2 weeks; phases 3–4 shifted accordingly.
```

## Anti-patterns (don't)

- Issuing an action vaguer than "submit X in form Y". If you can't name the submission form, the action isn't ready.
- Accepting "I practiced for an hour" as verification. Always artifact or targeted Q&A.
- Letting a phase exceed 2 weeks without an explicit logged reason + user agreement.
- Reissuing the same failed task unchanged. Always narrow or change angle.
- Skipping the WebSearch reality check to save time. It exists precisely because users underestimate.
- Drifting from the user's interest toward a textbook curriculum because the textbook is easier to plan.
- Treating a missed verification as a failure. Missed = normal spiral iteration. Failure = repeated misses with no diagnosis.
- Writing bulky log entries. One entry = one action or event, skimmable in 5 seconds.
- Using emoji unless the user does first.
- Creating a per-project weekly reminder trigger when a shared one already exists — always consolidate into the shared trigger's message.
- Pushing reminder frequency above ~2 recurring messages/week across all projects. Reminder fatigue kills the signal; the user will mute the app and the whole system goes dark.

## Commands (recognize user intents)

- New project / "开始新项目 X" → Step 0 (new) → Step 1 → Step 2 ...
- "继续 X" / "resume X" → Step 0 (resume) → Step 5 loop
- "现状" / "status" [<slug>] → summarize current phase, days to deadline, last 3 log entries. **Header line must include cumulative `N 小目标 · M 里程碑` tally** (closed loops + milestone-passes, parsed from `log.md`) so visible-progress is always in the first glance. With no slug, summarize each active project.
- "dashboard" / "看板" → just print the `file://~/.step-on/dashboard.html` path (and refresh-run `python3 <skill-dir>/dashboard.py` first if the file is missing or older than the last log entry). Normally the file is already current because Step 5 auto-refreshes. Use when user wants a cross-project visual view rather than text summary.
- "today" / "今天" → across ALL active projects in `index.md`: list the concrete artifacts/actions due today or this week, grouped by project, sorted actionable-first. Include any open loop-iter that hasn't been submitted yet. End with a "top 3 highest-leverage today" shortlist. Do not invent new actions — only surface what's already issued or implied by the current phase milestone. If nothing is due, say so plainly.
- "next" / "下一步" / "现在" [<slug>] → **EXACTLY ONE sentence** naming the single next atom to do. No tables, no deadlines, no context, no alternatives, no reasoning, no framing. If an unsubmitted loop-iter already exists in `log.md`, compress it to one imperative line; otherwise issue the smallest doable slice of the highest-leverage current-phase sub-goal and append it to `log.md` as loop-iter. If nothing is actionable (waiting on external party, etc.), say so in one line. With no slug, pick the active project with the nearest hard gate; if genuinely ambiguous across projects, ask "which project?" in one line. Purpose is zero-mental-load — the user explicitly doesn't want the frame. If they want it, they'll ask `status` or `why`. Do not append "要不要我...？" follow-up questions.
- "show goal" / "晒目标" [<slug>] → output a plain-text 目标卡 designed to be screenshotted and shared **outside** step-on (朋友圈, 微信聊天). MUST contain zero step-on jargon — no "phase", "loop", "spiral", "milestone", "slug", "artifact". Translate internal terms into everyday language. Fields: (1) B rewritten in one natural sentence (drop framework words); (2) 剩余 <N> 天 to deadline; (3) 当前 <phase human name, no number>; (4) 为什么 · one line from profile.md motivation. Format is 4–6 short lines, no table, no emoji unless user has used emoji first. No `evidence/` paths or internal IDs. If no slug, list active projects and ask which. Purpose is 社交货币 — if the card doesn't read well to a stranger who's never heard of step-on, it's wrong.
- "show achieved" / "晒成就" [<slug>] → output a plain-text 成就卡 after a loop close or milestone pass. Same jargon-free rules as `show goal`. Fields: (1) "我在 <B 大白话> 上又过一关" header; (2) 刚完成 · latest pass rewritten as a narrative ("录完了第一段吉他 demo"), not as log entry text; (3) 累计 · `N 小目标 · M 里程碑`; (4) 剩余 <N> 天. If triggered right after a milestone-pass, add one optional line 下一步 · in plain language. If no slug, default to project with most recent log entry. Same "no jargon" test as 目标卡.
- "show update" / "晒进展" / "周报" [<slug>] → output a plain-text 进展卡 summarizing the **last 7 days** for social sharing (小红书周报、朋友圈打卡). Same jargon-free rules as `show goal` / `show achieved` — no "phase", "loop", "milestone", "slug", "iter", "pass/partial". Fields: (1) header "<B 大白话> · 第 <N> 周" where N = weeks elapsed since `created` in profile.md; (2) 本周过关 · 2–4 bullets translating closed loops / milestone-passes from the last 7 days of log.md into plain narrative ("卧推 90×4 稳住了" not "loop #2 pass"); if zero passes in window, write "本周没过关，但在…" + one honest line on what was attempted; (3) 下一步 · one plain sentence from the latest issued-but-unsubmitted loop-iter, or from the current phase milestone if nothing issued; (4) 剩余 <N> 天. 4–8 short lines, no tables, no internal IDs, no evidence paths. If no slug, default to project with most recent log entry. Purpose fills the gap between `show goal` (static intro) and `show achieved` (single-pass celebration) — this is the recurring weekly share card. Same "reads well to a stranger" test.
- "改目标" / "adjust" → Step 6
- "加提醒" / "set reminders" / "remind me" → Step 4.5
- "完成" / "done" (for a milestone) → verify, if passes → log milestone-pass, transition
- "放弃" / "drop" → set status=abandoned, write a short retrospective, preserve files

Note: no "submit" command. Users submit evidence by just pasting the artifact (screenshot, path, link, short write-up) — Step 5 routes it into verify automatically.

## Design notes (for future maintainers, not for user)

- Markdown + YAML frontmatter chosen over SQLite/JSON: human-readable, claude-readable, diffable, portable, survives skill updates.
- `log.md` is append-only by convention. Never rewrite history; corrections go as new entries.
- Storage lives outside the skill directory so skill code can be updated/moved without touching user data.
- 7-question cap is hard. It exists because users tolerate intake once, not twice; bad intake produces bad plans but over-long intake produces no plan at all.
- Each spiral's inner iterations are NOT new phases. Phase transitions are rare and earned; iterations are frequent and expected.
