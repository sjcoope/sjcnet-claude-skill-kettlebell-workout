# Claude Instructions — Kettlebell Workout Skill

## Key Files
- `skill/SKILL.md` — skill definition, invoked as `/kettlebell` in Claude Code
- `skill/exercises.md` — exercise library (single source of truth)
- `skill/workouts.md` — all workout cards
- `CLAUDE_PROJECT_SETUP.md` — instructions for replicating this skill as a Claude.ai Project

## Keeping Things in Sync

**`SKILL.md` is the single source of truth** — `CLAUDE_PROJECT_SETUP.md` just describes how to adapt it for Claude.ai (3 small substitutions). No instructions are duplicated, so there's nothing to sync between them.

## Symlink
The install creates a symlink: `~/.claude/skills/kettlebell` → `skill/`
Edits to files in `skill/` are live immediately — no reinstall needed.
