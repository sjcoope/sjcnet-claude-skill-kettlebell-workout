#!/usr/bin/env python3
"""
Export workouts from workouts.md to the Excel spreadsheet.

Usage:
    python3 scripts/export-to-excel.py [path/to/spreadsheet.xlsx]

If no path is given, looks for the most recently modified .xlsx in the project root.

New workouts (codes not already in the spreadsheet) are appended to
the "Workout Cards V2" sheet in the same card layout used by existing workouts.
"""

import sys
import re
import os
import glob
from pathlib import Path

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
except ImportError:
    print("openpyxl is required. Install it with: pip install openpyxl")
    sys.exit(1)

# ── Paths ─────────────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
SKILL_DIR = PROJECT_DIR / "skill"
WORKOUTS_MD = SKILL_DIR / "workouts.md"
EXERCISES_MD = SKILL_DIR / "exercises.md"


def find_spreadsheet(path_arg=None):
    if path_arg:
        p = Path(path_arg)
        if not p.exists():
            print(f"Error: file not found: {p}")
            sys.exit(1)
        return p
    candidates = sorted(PROJECT_DIR.glob("*.xlsx"), key=lambda f: f.stat().st_mtime, reverse=True)
    if not candidates:
        print("No .xlsx file found in project directory. Pass a path as an argument.")
        sys.exit(1)
    return candidates[0]


# ── Parse exercises.md ────────────────────────────────────────────────────────

def load_exercise_instructions():
    """Return dict: exercise_name (lowercase) → instructions string."""
    instructions = {}
    text = EXERCISES_MD.read_text()
    # Instructions section starts after "## Exercise Instructions"
    match = re.search(r"## Exercise Instructions\n(.*)", text, re.DOTALL)
    if not match:
        return instructions
    section = match.group(1)
    # Each exercise is "### Name\ntext\n"
    blocks = re.split(r"\n### ", section)
    for block in blocks:
        if not block.strip():
            continue
        lines = block.strip().split("\n")
        name = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        instructions[name.lower()] = body
    return instructions


def lookup_instructions(name, instructions_map):
    key = name.lower().strip()
    if key in instructions_map:
        return instructions_map[key]
    # Fuzzy: try matching without parenthetical notes
    base = re.sub(r"\s*\(.*?\)", "", key).strip()
    for k, v in instructions_map.items():
        if k.startswith(base):
            return v
    return f"See exercise library for instructions on {name}."


# ── Parse workouts.md ─────────────────────────────────────────────────────────

def parse_workouts():
    """
    Returns list of dicts:
    {
        code: str,          e.g. "FB11"
        description: str,   e.g. "Full Body KB Intermediate"
        difficulty: str,    e.g. "7/10"
        structure: str,     e.g. "8×4"
        focus: str,         e.g. "strength" (optional)
        exercises: [        list of dicts
            {num, name, primary, secondary}
        ]
    }
    """
    text = WORKOUTS_MD.read_text()
    workouts = []

    # Split on "## " workout headers
    sections = re.split(r"\n## ", "\n" + text)
    for section in sections:
        if not section.strip():
            continue

        lines = section.strip().split("\n")
        header = lines[0].strip()

        # Match header: "FB11 — Full Body KB Intermediate | Difficulty: 7/10 | 8×4"
        # or older format: "FB5a — Full Body KB Intermediate | Difficulty: 6/10 | 8×4"
        m = re.match(r"^([\w]+)\s+[—–-]+\s+(.+?)\s*\|\s*Difficulty:\s*([\d.]+/10)\s*\|\s*(\d+[×x]\d+)(.*)$", header)
        if not m:
            continue

        code = m.group(1).strip()
        description = m.group(2).strip()
        difficulty = m.group(3).strip()
        structure = m.group(4).replace("x", "×").strip()
        rest = m.group(5).strip()

        focus = ""
        focus_match = re.search(r"Focus:\s*(\w+)", rest, re.IGNORECASE)
        if focus_match:
            focus = focus_match.group(1)

        # Parse exercise table rows
        exercises = []
        in_table = False
        for line in lines[1:]:
            line = line.strip()
            if line.startswith("| #") or line.startswith("|---|"):
                in_table = True
                continue
            if in_table and line.startswith("|") and not line.startswith("|---|"):
                cells = [c.strip() for c in line.strip("|").split("|")]
                if len(cells) >= 2:
                    num_str = cells[0].strip()
                    name = cells[1].strip() if len(cells) > 1 else ""
                    primary = cells[2].strip() if len(cells) > 2 else ""
                    secondary = cells[3].strip() if len(cells) > 3 else ""
                    if name and not name.startswith("---"):
                        exercises.append({
                            "num": num_str,
                            "name": name,
                            "primary": primary,
                            "secondary": secondary,
                        })
            elif in_table and not line.startswith("|"):
                in_table = False

        if exercises:
            workouts.append({
                "code": code,
                "description": description,
                "difficulty": difficulty,
                "structure": structure,
                "focus": focus,
                "exercises": exercises,
            })

    return workouts


