---
name: mom-generator
description: "Generates MOM for Java Team"
---

---
name: java-standup-mom
description: >
  Use this skill to update the Java Team Daily Stand-up MOM (Minutes of Meeting) Excel file with new daily member updates.
  Trigger this skill whenever the user provides a list of team member updates for the standup MOM, pastes daily status text like
  "Aruna - same, Ashis - same, Aswini - ...", mentions "standup update", "MOM update", "team update Excel", "daily standup",
  or uploads an MOM Excel file and provides today's member updates. This skill handles all six sheets: Individual Updates,
  MOM Summary, Action Items, Blockers & Risks, Analytics, and Utilization Resource.
---

# Java Team Stand-up MOM Updater

## Purpose
Automate daily updates to the Java team's MOM Excel file. Each day, a team lead provides updates for all members.
This skill reads the existing file, applies the new updates, and produces a fully updated Excel for the new date.

## Input Format
The user provides:
1. **An Excel file** — the previous day's MOM Excel (or a copy for the new date)
2. **A daily update block** in this format:
   ```
   Member Name - update text
   Member Name - same
   Member Name - On Leave
   ```
   - `same` → keep yesterday's update exactly (no change)
   - `On Leave` → mark as On Leave, set hours=0, utilization=0%
   - Any other text → replace the update for that member

3. **Today's date** (explicitly stated or inferred)

---

## Step-by-Step Workflow

### Step 1: Read & Parse the Excel File
```python
from openpyxl import load_workbook
wb = load_workbook('MOM_YYYY_MM_DD.xlsx')
# All six sheets: 'MOM Summary', 'Individual Updates', 'Action Items',
#                 'Blockers & Risks', 'Analytics', 'Utilization Resource'
```

Build a map of member name → row number for each sheet:
```python
member_row = {}  # for Individual Updates
for row in ws_ind.iter_rows(min_row=2, max_row=ws_ind.max_row):
    if row[1].value:
        member_row[str(row[1].value).strip()] = row[0].row
```

### Step 2: Parse the Update Block
Split the raw input into a dict:
```python
updates = {}
# Pattern: "Name - update text"
# "same" → skip (keep yesterday's value)
# "On Leave" → mark with On Leave
```

**Important rules:**
- `same` → DO NOT change anything for that member
- `On Leave` → update text to "On Leave", clear category, set hours=0, utilization=0%
- For all other updates: replace the Status Update cell with the exact text provided

### Step 3: Update `Individual Updates` Sheet
Column mapping:
- A: S.No (unchanged)
- B: Team Member (unchanged)
- C: Project/Module (unchanged)
- D: Status Update ← UPDATE THIS
- E: Category ← DERIVE from update text

**Category derivation logic:**
```python
def get_category(update_text):
    if update_text == "On Leave": return None
    cats = []
    u = update_text.lower()
    if any(x in u for x in ['deploy', 'deployment', 'prod env', 'uat']): 
        cats += ['Development', 'Deployment']
    if any(x in u for x in ['test', 'testing']): cats.append('Testing')
    if any(x in u for x in ['bug fix', 'fixing bug', 'bug fixing']): cats.append('Bug Fix')
    if any(x in u for x in ['going through', 'documentation', 'learning']): cats.append('Learning')
    if not cats: cats = ['Development']
    return ', '.join(dict.fromkeys(cats))  # deduplicate preserving order
```

**Row color alternation** (preserve existing pattern):
- Odd rows: white (`FFFFFFFF`)
- Even rows: light blue (`FFDBE5F1`)

### Step 4: Update `Action Items` Sheet
Column mapping: A=Sl.No, B=Action Item, C=Owner, D=Project, E=Priority, F=Due Date, G=Status

For each member with a new (non-"same") update:
- **B (Action Item)**: Set to the new update text
- **F (Due Date)**: Set to today's date as `datetime.datetime(YYYY, M, D)` — apply to **ALL rows** in the Due Date column, updating every date to today's current date
- **G (Status)**: `"In Progress"` for active; `"On Leave"` for leaves
- **E (Priority)**: Keep existing or default to `"Medium"`; use `"High"` for deployment/prod items; `"—"` for On Leave; `"Low"` for learning

**Priority Column Color Formatting** — apply consistent font and background color to every cell in the Priority column (E) based on its value:

