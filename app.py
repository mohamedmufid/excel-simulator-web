
import streamlit as st
import pandas as pd
import numpy as np
import hashlib, random, string

st.set_page_config(page_title="Excel Simulator – Browser", page_icon="🧪", layout="wide")

# ==========================
# Utilities
# ==========================
SECRET_SALT = "v1fm-edu-salt-2025"  # change this to rotate answer keys
TOL = 0.01

def seed_from_student(name: str, code: str) -> int:
    base = (name.strip() + "|" + code.strip() + "|" + SECRET_SALT).lower()
    h = hashlib.sha256(base.encode("utf-8")).hexdigest()
    return int(h[:8], 16)

@st.cache_data(show_spinner=False)
def make_dataset(seed: int):
    rng = random.Random(seed)
    products = [f"Prod-{i:02d}" for i in range(1, 21)]
    categories = ["Electronics", "Office", "Home", "Accessories"]
    regions = ["Riyadh", "Jeddah", "Dammam", "Makkah", "Madinah"]
    rows = []
    for p in products:
        cat = rng.choice(categories)
        price = round(rng.uniform(15, 250), 2)
        qty = rng.randint(5, 300)
        reg = rng.choice(regions)
        rows.append([p, cat, price, qty, reg])
    df = pd.DataFrame(rows, columns=["Product","Category","Unit Price","Quantity","Region"])
    # region code map
    reg_map = {r: f"{r[:2].upper()}{i+1:02d}" for i, r in enumerate(regions)}
    return df, reg_map, categories

def grade(df_student: pd.DataFrame, df_gold: pd.DataFrame, reg_map: dict,
          avg_table_student: pd.DataFrame, top_product_student: str):
    report = []
    n = len(df_gold)
    # 1) Total Sales
    correct_ts = 0
    for i in range(n):
        a = df_student.loc[i, "Total Sales"]
        g = df_gold.loc[i, "Total Sales"]
        try:
            if abs(float(a) - float(g)) <= 0.01:
                correct_ts += 1
        except Exception:
            pass
    report.append(("Total Sales rows correct", n, correct_ts))

    # 2) Region Code
    correct_rc = 0
    for i in range(n):
        a = str(df_student.loc[i, "Region Code"]).strip()
        g = str(df_gold.loc[i, "Region Code"]).strip()
        if a == g and a != "":
            correct_rc += 1
    report.append(("Region Code rows correct", n, correct_rc))

    # 3) Average Unit Price by Category (within tolerance)
    cats = sorted(set(df_gold["Category"].unique().tolist()))
    correct_avg = 0
    for c in cats:
        try:
            a = float(avg_table_student.loc[avg_table_student["Category"]==c, "Avg Unit Price"].values[0])
            g = float(df_gold.loc[df_gold["Category"]==c, "Unit Price"].mean())
            if abs(a - g) <= 0.01:
                correct_avg += 1
        except Exception:
            pass
    report.append(("Avg Unit Price by Category", len(cats), correct_avg))

    # 4) Top Product exact match
    # gold top product
    idx = df_gold["Total Sales"].idxmax()
    gold_top = df_gold.loc[idx, "Product"]
    correct_top = 1 if str(top_product_student).strip() == str(gold_top) else 0
    report.append(("Top Product (exact match)", 1, correct_top))

    total_items = sum(x[1] for x in report)
    total_correct = sum(x[2] for x in report)
    score = 0 if total_items == 0 else total_correct / total_items
    return report, score, gold_top

# ==========================
# Sidebar: teacher controls
# ==========================
with st.sidebar:
    st.header("Instructor Controls")
    st.caption("Optional settings for exam generation.")
    show_key = st.checkbox("Show golden answers (for instructors)", value=False)
    st.markdown("---")
    st.caption("Rotate the secret salt in code to refresh answer keys.")

st.title("🧪 Excel Simulator – Browser-based Test")
st.write("Students: fill your details, complete tasks, and press **Grade my work**.")

# ==========================
# Student info and dataset
# ==========================
colA, colB, colC = st.columns([1.2,1,1])
with colA:
    name = st.text_input("Your Name", "")
with colB:
    student_code = st.text_input("Student Code / ID", "")
with colC:
    st.write(" ")  # spacing
    start_btn = st.button("🎬 Start / Refresh Test", type="primary")

if name and student_code:
    seed = seed_from_student(name, student_code)
else:
    seed = seed_from_student("demo", "0000")