# ── Check which codes are already in the spreadsheet ─────────────────────────

def get_existing_codes(wb):
    """Scan all sheets for workout title rows and collect known codes."""
    codes = set()
    pattern = re.compile(r"^([A-Z]+\d+[ab]?)\s*[-–—]")
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for cell in row:
                if isinstance(cell, str):
                    m = pattern.match(cell.strip())
                    if m:
                        codes.add(m.group(1))
    return codes


# ── Write workout cards to the sheet ─────────────────────────────────────────

# Style helpers
def header_fill():
    return PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")

def subheader_fill():
    return PatternFill(start_color="2E75B6", end_color="2E75B6", fill_type="solid")

def col_header_fill():
    return PatternFill(start_color="BDD7EE", end_color="BDD7EE", fill_type="solid")

def alt_fill():
    return PatternFill(start_color="DEEAF1", end_color="DEEAF1", fill_type="solid")

def white_font():
    return Font(color="FFFFFF", bold=True)

def thin_border():
    side = Side(style="thin", color="B8CCE4")
    return Border(left=side, right=side, top=side, bottom=side)

def write_card(ws, start_row, workout, instructions_map, is_b_side=False):
    """
    Write a single workout card to the sheet.
    Side A uses columns A-D (1-4). Side B uses columns F-I (6-9).
    Returns the row after the card (including blank separator row).
    """
    col_offset = 5 if is_b_side else 0  # 0-based; A=1, F=6
    c = lambda n: n + col_offset  # column index (1-based)

    num_exercises = len(workout["exercises"])
    focus_str = f" | Focus: {workout['focus'].title()}" if workout.get("focus") else ""
    title = f"{workout['code']} - {workout['description']} ({num_exercises} x 4){focus_str}"

    # Row 1: Title
    cell = ws.cell(row=start_row, column=c(1), value=title)
    cell.font = Font(color="FFFFFF", bold=True, size=11)
    cell.fill = header_fill()
    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.merge_cells(start_row=start_row, start_column=c(1), end_row=start_row, end_column=c(4))

    # Row 2: Difficulty
    diff_cell = ws.cell(row=start_row + 1, column=c(1), value=f"Difficulty: {workout['difficulty']}")
    diff_cell.font = Font(color="FFFFFF", bold=True)
    diff_cell.fill = subheader_fill()
    ws.merge_cells(start_row=start_row + 1, start_column=c(1), end_row=start_row + 1, end_column=c(4))

    # Row 3: Column headers
    for col_i, header in enumerate(["#", "Exercise", "Instructions", "Primary Movement"], 1):
        cell = ws.cell(row=start_row + 2, column=c(col_i), value=header)
        cell.font = Font(bold=True)
        cell.fill = col_header_fill()
        cell.alignment = Alignment(horizontal="center")
        cell.border = thin_border()

    # Rows 4+: Exercises
    for i, ex in enumerate(workout["exercises"]):
        row = start_row + 3 + i
        fill = alt_fill() if i % 2 == 1 else PatternFill()

        num_cell = ws.cell(row=row, column=c(1), value=ex["num"])
        num_cell.alignment = Alignment(horizontal="center", vertical="top")
        num_cell.border = thin_border()

        name_cell = ws.cell(row=row, column=c(2), value=ex["name"])
        name_cell.font = Font(bold=True)
        name_cell.alignment = Alignment(vertical="top", wrap_text=True)
        name_cell.border = thin_border()

        instr = lookup_instructions(ex["name"], instructions_map)
        instr_cell = ws.cell(row=row, column=c(3), value=instr)
        instr_cell.alignment = Alignment(vertical="top", wrap_text=True)
        instr_cell.border = thin_border()

        # Primary Movement: combine primary + secondary if both present
        movement = ex["primary"]
        if ex.get("secondary") and ex["secondary"] not in ("—", "-", ""):
            movement = f"{ex['primary']} + {ex['secondary']}"
        move_cell = ws.cell(row=row, column=c(4), value=movement)
        move_cell.alignment = Alignment(vertical="top", wrap_text=True)
        move_cell.border = thin_border()

        for col_i in range(1, 5):
            ws.cell(row=row, column=c(col_i)).fill = fill

    return start_row + 3 + len(workout["exercises"])  # next available row (before blank)