```python
from openpyxl.styles import PatternFill, Font

PRIORITY_STYLES = {
    "High": {
        "bg":   "FFFF0000",   # Red background
        "font": "FFFFFFFF",   # White font
    },
    "Medium": {
        "bg":   "FFFFC000",   # Amber/Orange background
        "font": "FF000000",   # Black font
    },
    "Low": {
        "bg":   "FF00B050",   # Green background
        "font": "FFFFFFFF",   # White font
    },
}

def apply_priority_formatting(ws):
    """Apply consistent color coding to every Priority cell in the Action Items sheet."""
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        priority_cell = row[4]  # Column E (0-indexed col 4)
        value = str(priority_cell.value).strip() if priority_cell.value else ""
        style = PRIORITY_STYLES.get(value)
        if style:
            priority_cell.fill = PatternFill(
                fill_type="solid", fgColor=style["bg"]
            )
            priority_cell.font = Font(
                color=style["font"], bold=True,
                name=priority_cell.font.name,
                size=priority_cell.font.size,
            )
```

Call `apply_priority_formatting(ws_action_items)` after all row updates are complete.

**Date Update Rule** — update ALL date cells in the sheet (not just updated members):
```python
import datetime
today = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
for row in ws_action_items.iter_rows(min_row=2, max_row=ws_action_items.max_row):
    due_date_cell = row[5]  # Column F
    if due_date_cell.value is not None:  # Only update existing date cells
        due_date_cell.value = today
```

### Step 5: Update `MOM Summary` Sheet
- `B2`: Update to today's date string, e.g. `"20 May 2026 (Wednesday)"`
- `B7`: Total Participants (usually fixed, e.g. 25)
- `B8`: Updates Received = Total - On Leave count
- `B9`: On Leave count

**Key Highlights** (rows below "KEY HIGHLIGHTS" label): Update the summary sentences to reflect:
- Count of active/on-leave
- Primary project focus areas
- Any notable activities (deployment, testing, integration)

**Mandatory Active Project Overview table**: Update Focus Areas column to reflect all members' current tasks grouped by project.

### Step 6: Update `Blockers & Risks` Sheet
Analyze the individual updates for blockers. Common patterns to flag:
- "waiting for url/link/access" → Blocker (Low/Medium severity)
- Multiple deployments to prod → Risk of regression (High severity)
- On Leave impacting a project → Resource risk (Medium)
- External API/integration work → Stability risk (Medium)

Keep existing blockers if they are still relevant. Add new ones if the updates indicate new risks.

**Severity Column Color Formatting** — apply consistent font and background color to every cell in the Severity column based on its value:

```python
SEVERITY_STYLES = {
    "High": {
        "bg":   "FFFF0000",   # Red background
        "font": "FFFFFFFF",   # White font
    },
    "Medium": {
        "bg":   "FFFFC000",   # Amber/Orange background
        "font": "FF000000",   # Black font
    },
    "Low": {
        "bg":   "FF00B050",   # Green background
        "font": "FFFFFFFF",   # White font
    },
}

def apply_severity_formatting(ws_blockers):
    """Apply consistent color coding to every Severity cell in the Blockers & Risks sheet.
    Identify the Severity column by scanning the header row for the 'Severity' label."""
    severity_col_idx = None
    for cell in ws_blockers[1]:  # header row
        if cell.value and str(cell.value).strip().lower() == "severity":
            severity_col_idx = cell.column - 1  # convert to 0-based index
            break

    if severity_col_idx is None:
        return  # column not found; skip

    for row in ws_blockers.iter_rows(min_row=2, max_row=ws_blockers.max_row):
        sev_cell = row[severity_col_idx]
        value = str(sev_cell.value).strip() if sev_cell.value else ""
        style = SEVERITY_STYLES.get(value)
        if style:
            sev_cell.fill = PatternFill(
                fill_type="solid", fgColor=style["bg"]
            )
            sev_cell.font = Font(
                color=style["font"], bold=True,
                name=sev_cell.font.name,
                size=sev_cell.font.size,
            )
```

Call `apply_severity_formatting(ws_blockers)` after all blocker row updates are complete.

### Step 7: Update `Analytics` Sheet
Update `A1` to: `STANDUP ANALYTICS DASHBOARD - DD Mon YYYY`

**Category Distribution** (rows ~5–10):
```python
# Count members per category from Individual Updates
dev_count = sum(1 for m if 'Development' in category(m))
# etc.
```