if start_btn and name and student_code:
    st.success("Test initialized! Your dataset is locked to your name + code.")

df_base, region_code_map, categories = make_dataset(seed)

# ==========================
# Task 0: Data (read-only)
# ==========================
with st.expander("Task 0 – Dataset (read-only)", expanded=True):
    st.write("You will use this dataset to complete the tasks.")
    st.dataframe(df_base, use_container_width=True, hide_index=True)

# Build golden reference (not shown to students)
df_gold = df_base.copy()
df_gold["Total Sales"] = df_gold["Unit Price"] * df_gold["Quantity"]
df_gold["Region Code"] = df_gold["Region"].map(region_code_map)

# ==========================
# Task 1 & 2: Compute columns (Excel-style thinking)
# ==========================
st.subheader("Task 1 & 2 – Compute Columns")
st.caption("Add **Total Sales** (Unit Price × Quantity) and **Region Code** using the map.")

editable = df_base.copy()
editable["Notes"] = ""
editable["Total Sales"] = ""  # student to fill
editable["Region Code"] = ""  # student to fill

edited = st.data_editor(
    editable,
    use_container_width=True,
    num_rows="fixed",
    hide_index=True,
    column_config={
        "Total Sales": st.column_config.NumberColumn(format="%.2f"),
        "Unit Price": st.column_config.NumberColumn(format="%.2f"),
        "Quantity": st.column_config.NumberColumn(format="%d"),
    }
)

# ==========================
# Task 3: Average Unit Price by Category
# ==========================
st.subheader("Task 3 – Average Unit Price by Category")
left, right = st.columns([1,1])
with left:
    st.write("Enter your calculated averages:")
    avg_tbl = pd.DataFrame({"Category": sorted(categories), "Avg Unit Price": ["" for _ in categories]})
    avg_tbl = st.data_editor(
        avg_tbl,
        use_container_width=True,
        num_rows="fixed",
        hide_index=True,
        column_config={"Avg Unit Price": st.column_config.NumberColumn(format="%.2f")}
    )
with right:
    st.write("Reference (description only):")
    st.markdown("- Use **AVERAGEIF logic** over *Unit Price* grouped by *Category*.")
    st.markdown("- Round to 2 decimals. Tolerance ±0.01.")

# ==========================
# Task 4: Top Product by Total Sales
# ==========================
st.subheader("Task 4 – Top Product")
top_product = st.text_input("Which product has the highest Total Sales?", "")

# ==========================
# Grading
# ==========================
grade_btn = st.button("✅ Grade my work", type="primary")
if grade_btn:
    rep, score, gold_top = grade(edited, df_gold, region_code_map, avg_tbl, top_product)
    st.markdown("### Results")
    t_items = 0
    t_correct = 0
    for title, items, correct in rep:
        t_items += items
        t_correct += correct
        st.write(f"- **{title}**: {correct} / {items}")
    st.success(f"**Final Score: {t_correct} / {t_items} = {score:.0%}**")

    # Download submission
    sub = {
        "name": name, "student_code": student_code, "score": score,
        "details": rep,
        "top_product_student": top_product,
        "top_product_correct": gold_top
    }
    sub_df = edited.copy()
    sub_df["__name"] = name
    sub_df["__student_code"] = student_code
    sub_df["__score"] = score
    st.download_button(
        "⬇️ Download my submission (CSV)",
        data=sub_df.to_csv(index=False).encode("utf-8"),
        file_name=f"submission_{name.replace(' ','_')}.csv",
        mime="text/csv"
    )

    if st.session_state.get("show_key_perm", False) or st.session_state.get("from_teacher", False) or """ + ("True" if False else "False") + """:
        pass

    if st.session_state.get("show_key_perm", False) or """ + ("True" if False else "False") + """:
        pass

if st.sidebar.checkbox("Show golden answers (preview)", value=False) and (True if st.session_state.get("show_key_perm", False) else True):
    st.markdown("### 🗝️ Golden Answers (Instructor Preview)")
    st.dataframe(df_gold, use_container_width=True, hide_index=True)
    # Show gold averages
    gold_avgs = df_gold.groupby("Category", as_index=False)["Unit Price"].mean().rename(columns={"Unit Price":"Avg Unit Price"})
    st.dataframe(gold_avgs, use_container_width=True, hide_index=True)
    st.info("Tip: Hide this during live exams.")

st.markdown("---")
st.caption("Built with Streamlit. Rotate SECRET_SALT to change per-student answer keys.")
