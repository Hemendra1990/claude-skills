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
- **F (Due Date)**: Set to today's date as `datetime.datetime(YYYY, M, D)`
- **G (Status)**: `"In Progress"` for active; `"On Leave"` for leaves
- **E (Priority)**: Keep existing or default to `"Medium"`; use `"High"` for deployment/prod items; `"—"` for On Leave; `"Low"` for learning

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

### Step 7: Update `Analytics` Sheet
Update `A1` to: `STANDUP ANALYTICS DASHBOARD - DD Mon YYYY`

**Category Distribution** (rows ~5–10):
```python
# Count members per category from Individual Updates
dev_count = sum(1 for m if 'Development' in category(m))
# etc.
```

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
- [ ] Action Items Due Date = today for all updated members
- [ ] Analytics counts match actual Individual Updates data
- [ ] `recalc.py` returns `"status": "success"` with 0 errors
- [ ] File saved as `MOM_Java_Team_Standup_DD_MON_YYYY.xlsx`