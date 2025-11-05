
# Excel Simulator – Browser (Streamlit)

A lightweight browser-based test that simulates Excel thinking without requiring students to install Python or Excel formulas in the app. Students edit a grid, compute columns, fill summaries, and submit for auto-grading.

## Features
- **Per-student randomized dataset** based on `name + code` (seeded with a secret salt).
- Tasks:
  1) Compute **Total Sales** (Unit Price × Quantity)
  2) Lookup **Region Code** from a provided map
  3) Fill a summary table of **Average Unit Price by Category**
  4) Identify the **Top Product** by total sales
- **Auto-grading** with detailed breakdown and final score.
- **Download submission CSV** for record-keeping.
- Instructor preview of the **golden answers**.

## Quick Start

### Option A: Local run
1. Ensure Python 3.10+ is installed.
2. Create a virtual env (optional) and install requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```
4. Open the provided local URL in your browser.

### Option B: Streamlit Community Cloud
1. Push these files to a GitHub repository.
2. Create a new Streamlit app and point to `app.py`.
3. Set **no secrets required** (optional).

## Instructor Notes
- Change `SECRET_SALT` in `app.py` to rotate per-student keys and discourage answer sharing.
- You can hide the "golden answers" panel during live exams (toggle in sidebar).
- To add more tasks (dates, text functions, pivot-like summaries), copy the pattern used in `grade(...)`.

## What this is not
- This is not a full Excel formula engine. Students reason like Excel users but enter values directly.
- If you want real formula parsing, consider integrating a JS spreadsheet component (e.g., Handsontable) and build formula checks server-side.

## Customization Ideas
- Add **pass mark** logic and show a certificate when passed.
- Save submissions to a database (e.g., Google Sheets API, Supabase) for centralized grading.
- Randomize task parameters (e.g., number of rows, price ranges) per exam session.