**Task Category Section — Total Count & Percentage**

After computing per-category member counts, write both the total count and percentage for each category into the Analytics sheet:

```python
from openpyxl.styles import Alignment

def update_task_category_analytics(ws_analytics, ws_individual):
    """
    Count members per Task Category from Individual Updates sheet,
    then write Total Count and Percentage into the Analytics sheet
    Task Category section.
    """
    # --- Step A: Count categories from Individual Updates ---
    category_counts = {}
    total_members = 0

    for row in ws_individual.iter_rows(min_row=2, max_row=ws_individual.max_row):
        cat_cell = row[4]  # Column E = Category
        if cat_cell.value:
            raw = str(cat_cell.value).strip()
            # A member may have multiple categories (e.g. "Development, Deployment")
            cats = [c.strip() for c in raw.split(',') if c.strip()]
            for cat in cats:
                category_counts[cat] = category_counts.get(cat, 0) + 1
            total_members += 1

    grand_total = sum(category_counts.values())  # total across all category slots

    # --- Step B: Locate the Task Category section in Analytics ---
    # Search for the header row containing "Task Category" label
    task_cat_start_row = None
    count_col = None
    pct_col = None

    for row in ws_analytics.iter_rows():
        for cell in row:
            if cell.value and "task category" in str(cell.value).lower():
                task_cat_start_row = cell.row
                break
        if task_cat_start_row:
            break

    if task_cat_start_row is None:
        return  # section not found; skip gracefully

    # Scan the header row of the Task Category table for Count / Percentage columns
    for cell in ws_analytics[task_cat_start_row + 1]:  # sub-header row
        if cell.value:
            label = str(cell.value).strip().lower()
            if "count" in label or "total" in label:
                count_col = cell.column
            elif "%" in label or "percent" in label:
                pct_col = cell.column

    # --- Step C: Write values into each category data row ---
    for row in ws_analytics.iter_rows(
        min_row=task_cat_start_row + 2,
        max_row=ws_analytics.max_row
    ):
        # Column A (or first col) holds the category name
        cat_name_cell = row[0]
        if not cat_name_cell.value:
            break  # end of section

        cat_name = str(cat_name_cell.value).strip()
        count = category_counts.get(cat_name, 0)
        pct = round((count / grand_total * 100), 1) if grand_total > 0 else 0.0

        if count_col:
            count_cell = ws_analytics.cell(row=cat_name_cell.row, column=count_col)
            count_cell.value = count
            count_cell.alignment = Alignment(horizontal="center")

        if pct_col:
            pct_cell = ws_analytics.cell(row=cat_name_cell.row, column=pct_col)
            pct_cell.value = pct / 100   # store as decimal so Excel formats as %
            pct_cell.number_format = "0.0%"
            pct_cell.alignment = Alignment(horizontal="center")

    # --- Step D: Write grand total row if present ---
    # Look for a "Total" label row immediately after category rows
    for row in ws_analytics.iter_rows(
        min_row=task_cat_start_row + 2,
        max_row=ws_analytics.max_row
    ):
        label = str(row[0].value).strip().lower() if row[0].value else ""
        if label in ("total", "grand total"):
            if count_col:
                ws_analytics.cell(row=row[0].row, column=count_col).value = grand_total
            if pct_col:
                total_pct_cell = ws_analytics.cell(row=row[0].row, column=pct_col)
                total_pct_cell.value = 1.0          # 100%
                total_pct_cell.number_format = "0.0%"
            break
```

Call `update_task_category_analytics(ws_analytics, ws_individual)` during Step 7, after the dashboard header is updated.

**Key Metrics Summary** block — update all values:
- Total Team Members, Updates Received, Participation Rate
- Active Projects count
- High/Medium Priority Actions count  
- Total Blockers/Risks
- Members in Development, Testing, On Leave

**Planned Deployments Today**: Count members with deployment-related updates.

### Step 8: Update `Utilization Resource` Sheet

**Header row (A1)**: `📊  RESOURCE UTILIZATION DASHBOARD — Java Team Stand-up  |  DD Mon YYYY`

**Summary boxes (row 3)**:
- A3: `{total}\nTotal Resources`
- D3: `{active}\nActive Today`
- G3: `{on_leave}\nOn Leave`
- J3: `{active}\n100% Utilization`

