from html import escape
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from data_explorer import show_data_explorer


PROJECT_DIR = Path(__file__).resolve().parent
REPORTS_DIR = PROJECT_DIR / "reports"
SAMPLE_CSV = PROJECT_DIR / "data" / "dashboard_sample.csv"
REQUIRED_COLUMNS = ("Product", "Category", "Sales", "Quantity", "Region")
GROUP_COLUMNS = ("Product", "Category", "Region")


def load_sales(source):
    sales = pd.read_csv(
        source, encoding="utf-8-sig", keep_default_na=False,
        dtype=dict.fromkeys(REQUIRED_COLUMNS, "string"),
    )
    sales.columns = sales.columns.str.strip()
    missing = [column for column in REQUIRED_COLUMNS if column not in sales.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}.")
    if sales.columns.duplicated().any():
        raise ValueError("Use a different name for each CSV column.")
    if sales.empty:
        raise ValueError("The CSV has a header but no sales rows.")

    for column in GROUP_COLUMNS:
        sales[column] = sales[column].astype("string").str.strip()
        if sales[column].fillna("").eq("").any():
            raise ValueError(f"Fill the blank values in {column}.")

    for column in ("Sales", "Quantity"):
        numbers = pd.to_numeric(sales[column], errors="coerce")
        if numbers.isna().any() or numbers.isin([float("inf"), float("-inf")]).any():
            raise ValueError(f"Use a number in every {column} cell.")
        sales[column] = numbers

    return sales


def sales_by(sales, dimension):
    return (
        sales.groupby(dimension, as_index=False)["Sales"]
        .sum()
        .sort_values(["Sales", dimension], ascending=[False, True])
    )


def sales_chart(totals, dimension, color):
    return (
        alt.Chart(totals)
        .mark_bar(color=color, cornerRadiusEnd=3)
        .encode(
            x=alt.X("Sales:Q", title="Sales value", axis=alt.Axis(format="~s")),
            y=alt.Y(f"{dimension}:N", sort=totals[dimension].tolist(), title=None,
                    axis=alt.Axis(labelLimit=235)),
            tooltip=[alt.Tooltip(f"{dimension}:N"), alt.Tooltip("Sales:Q", format=",.2f")],
        )
        .properties(height=max(145, 30 * len(totals)))
        .configure_view(stroke=None)
    )


def show_metric(column, label, value, size=28):
    with column.container(border=True, height=115):
        st.caption(label)
        st.html(
            f'<div style="font-size:{size}px;font-weight:650;line-height:1.2;'
            f'overflow-wrap:anywhere">{escape(value)}</div>'
        )


def show_ai_report(report_path, filtered):
    dataset_name = report_path.stem.removesuffix("_validated")
    insights_path = report_path.with_name(f"{dataset_name}_ai_insights.txt")
    with st.container(border=True):
        st.subheader("AI business update")
        try:
            insights = insights_path.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            insights = ""

        if not insights:
            st.caption("The watcher has yet to save an AI update for this report.")
            return

        st.html(f'<div style="white-space:pre-wrap;overflow-wrap:anywhere">{escape(insights)}</div>')
        if filtered:
            st.caption("This saved update covers the full dataset. The charts reflect your filters.")


st.set_page_config(page_title="Data Explorer", page_icon="📊", layout="wide")
workspace = st.sidebar.radio("Workspace", ("Data Explorer", "Sales Dashboard"), key="workspace")
if workspace == "Data Explorer":
    show_data_explorer()
    st.stop()

st.title("Sales Dashboard")
st.caption("Explore sales by product, region and category.")

reports = sorted(REPORTS_DIR.glob("*_validated.csv"), key=lambda path: path.name.casefold())
sources = ("Project reports", "Upload a CSV", "Sample data")
report_path = None
with st.sidebar:
    st.header("Data")
    source = st.radio("Source", sources, index=0 if reports else 2, key="source")

    if source == "Project reports":
        st.button("Refresh reports", help="Check for CSVs saved by the watcher.")
        if not reports:
            st.info("Run watch_sales.py and put a sales CSV in inbox/. Then click Refresh reports.")
            st.stop()
        report_path = st.selectbox("Report", reports, format_func=lambda path: path.name)
        csv_source = report_path
        dataset_name = report_path.stem.removesuffix("_validated")
    elif source == "Upload a CSV":
        csv_source = st.file_uploader("Sales CSV", type="csv")
        if csv_source is None:
            st.info("Select a CSV with Product, Category, Sales, Quantity and Region columns.")
            st.stop()
        dataset_name = csv_source.name
    else:
        csv_source = SAMPLE_CSV
        dataset_name = "Online Retail sample"

try:
    sales = load_sales(csv_source)
except (OSError, ValueError) as error:
    st.error(f"Could not open this CSV. {error}")
    st.stop()

with st.sidebar:
    st.header("Filters")
    regions = st.multiselect("Region", sorted(sales["Region"].unique()), placeholder="All regions")
    categories = st.multiselect("Category", sorted(sales["Category"].unique()), placeholder="All categories")

view = sales
if regions:
    view = view[view["Region"].isin(regions)]
if categories:
    view = view[view["Category"].isin(categories)]

st.caption(f"{dataset_name}  ·  {len(view):,} of {len(sales):,} sales rows")
if view.empty:
    st.info("No sales match these filters. Select a different region or category.")
    st.stop()

by_product = sales_by(view, "Product")
by_region = sales_by(view, "Region")
by_category = sales_by(view, "Category")

charts_tab, data_tab = st.tabs(["Overview", "Sales rows"])
with charts_tab:
    total_col, units_col, product_col, region_col = st.columns([1, 1, 1.55, 1.15])
    show_metric(total_col, "Total sales", f"{view['Sales'].sum():,.2f}")
    units = f"{view['Quantity'].sum():,.2f}".rstrip("0").rstrip(".")
    show_metric(units_col, "Units sold", units)
    show_metric(product_col, "Top product by sales", by_product.iloc[0]["Product"], size=21)
    show_metric(region_col, "Top region by sales", by_region.iloc[0]["Region"], size=21)

    region_panel, category_panel = st.columns(2)
    with region_panel.container(border=True):
        st.subheader("Sales by region")
        st.altair_chart(sales_chart(by_region.head(10), "Region", "#247F68"), width="stretch")
        if len(by_region) > 10:
            st.caption(f"Top 10 of {len(by_region):,} regions by sales.")
    with category_panel.container(border=True):
        st.subheader("Sales by category")
        st.altair_chart(sales_chart(by_category.head(10), "Category", "#536DAD"), width="stretch")
        if len(by_category) > 10:
            st.caption(f"Top 10 of {len(by_category):,} categories by sales.")

    with st.container(border=True):
        st.subheader("Top products by sales")
        st.altair_chart(sales_chart(by_product.head(10), "Product", "#247F68"), width="stretch")

    if report_path is not None:
        show_ai_report(report_path, bool(regions or categories))

with data_tab:
    st.dataframe(view, hide_index=True, width="stretch")
