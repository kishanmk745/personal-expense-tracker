import json
from io import BytesIO
from pathlib import Path
from datetime import date
import numpy as np
import pandas as pd
import streamlit as st
import altair as alt
import matplotlib.pyplot as plt
from openpyxl.styles import Font, PatternFill, Alignment

from expense_manager import (
    load_expenses,
    save_expenses,
    add_expense,
    update_expense,
    delete_expense,
    validate_expense,
    CATEGORIES,
    PAYMENT_METHODS
)

from algorithms import (
    UndoStack,
    ExpenseQueue,
    merge_sort,
    linear_search
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
BUDGET_FILE = DATA_DIR / "budgets.json"


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>
/* Premium dark finance dashboard styling */
:root {
    --finance-bg: #0b1220;
    --finance-panel: #111c2e;
    --finance-panel-soft: #16243a;
    --finance-border: rgba(148, 163, 184, 0.16);
    --finance-text: #e5edf8;
    --finance-muted: #91a2b9;
    --finance-accent: #35d0ba;
    --finance-blue: #6ea8fe;
}
.stApp {
    background: radial-gradient(circle at 85% 0%, #172a42 0%, #0b1220 42%, #0b1220 100%);
    color: var(--finance-text);
}
[data-testid="stHeader"] { background: rgba(11, 18, 32, 0.72); }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101b2c 0%, #0c1524 100%);
    border-right: 1px solid var(--finance-border);
}
.block-container { padding-top: 2.2rem; padding-bottom: 2.5rem; max-width: 1500px; }
h1, h2, h3 { color: #f3f7fc !important; letter-spacing: -0.025em; }
p, label, .stCaption { color: #c1ccda; }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17263b, #111c2e);
    border: 1px solid var(--finance-border);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 8px 24px rgba(0,0,0,.16);
}
[data-testid="stMetricLabel"] { color: var(--finance-muted) !important; }
[data-testid="stMetricValue"] { color: #f4f8ff !important; font-weight: 700; }
[data-testid="stMetricDelta"] { color: var(--finance-accent) !important; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--finance-border); }
.stTabs [data-baseweb="tab"] { background: #121f32; border-radius: 10px 10px 0 0; padding: 12px 16px; }
.stTabs [aria-selected="true"] { background: #1b3049 !important; color: #6ee7d3 !important; }
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
    border-radius: 10px; border: 1px solid rgba(53,208,186,.35);
    background: linear-gradient(100deg, #147e78, #176c91); color: white;
    font-weight: 650; transition: all .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover { border-color: #5eead4; color: white; transform: translateY(-1px); }
[data-testid="stDataFrame"], [data-testid="stTable"] { border: 1px solid var(--finance-border); border-radius: 12px; overflow: hidden; }
[data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--finance-border) !important; }
hr { border-color: var(--finance-border) !important; }
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, textarea {
    background-color: #121f32 !important; border-color: #2a3b52 !important;
}
small { color: var(--finance-muted); }
.finance-eyebrow { color: #5eead4; font-size: .78rem; font-weight: 750; letter-spacing: .16em; text-transform: uppercase; }
.finance-subtitle { color: #9fb0c5; font-size: 1rem; margin-top: -.45rem; }
.finance-panel {
    background: linear-gradient(145deg, rgba(23,38,59,.95), rgba(16,28,46,.95));
    border: 1px solid var(--finance-border);
    border-radius: 16px;
    padding: 18px 20px;
}
.insight-card {
    background: linear-gradient(145deg, #152438, #0f1929);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-left: 4px solid #35d0ba;
    border-radius: 14px;
    padding: 16px 18px;
    height: 100%;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}
.insight-card.blue { border-left-color: #6ea8fe; }
.insight-card.purple { border-left-color: #a78bfa; }
.insight-card.amber { border-left-color: #fbbf24; }
.insight-card.emerald { border-left-color: #34d399; }
.insight-label {
    color: #91a2b9;
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 6px;
}
.insight-value {
    color: #f3f7fc;
    font-size: 1.22rem;
    font-weight: 750;
    margin-bottom: 4px;
    line-height: 1.25;
}
.insight-sub {
    color: #9fb0c5;
    font-size: 0.84rem;
    line-height: 1.35;
}
.budget-card {
    background: linear-gradient(145deg, #152438, #101b2c);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 12px;
}
.budget-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}
.budget-title {
    color: #f3f7fc;
    font-weight: 700;
    font-size: 1rem;
}
.budget-badge {
    font-size: 0.76rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
}
.badge-ok { background: rgba(53, 208, 186, 0.16); color: #5eead4; border: 1px solid rgba(53, 208, 186, 0.35); }
.badge-warn { background: rgba(251, 191, 36, 0.16); color: #fcd34d; border: 1px solid rgba(251, 191, 36, 0.35); }
.badge-over { background: rgba(248, 113, 113, 0.18); color: #fca5a5; border: 1px solid rgba(248, 113, 113, 0.4); }
.budget-bar-bg {
    width: 100%;
    height: 10px;
    background: #0b1220;
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.14);
    margin-bottom: 8px;
}
.budget-bar-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.3s ease;
}
.budget-meta {
    display: flex;
    justify-content: space-between;
    color: #9fb0c5;
    font-size: 0.85rem;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SESSION STATE & BUDGET PERSISTENCE
# ==========================================

if "flash_message" not in st.session_state:
    st.session_state.flash_message = None

if "undo_stack" not in st.session_state:
    st.session_state.undo_stack = UndoStack()

if "expense_queue" not in st.session_state:
    st.session_state.expense_queue = ExpenseQueue()


def load_budgets():
    """Load monthly and category budgets from data/budgets.json safely."""
    default_budgets = {
        "monthly_budget": 0.0,
        "category_budgets": {cat: 0.0 for cat in CATEGORIES}
    }
    if not BUDGET_FILE.exists():
        return default_budgets

    try:
        with open(BUDGET_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        monthly = float(data.get("monthly_budget", 0.0) or 0.0)
        saved_cats = data.get("category_budgets", {})
        cat_budgets = {
            cat: float(saved_cats.get(cat, 0.0) or 0.0)
            for cat in CATEGORIES
        }
        return {
            "monthly_budget": max(0.0, monthly),
            "category_budgets": cat_budgets
        }
    except Exception:
        return default_budgets


def save_budgets(monthly_budget, category_budgets):
    """Save monthly and category budgets to data/budgets.json."""
    payload = {
        "monthly_budget": round(max(0.0, float(monthly_budget)), 2),
        "category_budgets": {
            cat: round(max(0.0, float(category_budgets.get(cat, 0.0))), 2)
            for cat in CATEGORIES
        }
    }
    with open(BUDGET_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================

def save_undo_state(action):

    previous_data = load_expenses()

    st.session_state.undo_stack.push(
        action,
        previous_data
    )


def remove_failed_undo():

    stack = st.session_state.undo_stack

    if not stack.is_empty():
        stack.pop()


def process_undo():

    stack = st.session_state.undo_stack

    if stack.is_empty():
        return False

    previous_action = stack.pop()

    save_expenses(previous_action["data"])

    st.session_state.flash_message = (
        f"{previous_action['action']} operation "
        "undone successfully!"
    )

    return True


def prepare_expenses(df):

    df = df.copy()

    if not df.empty:

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        df = df.dropna(
            subset=["amount", "date"]
        )

    return df


def build_styled_excel(df):
    """Build a styled Excel (.xlsx) workbook in memory with ₹ currency and auto-fit columns."""
    export_df = df.copy()
    if "date" in export_df.columns:
        export_df["date"] = pd.to_datetime(export_df["date"]).dt.strftime("%Y-%m-%d")

    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="Expenses")
        ws = writer.sheets["Expenses"]

        header_fill = PatternFill(start_color="147E78", end_color="147E78", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=11)

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        amount_col_idx = None
        if "amount" in export_df.columns:
            amount_col_idx = list(export_df.columns).index("amount") + 1

        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                if amount_col_idx and cell.column == amount_col_idx:
                    cell.number_format = "₹#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
                else:
                    cell.alignment = Alignment(horizontal="left")

        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max(max_len + 4, 14)

    return output.getvalue()


def compute_numpy_daily_stats(df):
    """Calculate average daily expenditure using NumPy across active spending days."""
    if df.empty:
        return 0.0, 0.0, 0

    daily_totals = (
        df.groupby(df["date"].dt.date)["amount"]
        .sum()
        .to_numpy(dtype=float)
    )
    avg_daily = float(np.mean(daily_totals)) if daily_totals.size > 0 else 0.0
    max_daily = float(np.max(daily_totals)) if daily_totals.size > 0 else 0.0
    return avg_daily, max_daily, int(daily_totals.size)


def style_dark_chart(chart):
    """Apply consistent transparent dark-navy styling to Altair charts."""
    return (
        chart
        .configure(background="transparent")
        .configure_view(strokeWidth=0, fill="transparent")
        .configure_axis(
            domainColor="#2a3b52",
            gridColor="rgba(148, 163, 184, 0.12)",
            tickColor="#2a3b52",
            labelColor="#91a2b9",
            titleColor="#c1ccda",
            labelFontSize=12,
            titleFontSize=12,
            labelLimit=180
        )
        .configure_legend(
            labelColor="#c1ccda",
            titleColor="#f3f7fc"
        )
    )


def build_periodic_trend_chart(df, granularity="Daily"):
    """Build Daily, Weekly, or Monthly spending trend chart using Altair."""
    trend_df = df.copy()

    if granularity == "Daily":
        grouped = (
            trend_df.groupby(trend_df["date"].dt.date, as_index=False)["amount"]
            .sum()
            .rename(columns={"date": "sort_key"})
            .sort_values("sort_key")
        )
        grouped["label"] = pd.to_datetime(grouped["sort_key"]).dt.strftime("%b %d")
        x_title = "Day"
    elif granularity == "Weekly":
        trend_df["week_period"] = trend_df["date"].dt.to_period("W")
        grouped = (
            trend_df.groupby("week_period", as_index=False)["amount"]
            .sum()
            .sort_values("week_period")
        )
        grouped["label"] = grouped["week_period"].apply(
            lambda p: p.start_time.strftime("%b %d")
        )
        x_title = "Week Starting"
    else:
        trend_df["month_period"] = trend_df["date"].dt.to_period("M").astype(str)
        grouped = (
            trend_df.groupby("month_period", as_index=False)["amount"]
            .sum()
            .rename(columns={"month_period": "label"})
            .sort_values("label")
        )
        x_title = "Month"

    grouped["amount_fmt"] = grouped["amount"].map(lambda v: f"₹{v:,.2f}")
    rotate_angle = -35 if len(grouped) > 10 else 0

    base = alt.Chart(grouped).encode(
        x=alt.X(
            "label:N",
            sort=None,
            title=x_title,
            axis=alt.Axis(labelAngle=rotate_angle)
        ),
        y=alt.Y(
            "amount:Q",
            title="Amount (₹)",
            axis=alt.Axis(format=",.0f")
        ),
        tooltip=[
            alt.Tooltip("label:N", title=x_title),
            alt.Tooltip("amount_fmt:N", title="Total Spent")
        ]
    )

    area = base.mark_area(
        line={"color": "#35d0ba", "width": 2.5},
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(53, 208, 186, 0.38)", offset=0),
                alt.GradientStop(color="rgba(53, 208, 186, 0.02)", offset=1),
            ],
            x1=1, x2=1, y1=0, y2=1
        )
    )

    points = base.mark_circle(
        color="#5eead4",
        size=65,
        opacity=0.95
    )

    chart = (area + points).properties(height=280)
    return style_dark_chart(chart)


def build_horizontal_bar_chart(df, group_col, bar_color, label_title):
    """Build a sorted horizontal bar chart with end-of-bar rupee labels and tooltips."""
    grouped = (
        df.groupby(group_col, as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )
    total_val = grouped["amount"].sum()
    grouped["share"] = (
        (grouped["amount"] / total_val * 100).round(1)
        if total_val > 0 else 0.0
    )
    grouped["amount_fmt"] = grouped["amount"].map(lambda v: f"₹{v:,.0f}")
    grouped["share_fmt"] = grouped["share"].map(lambda v: f"{v:.1f}%")

    max_amt = float(grouped["amount"].max()) if not grouped.empty else 100.0
    x_upper = max_amt * 1.24

    base = alt.Chart(grouped).encode(
        y=alt.Y(
            f"{group_col}:N",
            sort="-x",
            title=None
        ),
        x=alt.X(
            "amount:Q",
            title="Amount (₹)",
            scale=alt.Scale(domain=[0, x_upper]),
            axis=alt.Axis(format=",.0f", grid=True)
        ),
        tooltip=[
            alt.Tooltip(f"{group_col}:N", title=label_title),
            alt.Tooltip("amount_fmt:N", title="Total Spent"),
            alt.Tooltip("share_fmt:N", title="Share")
        ]
    )

    bars = base.mark_bar(
        color=bar_color,
        cornerRadiusTopRight=6,
        cornerRadiusBottomRight=6,
        height=24
    )

    labels = base.mark_text(
        align="left",
        baseline="middle",
        dx=7,
        color="#e5edf8",
        fontSize=12,
        fontWeight=600
    ).encode(
        text="amount_fmt:N"
    )

    chart = (bars + labels).properties(height=260)
    return style_dark_chart(chart)


def build_matplotlib_distribution_figure(df):
    """Create a dark-themed Matplotlib donut chart for category expense distribution."""
    cat_series = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    palette = [
        "#35d0ba", "#6ea8fe", "#a78bfa", "#fbbf24", "#f87171",
        "#34d399", "#38bdf8", "#fb923c", "#94a3b8"
    ]
    colors = [palette[i % len(palette)] for i in range(len(cat_series))]

    fig, ax = plt.subplots(figsize=(5.4, 3.6), dpi=130)
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")

    wedges, _ = ax.pie(
        cat_series.values,
        startangle=140,
        colors=colors,
        wedgeprops={"width": 0.42, "edgecolor": "#0b1220", "linewidth": 2}
    )

    total_amt = float(cat_series.sum())
    ax.text(
        0, 0.06, "Total Spend",
        ha="center", va="center",
        color="#91a2b9", fontsize=9, fontweight="bold"
    )
    ax.text(
        0, -0.14, f"₹{total_amt:,.0f}",
        ha="center", va="center",
        color="#f3f7fc", fontsize=12, fontweight="bold"
    )

    legend_labels = [
        f"{cat} ({val / total_amt * 100:.1f}%)"
        for cat, val in zip(cat_series.index, cat_series.values)
    ]
    legend = ax.legend(
        wedges,
        legend_labels,
        loc="center left",
        bbox_to_anchor=(0.94, 0.5),
        frameon=False,
        fontsize=8.5
    )
    for text in legend.get_texts():
        text.set_color("#c1ccda")

    ax.axis("equal")
    plt.tight_layout()
    return fig


def build_budget_vs_actual_chart(comparison_df):
    """Render grouped horizontal bar chart comparing Budget vs Actual expenditure."""
    melted = comparison_df.melt(
        id_vars=["Item"],
        value_vars=["Budget", "Actual"],
        var_name="Type",
        value_name="Amount"
    )
    melted["Amount_fmt"] = melted["Amount"].map(lambda v: f"₹{v:,.2f}")

    chart = (
        alt.Chart(melted)
        .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5)
        .encode(
            y=alt.Y("Item:N", title=None, sort=None),
            x=alt.X("Amount:Q", title="Amount (₹)", axis=alt.Axis(format=",.0f")),
            yOffset="Type:N",
            color=alt.Color(
                "Type:N",
                scale=alt.Scale(
                    domain=["Budget", "Actual"],
                    range=["#6ea8fe", "#35d0ba"]
                ),
                legend=alt.Legend(orient="top", title=None)
            ),
            tooltip=[
                alt.Tooltip("Item:N", title="Category / Scope"),
                alt.Tooltip("Type:N", title="Metric"),
                alt.Tooltip("Amount_fmt:N", title="Amount")
            ]
        )
        .properties(height=max(180, len(comparison_df) * 52))
    )
    return style_dark_chart(chart)


def render_budget_progress_card(title, spent, limit):
    """Render a styled dark-navy budget progress card with utilization status."""
    pct = (spent / limit * 100) if limit > 0 else 0.0
    capped_pct = min(100.0, max(0.0, pct))
    remaining = limit - spent

    if pct >= 100:
        badge_cls = "badge-over"
        badge_text = f"Exceeded ({pct:.1f}%)"
        fill_color = "#f87171"
        rem_text = f"Overspent by ₹{abs(remaining):,.2f}"
    elif pct >= 80:
        badge_cls = "badge-warn"
        badge_text = f"Approaching ({pct:.1f}%)"
        fill_color = "#fbbf24"
        rem_text = f"Savings / Left: ₹{remaining:,.2f}"
    else:
        badge_cls = "badge-ok"
        badge_text = f"On Track ({pct:.1f}%)"
        fill_color = "#35d0ba"
        rem_text = f"Savings / Left: ₹{remaining:,.2f}"

    st.markdown(f"""
    <div class="budget-card">
        <div class="budget-header">
            <span class="budget-title">{title}</span>
            <span class="budget-badge {badge_cls}">{badge_text}</span>
        </div>
        <div class="budget-bar-bg">
            <div class="budget-bar-fill" style="width: {capped_pct:.1f}%; background: {fill_color};"></div>
        </div>
        <div class="budget-meta">
            <span>Actual: <strong>₹{spent:,.2f}</strong> / Budget: ₹{limit:,.2f}</span>
            <span>{rem_text}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 5. FLASH MESSAGE
# ==========================================

if st.session_state.flash_message:

    st.success(st.session_state.flash_message)

    st.session_state.flash_message = None


# ==========================================
# 6. HEADER
# ==========================================

st.markdown('<div class="finance-eyebrow">PERSONAL FINANCE • CONTROL CENTER</div>', unsafe_allow_html=True)
st.title("💰 Expense Tracker")
st.markdown(
    '<div class="finance-subtitle">A clearer view of your money. Track spending, understand patterns, and stay in control.</div>',
    unsafe_allow_html=True
)
st.caption("PYTHON  ·  STREAMLIT  ·  NUMPY  ·  PANDAS  ·  MATPLOTLIB  ·  ALTAIR  ·  CSV  ·  DATA STRUCTURES")
st.divider()


# ==========================================
# 7. LOAD EXPENSE & BUDGET DATA
# ==========================================

expenses = prepare_expenses(load_expenses())
budgets = load_budgets()
monthly_budget = budgets["monthly_budget"]
category_budgets = budgets["category_budgets"]

total_expenses = (
    float(expenses["amount"].sum())
    if not expenses.empty else 0.0
)

total_transactions = len(expenses)

average_transaction = (
    total_expenses / total_transactions
    if total_transactions > 0 else 0.0
)

avg_daily_spend, max_daily_spend, active_days_count = compute_numpy_daily_stats(expenses)

# Determine active tracking month (current calendar month or latest month in records)
current_month_str = date.today().strftime("%Y-%m")
if not expenses.empty:
    expenses["month_str"] = expenses["date"].dt.to_period("M").astype(str)
    available_months = sorted(expenses["month_str"].unique().tolist(), reverse=True)
    active_month = current_month_str if current_month_str in available_months else available_months[0]
    active_month_expenses = expenses[expenses["month_str"] == active_month]
    active_month_spent = float(active_month_expenses["amount"].sum())
else:
    available_months = [current_month_str]
    active_month = current_month_str
    active_month_expenses = expenses
    active_month_spent = 0.0


# ==========================================
# 8. EXPENSE OVERVIEW, BUDGET VS ACTUAL & INSIGHTS
# ==========================================

st.subheader("📊 Financial Overview")
st.caption("Your spending and NumPy daily expenditure metrics at a glance")

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Total Spending", f"₹{total_expenses:,.2f}")
with col2:
    st.metric("Transactions", f"{total_transactions:,}")
with col3:
    st.metric("Avg. Transaction", f"₹{average_transaction:,.2f}")
with col4:
    st.metric(
        "Avg. Daily Spend",
        f"₹{avg_daily_spend:,.2f}",
        delta=f"Across {active_days_count} active days"
    )
with col5:
    if monthly_budget > 0:
        monthly_savings = monthly_budget - active_month_spent
        if monthly_savings >= 0:
            st.metric(
                f"Monthly Savings ({active_month})",
                f"₹{monthly_savings:,.2f}",
                delta=f"{(active_month_spent / monthly_budget * 100):.1f}% budget used"
            )
        else:
            st.metric(
                f"Overspent ({active_month})",
                f"-₹{abs(monthly_savings):,.2f}",
                delta="Budget exceeded",
                delta_color="inverse"
            )
    else:
        st.metric("Monthly Savings", "Set Budget", delta="Configure in Budgets tab")

# Budget vs. Actual Expenditure & Alerts Section
if monthly_budget > 0 or any(v > 0 for v in category_budgets.values()):
    st.markdown(f"### 🎯 Budget vs. Actual & Savings ({active_month})")

    if monthly_budget > 0:
        monthly_util = (active_month_spent / monthly_budget * 100)
        if monthly_util >= 100:
            st.error(
                f"🚨 Overspending Alert ({active_month}): Actual spend ₹{active_month_spent:,.2f} "
                f"exceeded your ₹{monthly_budget:,.2f} budget by ₹{active_month_spent - monthly_budget:,.2f}!"
            )
        elif monthly_util >= 80:
            st.warning(
                f"⚠️ Budget Warning ({monthly_util:.1f}% used): Only ₹{monthly_budget - active_month_spent:,.2f} "
                f"remaining in your {active_month} budget."
            )

        render_budget_progress_card(
            f"Overall Monthly Budget ({active_month})",
            active_month_spent,
            monthly_budget
        )

    active_cat_limits = {k: v for k, v in category_budgets.items() if v > 0}
    cat_spent_map = (
        active_month_expenses.groupby("category")["amount"].sum().to_dict()
        if not active_month_expenses.empty else {}
    )

    if active_cat_limits:
        cat_cols = st.columns(2)
        for idx, (cat_name, cat_limit) in enumerate(active_cat_limits.items()):
            with cat_cols[idx % 2]:
                render_budget_progress_card(
                    f"{cat_name} Budget",
                    float(cat_spent_map.get(cat_name, 0.0)),
                    cat_limit
                )

    # Explicit Budget vs Actual Comparison Chart & Table
    comp_rows = []
    if monthly_budget > 0:
        comp_rows.append({
            "Item": "Overall Monthly",
            "Budget": monthly_budget,
            "Actual": active_month_spent,
            "Variance (Savings / -Over)": monthly_budget - active_month_spent
        })
    for cat_name, cat_limit in active_cat_limits.items():
        actual_val = float(cat_spent_map.get(cat_name, 0.0))
        comp_rows.append({
            "Item": cat_name,
            "Budget": cat_limit,
            "Actual": actual_val,
            "Variance (Savings / -Over)": cat_limit - actual_val
        })

    if comp_rows:
        comp_df = pd.DataFrame(comp_rows)
        bva_left, bva_right = st.columns([1.3, 1])
        with bva_left:
            st.altair_chart(build_budget_vs_actual_chart(comp_df), width="stretch")
        with bva_right:
            formatted_comp = comp_df.copy()
            for col in ["Budget", "Actual", "Variance (Savings / -Over)"]:
                formatted_comp[col] = formatted_comp[col].map(lambda v: f"₹{v:,.2f}")
            st.dataframe(formatted_comp, width="stretch", hide_index=True)

# Smart Spending Insights (Includes Highest AND Lowest Transactions)
if not expenses.empty:
    st.markdown("### 💡 Smart Spending Insights")

    cat_totals = expenses.groupby("category")["amount"].sum().sort_values(ascending=False)
    top_cat_name = str(cat_totals.index[0])
    top_cat_amt = float(cat_totals.iloc[0])
    top_cat_pct = (top_cat_amt / total_expenses * 100) if total_expenses > 0 else 0.0

    pay_totals = expenses.groupby("payment_method")["amount"].sum().sort_values(ascending=False)
    top_pay_name = str(pay_totals.index[0])
    top_pay_amt = float(pay_totals.iloc[0])
    top_pay_pct = (top_pay_amt / total_expenses * 100) if total_expenses > 0 else 0.0

    highest_row = expenses.sort_values("amount", ascending=False).iloc[0]
    highest_desc = str(highest_row["description"])
    highest_amt = float(highest_row["amount"])
    highest_cat = str(highest_row["category"])

    lowest_row = expenses.sort_values("amount", ascending=True).iloc[0]
    lowest_desc = str(lowest_row["description"])
    lowest_amt = float(lowest_row["amount"])
    lowest_cat = str(lowest_row["category"])

    ins1, ins2, ins3, ins4 = st.columns(4)
    with ins1:
        st.markdown(f"""
        <div class="insight-card">
            <div class="insight-label">Top Category</div>
            <div class="insight-value">{top_cat_name}</div>
            <div class="insight-sub">₹{top_cat_amt:,.2f} ({top_cat_pct:.1f}% of spend)</div>
        </div>
        """, unsafe_allow_html=True)

    with ins2:
        st.markdown(f"""
        <div class="insight-card blue">
            <div class="insight-label">Primary Payment Mode</div>
            <div class="insight-value">{top_pay_name}</div>
            <div class="insight-sub">₹{top_pay_amt:,.2f} ({top_pay_pct:.1f}% of total)</div>
        </div>
        """, unsafe_allow_html=True)

    with ins3:
        st.markdown(f"""
        <div class="insight-card purple">
            <div class="insight-label">Highest Transaction</div>
            <div class="insight-value">₹{highest_amt:,.2f}</div>
            <div class="insight-sub">{highest_desc} ({highest_cat})</div>
        </div>
        """, unsafe_allow_html=True)

    with ins4:
        st.markdown(f"""
        <div class="insight-card emerald">
            <div class="insight-label">Lowest Transaction</div>
            <div class="insight-value">₹{lowest_amt:,.2f}</div>
            <div class="insight-sub">{lowest_desc} ({lowest_cat})</div>
        </div>
        """, unsafe_allow_html=True)

# ------------------------------------------
# ANALYTICS DASHBOARD (DAILY / WEEKLY / MONTHLY + MATPLOTLIB + ALTAIR)
# ------------------------------------------
st.markdown("## 📈 Spending Analytics")
if not expenses.empty:
    # Quick Daily / Weekly / Monthly Average Summary Strip
    daily_grp = expenses.groupby(expenses["date"].dt.date)["amount"].sum()
    weekly_grp = expenses.groupby(expenses["date"].dt.to_period("W"))["amount"].sum()
    monthly_grp = expenses.groupby(expenses["date"].dt.to_period("M"))["amount"].sum()

    p1, p2, p3 = st.columns(3)
    with p1:
        st.metric(
            "Latest Day Spend",
            f"₹{float(daily_grp.iloc[-1]):,.2f}",
            delta=f"NumPy Daily Avg: ₹{avg_daily_spend:,.2f}"
        )
    with p2:
        st.metric(
            "Latest Week Spend",
            f"₹{float(weekly_grp.iloc[-1]):,.2f}",
            delta=f"Weekly Avg: ₹{float(np.mean(weekly_grp.to_numpy())):,.2f}"
        )
    with p3:
        st.metric(
            "Latest Month Spend",
            f"₹{float(monthly_grp.iloc[-1]):,.2f}",
            delta=f"Monthly Avg: ₹{float(np.mean(monthly_grp.to_numpy())):,.2f}"
        )

    chart_left, chart_right = st.columns([1.35, 1])

    with chart_left:
        head_col, toggle_col = st.columns([1.2, 1])
        with head_col:
            st.markdown("### Periodic spending trend")
        with toggle_col:
            trend_granularity = st.radio(
                "View period",
                ["Daily", "Weekly", "Monthly"],
                horizontal=True,
                label_visibility="collapsed"
            )
        trend_chart = build_periodic_trend_chart(expenses, granularity=trend_granularity)
        st.altair_chart(trend_chart, width="stretch")

    with chart_right:
        st.markdown("### Expense distribution (Matplotlib)")
        mpl_fig = build_matplotlib_distribution_figure(expenses)
        st.pyplot(mpl_fig, clear_figure=True)
        plt.close(mpl_fig)

    mid_left, mid_right = st.columns(2)
    with mid_left:
        st.markdown("### Category breakdown")
        cat_chart = build_horizontal_bar_chart(
            expenses,
            group_col="category",
            bar_color="#6ea8fe",
            label_title="Category"
        )
        st.altair_chart(cat_chart, width="stretch")

    with mid_right:
        st.markdown("### Payment methods")
        pay_chart = build_horizontal_bar_chart(
            expenses,
            group_col="payment_method",
            bar_color="#a78bfa",
            label_title="Payment Method"
        )
        st.altair_chart(pay_chart, width="stretch")

    st.markdown("### Recent transactions")
    recent = expenses.sort_values("date", ascending=False).head(5).copy()
    recent["date"] = recent["date"].dt.date
    recent["amount"] = recent["amount"].map(lambda v: f"₹{v:,.2f}")

    desired_cols = [
        "transaction_id",
        "date",
        "description",
        "category",
        "payment_method",
        "amount"
    ]
    available_cols = [c for c in desired_cols if c in recent.columns]
    recent_display = recent[available_cols].rename(columns={
        "transaction_id": "ID",
        "date": "Date",
        "description": "Description",
        "category": "Category",
        "payment_method": "Payment",
        "amount": "Amount"
    })
    st.dataframe(recent_display, width="stretch", hide_index=True)
else:
    st.info("Your analytics will appear here after you add your first expense.")

st.divider()


# ==========================================
# 9. SIDEBAR
# ==========================================

st.sidebar.title("💰 Expense Tracker")

st.sidebar.write(
    "Personal Finance Management System"
)

st.sidebar.divider()

st.sidebar.metric(
    "Total Spending",
    f"₹{total_expenses:,.2f}"
)

st.sidebar.metric(
    "Avg. Daily Spend (NumPy)",
    f"₹{avg_daily_spend:,.2f}"
)

if monthly_budget > 0:
    st.sidebar.metric(
        f"Monthly Savings ({active_month})",
        f"₹{monthly_budget - active_month_spent:,.2f}"
    )

st.sidebar.metric(
    "Transactions",
    total_transactions
)

st.sidebar.metric(
    "Pending Expenses",
    st.session_state.expense_queue.size()
)

st.sidebar.divider()

st.sidebar.subheader("↩️ Undo Operations")

undo_count = st.session_state.undo_stack.size()

st.sidebar.write(
    f"Available undo operations: {undo_count}"
)

if st.sidebar.button(
    "↩️ Undo Last Operation",
    width="stretch",
    disabled=(undo_count == 0)
):

    try:

        if process_undo():
            st.rerun()

    except Exception as e:

        st.sidebar.error(
            f"Undo failed: {e}"
        )

st.sidebar.divider()

st.sidebar.info(
    "Manage expenses, set monthly & category budgets, "
    "search transactions, and process pending expenses."
)


# ==========================================
# 10. APPLICATION TABS
# ==========================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([

    "➕ Add Expense",

    "📋 View & Search",

    "✏️ Update Expense",

    "🗑️ Delete Expense",

    "⏳ Pending Expenses",

    "🎯 Budgets"

])


# ==========================================
# TAB 1: ADD EXPENSE
# ==========================================

with tab1:

    st.subheader("➕ Add New Expense")

    st.write(
        "Enter your transaction details below."
    )

    with st.form("add_expense_form"):

        description = st.text_input(
            "Expense Description",
            placeholder="Example: Lunch, Bus Ticket, Books"
        )

        col1, col2 = st.columns(2)

        with col1:

            expense_date = st.date_input(
                "Expense Date",
                value=date.today(),
                max_value=date.today()
            )

            category = st.selectbox(
                "Expense Category",
                CATEGORIES
            )

        with col2:

            amount = st.number_input(
                "Expense Amount (₹)",
                min_value=0.01,
                value=0.01,
                step=10.0
            )

            payment_method = st.selectbox(
                "Payment Method",
                PAYMENT_METHODS
            )

        submitted = st.form_submit_button(
            "➕ Add Expense",
            width="stretch"
        )

        if submitted:

            try:

                validate_expense(
                    expense_date,
                    description,
                    category,
                    amount,
                    payment_method
                )

                save_undo_state("ADD")

                try:

                    add_expense(
                        expense_date,
                        description,
                        category,
                        amount,
                        payment_method
                    )

                except Exception:
                    remove_failed_undo()
                    raise

                st.session_state.flash_message = (
                    "Expense added successfully!"
                )

                st.rerun()

            except ValueError as e:

                st.error(str(e))

            except Exception as e:

                st.error(
                    f"Something went wrong: {e}"
                )


# ==========================================
# TAB 2: VIEW, SEARCH AND SORT
# ==========================================

with tab2:

    st.subheader("📋 All Expense Transactions")

    current_expenses = prepare_expenses(
        load_expenses()
    )

    if not current_expenses.empty:

        # ----------------------------------
        # LINEAR SEARCH
        # ----------------------------------

        st.markdown("### 🔎 Search Transactions")

        search_value = st.text_input(
            "Search by Transaction ID, Description or Category",
            placeholder="Example: Food, Lunch, T001"
        )

        if search_value.strip():

            search_results = linear_search(
                current_expenses,
                search_value
            )

            st.write(
                f"Matching transactions: {len(search_results)}"
            )

            if search_results:

                search_df = pd.DataFrame(
                    search_results
                )

                search_df["date"] = pd.to_datetime(
                    search_df["date"],
                    errors="coerce"
                ).dt.date

                st.dataframe(
                    search_df,
                    width="stretch",
                    hide_index=True
                )

            else:

                st.warning(
                    "No matching transactions found."
                )

        st.divider()

        # ----------------------------------
        # FILTERS
        # ----------------------------------

        st.markdown("### 🔍 Filter Transactions")

        col1, col2 = st.columns(2)

        with col1:

            selected_categories = st.multiselect(
                "Filter by Category",
                CATEGORIES,
                default=CATEGORIES
            )

        with col2:

            date_range = st.date_input(
                "Filter by Date Range",
                value=(),
                help="Select a start date and end date."
            )

        filtered_expenses = current_expenses.copy()

        filtered_expenses = filtered_expenses[
            filtered_expenses["category"].isin(
                selected_categories
            )
        ]

        if len(date_range) == 2:

            start_date, end_date = date_range

            if start_date > end_date:

                st.error(
                    "Start date cannot be after end date."
                )

                filtered_expenses = filtered_expenses.iloc[0:0]

            else:

                filtered_expenses = filtered_expenses[
                    (
                        filtered_expenses["date"].dt.date
                        >= start_date
                    )
                    &
                    (
                        filtered_expenses["date"].dt.date
                        <= end_date
                    )
                ]

        st.divider()

        # ----------------------------------
        # MERGE SORT
        # ----------------------------------

        st.markdown("### ↕️ Sort Transactions")

        sort_order = st.selectbox(
            "Choose sorting order",
            [
                "Highest Amount First",
                "Lowest Amount First"
            ]
        )

        if not filtered_expenses.empty:

            sorted_records = merge_sort(
                filtered_expenses,
                descending=(
                    sort_order == "Highest Amount First"
                )
            )

            sorted_df = pd.DataFrame(
                sorted_records
            )

            st.markdown("### Transaction Records")

            display_df = sorted_df.copy()

            display_df["date"] = pd.to_datetime(
                display_df["date"]
            ).dt.date

            st.dataframe(
                display_df,
                width="stretch",
                hide_index=True
            )

            st.metric(
                "Filtered Expense Total",
                f"₹{filtered_expenses['amount'].sum():,.2f}"
            )

            # ----------------------------------
            # EXCEL & CSV DOWNLOAD
            # ----------------------------------

            excel_data = build_styled_excel(sorted_df)

            csv_export_df = sorted_df.copy()
            csv_export_df["date"] = pd.to_datetime(
                csv_export_df["date"]
            ).dt.strftime("%Y-%m-%d")
            csv_data = csv_export_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            dl_col1, dl_col2 = st.columns(2)
            with dl_col1:
                st.download_button(
                    "📊 Download Expenses Excel (.xlsx)",
                    data=excel_data,
                    file_name="my_expenses.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    width="stretch"
                )
            with dl_col2:
                st.download_button(
                    "⬇️ Download Expenses CSV",
                    data=csv_data,
                    file_name="my_expenses.csv",
                    mime="text/csv",
                    width="stretch"
                )

        else:

            st.info(
                "No transactions match your selected filters."
            )

    else:

        st.info(
            "No expenses found. Add your first expense!"
        )


# ==========================================
# TAB 3: UPDATE EXPENSE
# ==========================================

with tab3:

    st.subheader("✏️ Update Existing Expense")

    current_expenses = load_expenses()

    if not current_expenses.empty:

        transaction_ids = (
            current_expenses["transaction_id"]
            .astype(str)
            .tolist()
        )

        selected_id = st.selectbox(
            "Select Transaction ID",
            transaction_ids,
            key="update_transaction"
        )

        selected_expense = current_expenses[
            current_expenses["transaction_id"].astype(str)
            == selected_id
        ].iloc[0]

        st.info(
            f"Editing transaction: {selected_id}"
        )

        with st.form("update_expense_form"):

            new_description = st.text_input(
                "Description",
                value=str(
                    selected_expense["description"]
                )
            )

            col1, col2 = st.columns(2)

            with col1:

                new_date = st.date_input(
                    "Expense Date",
                    value=pd.to_datetime(
                        selected_expense["date"]
                    ).date(),
                    max_value=date.today(),
                    key="update_date"
                )

                old_category = str(
                    selected_expense["category"]
                )

                new_category = st.selectbox(
                    "Category",
                    CATEGORIES,
                    index=(
                        CATEGORIES.index(old_category)
                        if old_category in CATEGORIES
                        else 0
                    )
                )

            with col2:

                old_amount = pd.to_numeric(
                    selected_expense["amount"],
                    errors="coerce"
                )

                new_amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.01,
                    value=max(
                        0.01,
                        float(old_amount)
                        if pd.notna(old_amount)
                        else 0.01
                    ),
                    step=10.0
                )

                old_payment = str(
                    selected_expense["payment_method"]
                )

                new_payment = st.selectbox(
                    "Payment Method",
                    PAYMENT_METHODS,
                    index=(
                        PAYMENT_METHODS.index(old_payment)
                        if old_payment in PAYMENT_METHODS
                        else 0
                    )
                )

            update_button = st.form_submit_button(
                "💾 Update Expense",
                width="stretch"
            )

            if update_button:

                try:

                    validate_expense(
                        new_date,
                        new_description,
                        new_category,
                        new_amount,
                        new_payment
                    )

                    save_undo_state("UPDATE")

                    try:

                        update_expense(
                            selected_id,
                            new_date,
                            new_description,
                            new_category,
                            new_amount,
                            new_payment
                        )

                    except Exception:
                        remove_failed_undo()
                        raise

                    st.session_state.flash_message = (
                        "Expense updated successfully!"
                    )

                    st.rerun()

                except ValueError as e:

                    st.error(str(e))

                except Exception as e:

                    st.error(
                        f"Something went wrong: {e}"
                    )

    else:

        st.info(
            "No transactions available to update."
        )


# ==========================================
# TAB 4: DELETE EXPENSE
# ==========================================

with tab4:

    st.subheader("🗑️ Delete Expense Transaction")

    current_expenses = load_expenses()

    if not current_expenses.empty:

        transaction_ids = (
            current_expenses["transaction_id"]
            .astype(str)
            .tolist()
        )

        selected_delete_id = st.selectbox(
            "Select Transaction to Delete",
            transaction_ids,
            key="delete_transaction"
        )

        selected_delete = current_expenses[
            current_expenses["transaction_id"].astype(str)
            == selected_delete_id
        ].iloc[0]

        st.warning(
            "You are about to delete this transaction."
        )

        col1, col2 = st.columns(2)

        with col1:

            st.write(
                "**Description:**",
                selected_delete["description"]
            )

            st.write(
                "**Amount:**",
                f"₹{float(selected_delete['amount']):,.2f}"
            )

        with col2:

            st.write(
                "**Category:**",
                selected_delete["category"]
            )

            st.write(
                "**Payment Method:**",
                selected_delete["payment_method"]
            )

        st.divider()

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this transaction.",
            key="confirm_delete"
        )

        if st.button(
            "🗑️ Delete Expense",
            type="primary",
            width="stretch"
        ):

            if confirm_delete:

                try:

                    save_undo_state("DELETE")

                    try:

                        delete_expense(
                            selected_delete_id
                        )

                    except Exception:
                        remove_failed_undo()
                        raise

                    st.session_state.flash_message = (
                        "Expense deleted successfully!"
                    )

                    st.rerun()

                except ValueError as e:

                    st.error(str(e))

                except Exception as e:

                    st.error(
                        f"Something went wrong: {e}"
                    )

            else:

                st.warning(
                    "Please confirm before deleting."
                )

    else:

        st.info(
            "No transactions available to delete."
        )


# ==========================================
# TAB 5: PENDING EXPENSE QUEUE
# ==========================================

with tab5:

    st.subheader("⏳ Pending Expense Processing")

    st.write(
        "Pending expenses are processed using "
        "FIFO (First In, First Out)."
    )

    expense_queue = st.session_state.expense_queue

    # --------------------------------------
    # ADD PENDING EXPENSE
    # --------------------------------------

    st.markdown("### ➕ Add to Queue")

    with st.form("pending_expense_form"):

        pending_description = st.text_input(
            "Expense Description",
            placeholder="Example: Lunch, Books"
        )

        col1, col2 = st.columns(2)

        with col1:

            pending_date = st.date_input(
                "Expense Date",
                value=date.today(),
                max_value=date.today(),
                key="pending_date"
            )

            pending_category = st.selectbox(
                "Category",
                CATEGORIES,
                key="pending_category"
            )

        with col2:

            pending_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=0.01,
                step=10.0,
                key="pending_amount"
            )

            pending_payment = st.selectbox(
                "Payment Method",
                PAYMENT_METHODS,
                key="pending_payment"
            )

        add_pending = st.form_submit_button(
            "Add to Pending Queue",
            width="stretch"
        )

        if add_pending:

            try:

                validate_expense(
                    pending_date,
                    pending_description,
                    pending_category,
                    pending_amount,
                    pending_payment
                )

                expense_queue.enqueue({

                    "date": str(pending_date),

                    "description": pending_description.strip(),

                    "category": pending_category,

                    "amount": float(pending_amount),

                    "payment_method": pending_payment

                })

                st.session_state.flash_message = (
                    "Expense added to pending queue!"
                )

                st.rerun()

            except ValueError as e:

                st.error(str(e))

    st.divider()

    # --------------------------------------
    # QUEUE INFORMATION
    # --------------------------------------

    st.markdown("### 📋 Queue Information")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Pending Transactions",
            expense_queue.size()
        )

    with col2:

        st.metric(
            "Queue Status",
            "Waiting" if not expense_queue.is_empty()
            else "Empty"
        )

    pending_records = expense_queue.display()

    if pending_records:

        st.dataframe(
            pd.DataFrame(pending_records),
            width="stretch",
            hide_index=True
        )

        st.info(
            "The oldest pending transaction is processed first."
        )

        # ----------------------------------
        # PROCESS NEXT EXPENSE
        # ----------------------------------

        if st.button(
            "▶️ Process Next Expense",
            width="stretch"
        ):

            next_expense = expense_queue.front()

            try:

                validate_expense(
                    next_expense["date"],
                    next_expense["description"],
                    next_expense["category"],
                    next_expense["amount"],
                    next_expense["payment_method"]
                )

                save_undo_state("QUEUE ADD")

                try:

                    add_expense(
                        next_expense["date"],
                        next_expense["description"],
                        next_expense["category"],
                        next_expense["amount"],
                        next_expense["payment_method"]
                    )

                except Exception:
                    remove_failed_undo()
                    raise

                expense_queue.dequeue()

                st.session_state.flash_message = (
                    "Pending expense processed successfully!"
                )

                st.rerun()

            except ValueError as e:

                st.error(str(e))

            except Exception as e:

                st.error(
                    f"Unable to process expense: {e}"
                )

        # ----------------------------------
        # CLEAR QUEUE
        # ----------------------------------

        if st.button(
            "🗑️ Clear Pending Queue",
            width="stretch"
        ):

            st.session_state.expense_queue = ExpenseQueue()

            st.session_state.flash_message = (
                "Pending queue cleared."
            )

            st.rerun()

    else:

        st.info(
            "Your pending expense queue is empty."
        )


# ==========================================
# TAB 6: MONTHLY & CATEGORY BUDGETS
# ==========================================

with tab6:

    st.subheader("🎯 Budget Management")
    st.write(
        "Set your overall monthly spending limit and optional category budgets. "
        "Set any value to 0 to disable that limit."
    )

    with st.form("budget_settings_form"):
        st.markdown("### Overall Monthly Budget")
        new_monthly_budget = st.number_input(
            "Monthly Spending Limit (₹)",
            min_value=0.0,
            value=float(monthly_budget),
            step=500.0,
            help="Triggers a warning at 80% utilization and an alert at 100%."
        )

        st.divider()
        st.markdown("### Category-Wise Monthly Budgets")

        updated_cat_budgets = {}
        cat_form_cols = st.columns(2)
        for idx, cat in enumerate(CATEGORIES):
            with cat_form_cols[idx % 2]:
                updated_cat_budgets[cat] = st.number_input(
                    f"{cat} Limit (₹)",
                    min_value=0.0,
                    value=float(category_budgets.get(cat, 0.0)),
                    step=100.0,
                    key=f"budget_input_{cat}"
                )

        save_budget_btn = st.form_submit_button(
            "💾 Save Budget Settings",
            width="stretch"
        )

        if save_budget_btn:
            allocated_total = sum(updated_cat_budgets.values())
            save_budgets(new_monthly_budget, updated_cat_budgets)
            if new_monthly_budget > 0 and allocated_total > new_monthly_budget:
                st.session_state.flash_message = (
                    f"Budgets saved! Note: Sum of category budgets (₹{allocated_total:,.2f}) "
                    f"exceeds your overall monthly limit (₹{new_monthly_budget:,.2f})."
                )
            else:
                st.session_state.flash_message = "Budget settings saved successfully!"
            st.rerun()


# ==========================================
# 11. FOOTER
# ==========================================

st.divider()

st.caption(
    "Personal Expense Tracker and Financial Analytics | "
    "Python • Streamlit • NumPy • Pandas • Matplotlib • CSV"
)

st.caption(
    "Developed as a Samsung SIC Training Hackathon Project."
)