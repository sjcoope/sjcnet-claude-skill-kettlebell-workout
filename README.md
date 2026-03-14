# Kettlebell Workout Skill

A Claude Code skill for managing a structured HIIT kettlebell workout program. Invoke it with `/kettlebell` from any Claude Code session to create, view, update, and audit your workout cards.

---

## Installation

Run the install script once from the project directory:

```bash
bash install.sh
```

This creates a symlink from `~/.claude/skills/kettlebell` to the `skill/` folder in this project. Because it's a symlink, **any edits you make to files in `skill/` are immediately live** — there is no separate update step.

To verify the install:

```bash
ls -la ~/.claude/skills/kettlebell
# Should show: kettlebell -> /path/to/this/project/skill
```

To uninstall:

```bash
bash uninstall.sh
```

---

## Updating

Since the install uses a symlink, updating is automatic — just edit the files in `skill/` and the changes take effect immediately.

To update your **exercise library**, edit `skill/exercises.md`.
To update your **workout cards**, edit `skill/workouts.md`.
To change how the skill behaves, edit `skill/SKILL.md`.

---

## Usage

Type `/kettlebell` in any Claude Code session to open the workout menu.

### Commands

| Command | What it does |
|---------|-------------|
| `/kettlebell` | Show the full workout inventory and options menu |
| `/kettlebell create [n] [difficulty] [focus]` | Create a new workout card |
| `/kettlebell bulk [count] [n each] [focus]` | Create several workouts at once |
| `/kettlebell view [code]` | Show a workout in full detail with exercise instructions |
| `/kettlebell swap [code] [exercise #]` | Swap one exercise in a workout |
| `/kettlebell audit` | Run a pillar coverage audit across all workouts |

Parameters are flexible — natural language works too:

```
/kettlebell create a 8-exercise strength workout at difficulty 7
/kettlebell bulk 4 workouts, 8 exercises each, cardio focus
/kettlebell view FB5a
/kettlebell swap FB8a exercise 3
```

### Workout Parameters

**Exercise count** — 4, 6, 8, or 10 (always 4 rounds)

**Difficulty** — 1 to 10

| Range | Level | Exercise Profile |
|-------|-------|-----------------|
| 1–3 | Beginner | Bodyweight or very light KB; basic patterns only |
| 4–5 | Moderate | Light–medium KB; swings, rows, basic presses, lunges |
| 6–7 | Intermediate | Medium KB; more complex unilateral, KB press variations, basic cleans |
| 8–9 | Advanced | Heavy KB; snatches, double KB, windmill press, bottoms-up |
| 10 | Expert | Peak difficulty; full complexes, heavy double KB, single-arm snatches |

**Training focus**

| Focus | Description |
|-------|-------------|
| `strength` | Heavy compound movements that demand high force output |
| `power` | Explosive ballistic movements, hip-hinge dominant |
| `cardio` | Continuous effort, exercises that chain together, heart rate elevation |
| `hypertrophy` | Long range of motion, demanding eccentric phase, time under tension |
| `endurance` | Sustained muscular effort, form-safe under fatigue |
| `stability` | Unilateral, hip/glute health, shoulder rehab |

The focus affects **exercise selection** only. Rep ranges are not suggested — you decide those yourself.

---

## The Six Pillars

Every full-body workout is built around six movement patterns. The skill checks pillar coverage automatically and flags any gaps.

| Pillar | Trains | Priority |
|--------|--------|----------|
| **Push** | Chest, shoulders, triceps | Mandatory |
| **Pull** | Back, biceps, posture | Mandatory |
| **Hinge** | Glutes, hamstrings, posterior chain | Mandatory |
| **Knee** | Quads, glutes | Mandatory |
| **Carry** | Grip, functional core, bracing | Fill when space allows |
| **Core** | Anti-extension, anti-rotation, rotation | Fill when space allows |

For 4-exercise workouts, only Push + Pull + Hinge + Knee are included. From 6 exercises upward, all six pillars are covered.

---

## Exercise Library

`skill/exercises.md` is the **single source of truth** for exercises. The skill will only use exercises from this list when building or updating workouts.

Each exercise has:
- **Primary movement category** (one of the six pillars)
- **Secondary movement category** (where applicable)
- **Primary muscles**
- **Secondary muscles**
- **Full instructions**

To add a new exercise, ask the skill: `/kettlebell add exercise`. It will prompt for the details and ask for confirmation before writing to the library.

---

## Exporting to Excel

New workouts created via the skill are saved to `skill/workouts.md`. To push them into the Excel spreadsheet, use the export script:

```bash
# Install the dependency (one-time)
pip install -r scripts/requirements.txt

# Export (auto-detects the .xlsx file in the project directory)
python3 scripts/export-to-excel.py

# Or pass the path explicitly
python3 scripts/export-to-excel.py "HIIT Workouts - Jan 2026 V5.xlsx"
```

The script:
- Scans the spreadsheet to find workouts already present (by code)
- Appends only new workouts to the **Workout Cards V2** sheet
- Matches the card layout: title row, difficulty row, column headers, exercise rows with full instructions
- Places paired a/b workouts side-by-side in columns A–D and F–I

---

## Project Structure

```
kettlebell-workout-skill/
├── README.md
├── install.sh              # Creates symlink to ~/.claude/skills/kettlebell
├── uninstall.sh            # Removes the symlink
├── skill/
│   ├── SKILL.md            # Skill definition — invoked as /kettlebell
│   ├── exercises.md        # Exercise library (~70 exercises, single source of truth)
│   └── workouts.md         # All workout cards with pillar coverage
└── scripts/
    ├── export-to-excel.py  # Appends new workouts from workouts.md to the .xlsx file
    └── requirements.txt    # Python dependencies (openpyxl)
```

---

## Personal Constraints

The skill is configured with the following preferences and will respect them when selecting exercises:

- **Back injury history** — avoids spinal loading; prefers hip-dominant and unilateral patterns
- **Limited space** — avoids long-distance carries and forward crawls; uses lateral variants
- **Shoulder & back rehab** — consistently includes shoulder external rotation, rows, and posterior chain work
- **Equipment** — kettlebell(s), resistance bands, bodyweight, chair/bench/step
