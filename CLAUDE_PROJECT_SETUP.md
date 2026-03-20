# Claude.ai Project Setup — Kettlebell Workouts

Use this to replicate the `/kettlebell` skill in the Claude mobile app or Claude.ai web interface via a Project.

---

## Step 1 — Create the Project

On claude.ai: **Projects → New Project → Name: "Kettlebell Workouts"**

---

## Step 2 — Paste Project Instructions

Open `skill/SKILL.md` and copy the entire file into the project's Custom Instructions field, with these three modifications:

**1. Remove the YAML frontmatter** (the block at the very top):
```
---
name: kettlebell
description: ...
disable-model-invocation: true
tools: Read, Write, Edit
---
```

**2. Replace the two dynamic file-load lines** near the top:
```
## Exercise Library (Single Source of Truth)
!`cat ~/.claude/skills/kettlebell/exercises.md`

## Current Workout Inventory
!`cat ~/.claude/skills/kettlebell/workouts.md`
```
…with this:
```
## Exercise Library (Single Source of Truth)
The exercise library is in the uploaded knowledge file exercises.md.

## Current Workout Inventory
The workout inventory is in the uploaded knowledge file workouts.md.
```

**3. Remove the `$ARGUMENTS` line** near the bottom of the Task section.

Everything else copies verbatim — no other changes needed.

---

## Step 3 — Upload Knowledge Files

In the project, upload both files:
- `skill/exercises.md` — exercise library (~70 exercises)
- `skill/workouts.md` — all workout cards

**Re-upload workouts.md whenever new workouts are saved** (the project doesn't stay in sync with local files automatically).

---

## What Works vs. What Doesn't

| Feature | Claude Code (`/kettlebell`) | Claude.ai Project |
|---------|----------------------------|-------------------|
| Workout generation | ✅ | ✅ |
| Pillar coverage check | ✅ | ✅ |
| Exercise instructions | ✅ | ✅ |
| Exercise swaps | ✅ | ✅ |
| Audit across all workouts | ✅ | ✅ |
| Auto-save to workouts.md | ✅ | ❌ (manual copy) |
| Export to Excel | ✅ | ❌ |
| Always up-to-date inventory | ✅ (symlink) | ❌ (re-upload needed) |

---

## Keeping This File Up to Date

`SKILL.md` is the single source of truth for instructions. This file just describes how to adapt it for Claude.ai — no instructions are duplicated here, so there's nothing to sync.

| Changed file | What to do |
|---|---|
| `skill/SKILL.md` | Re-paste into the Claude.ai project using the 3 modifications above |
| `skill/exercises.md` | Re-upload to the project |
| `skill/workouts.md` | Re-upload to the project |
