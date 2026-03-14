# Claude Instructions — Kettlebell Workout Skill

## Key Files
- `skill/SKILL.md` — skill definition, invoked as `/kettlebell` in Claude Code
- `skill/exercises.md` — exercise library (single source of truth)
- `skill/workouts.md` — all workout cards
- `CLAUDE_PROJECT_SETUP.md` — instructions for replicating this skill as a Claude.ai Project

## Keeping Things in Sync

**When `skill/SKILL.md` changes** (rules, output format, training focuses, difficulty guide, pillar logic):
→ Update the instructions block in `CLAUDE_PROJECT_SETUP.md` to match

**When `skill/exercises.md` or `skill/workouts.md` change:**
→ No update to `CLAUDE_PROJECT_SETUP.md` needed — user re-uploads those files to the Claude.ai project manually

## Symlink
The install creates a symlink: `~/.claude/skills/kettlebell` → `skill/`
Edits to files in `skill/` are live immediately — no reinstall needed.