**Data table** (starts at row 7, header at row 6):
Column mapping: A=S.No, B=Team Member, C=Project/Module, D=Priority, E=No. of Tasks, F=Task Breakdown, G=Hours/Task, H=Total Hours, I=Utilization%, J=Utilization Bar, K=Status

For each member:
```python
if update == "On Leave":
    no_tasks = 1
    breakdown = "• On Leave"
    hrs_per_task = "0 hrs"
    total_hours = 0
    utilization = 0
    bar = "░░░░░░░░░░ 0%"
    status = "On Leave"
    status_fill = "FFFFC7CE"  # light red
else:
    tasks = [t.strip() for t in update.split('\n') if t.strip()]
    no_tasks = max(1, len(tasks))
    breakdown = ' | '.join('• ' + t for t in tasks)
    hrs_per_task = {1: '8 hrs', 2: '4 hrs'}.get(no_tasks, '~3 hrs')
    total_hours = 8
    utilization = 1   # stored as decimal (1 = 100%)
    bar = "██████████ 100%"
    status = "In Progress"
    status_fill = "FFC6EFCE"  # light green
```

**Color consistency** — all cells in each row must use consistent fills:
- Row background (A–F, K): `FFBDD7EE`
- Priority cell (D): `FFFFE0E0`
- Hours/util cells (G–J): `FFD9EAD3`
- Status cell (K): `FFC6EFCE` (In Progress) or `FFFFC7CE` (On Leave)

**Chart data table** (below data): Update short-name → utilization% table.
- On Leave members → 0
- Active members → 100

**Chart title**: Update to `Resource Utilization % — DD Mon YYYY`

---

## Output File Naming Convention
```
MOM_Java_Team_Standup_DD_MON_YYYY.xlsx
```
Example: `MOM_Java_Team_Standup_20_MAY_2026.xlsx`

---

## Important Rules

1. **"same" means ZERO changes** — do not touch the row for that member at all
2. **On Leave** → 0 hrs, 0%, light-red status cell
3. **Every active member** → exactly 8 total hours, 100% utilization
4. **Preserve all existing formatting** — never overwrite colors/styles except for the specific cells being updated
5. **Dates**: Always use `datetime.datetime(YYYY, M, D)` for Due Date cells (not strings)
6. **Formula recalculation**: Always run `python scripts/recalc.py output.xlsx` after saving
7. **Zero formula errors** before delivering the file
8. **Priority formatting** (Action Items sheet): Every cell in the Priority column must be color-coded — High=Red bg/White font, Medium=Amber bg/Black font, Low=Green bg/White font. Apply after all row updates.
9. **Severity formatting** (Blockers & Risks sheet): Every cell in the Severity column must be color-coded using the same palette as Priority — High=Red bg/White font, Medium=Amber bg/Black font, Low=Green bg/White font.
10. **All dates in Action Items** — update every existing date in the Due Date column (column F) to today's current date, not just the rows belonging to updated members.
11. **Analytics Task Category totals** — always write both Count and Percentage for every Task Category row; also write the grand total row if it exists.

---

## Common Edge Cases

| Situation | Handling |
|-----------|----------|
| New team member not in file | Add a new row at the bottom of each sheet with correct formatting |
| Member on leave with 0 tasks | Set tasks=1 (the "On Leave" itself counts as the single item) |
| Multi-line updates | Split on `\n` — each line is one task |
| Ticket references (IA-875, DAT-1369) | Keep verbatim in the update text |
| Typo in member name | Match fuzzy: try exact first, then case-insensitive, then partial |
| Saswata Pradhan / other rare names | Check all sheets carefully; add if missing |

---

## Verification Checklist

Before saving final output:
- [ ] Date updated in MOM Summary (B2)
- [ ] All non-"same" members have new update text in Individual Updates
- [ ] On Leave members have 0 hrs / 0% in Utilization
- [ ] Active members have 8 hrs / 100% in Utilization
- [ ] Action Items Due Date = today for **all rows** (not just updated members)
- [ ] Action Items Priority column: High=Red, Medium=Amber, Low=Green (every row)
- [ ] Blockers & Risks Severity column: High=Red, Medium=Amber, Low=Green (every row)
- [ ] Analytics Task Category section has Count and Percentage filled for every category
- [ ] Analytics counts match actual Individual Updates data
- [ ] `recalc.py` returns `"status": "success"` with 0 errors
- [ ] File saved as `MOM_Java_Team_Standup_DD_MON_YYYY.xlsx`