def append_workouts_to_sheet(ws, new_workouts, instructions_map):
    """Find the last used row and append new workout cards."""
    # Find last used row
    last_row = ws.max_row
    # Ensure there's a blank separator before new content
    start_row = last_row + 2

    i = 0
    while i < len(new_workouts):
        w = new_workouts[i]

        # Check if this is an a/b pair
        next_w = new_workouts[i + 1] if i + 1 < len(new_workouts) else None
        is_pair = (
            next_w is not None
            and w["code"].rstrip("ab") == next_w["code"].rstrip("ab")
            and w["code"] != next_w["code"]
        )

        if is_pair:
            # Write side A (cols A-D) and side B (cols F-I) on the same rows
            end_a = write_card(ws, start_row, w, instructions_map, is_b_side=False)
            end_b = write_card(ws, start_row, next_w, instructions_map, is_b_side=True)
            start_row = max(end_a, end_b) + 1  # blank row gap
            i += 2
        else:
            end = write_card(ws, start_row, w, instructions_map, is_b_side=False)
            start_row = end + 1
            i += 1

    # Set sensible column widths
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["C"].width = 55
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["E"].width = 3   # spacer
    ws.column_dimensions["F"].width = 4
    ws.column_dimensions["G"].width = 28
    ws.column_dimensions["H"].width = 55
    ws.column_dimensions["I"].width = 22


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    xlsx_path = find_spreadsheet(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"Spreadsheet: {xlsx_path}")

    instructions_map = load_exercise_instructions()
    print(f"Loaded {len(instructions_map)} exercise instructions")

    all_workouts = parse_workouts()
    print(f"Parsed {len(all_workouts)} workouts from workouts.md")

    wb = openpyxl.load_workbook(xlsx_path)
    existing_codes = get_existing_codes(wb)
    print(f"Existing codes in spreadsheet: {sorted(existing_codes)}")

    new_workouts = [w for w in all_workouts if w["code"] not in existing_codes]
    if not new_workouts:
        print("No new workouts to export — spreadsheet is up to date.")
        return

    print(f"\nNew workouts to add: {[w['code'] for w in new_workouts]}")
    confirm = input("Append these to 'Workout Cards V2'? [y/N] ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        return

    # Get or create the target sheet
    sheet_name = "Workout Cards V2"
    if sheet_name not in wb.sheetnames:
        ws = wb.create_sheet(sheet_name)
        print(f"Created new sheet: {sheet_name}")
    else:
        ws = wb[sheet_name]

    append_workouts_to_sheet(ws, new_workouts, instructions_map)

    wb.save(xlsx_path)
    print(f"\nSaved {len(new_workouts)} new workout(s) to {xlsx_path}")


if __name__ == "__main__":
    main()
