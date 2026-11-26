import argparse
from pathlib import Path

import pandas as pd
from sales_ai import save_sales_ai_insights

def load_dataset(path):
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() == ".xlsx":
        return pd.read_excel(path)
    raise ValueError("Choose a CSV or XLSX file.")


def validate_dataset(sales):
    required = ["Product", "Category", "Sales", "Quantity", "Region"]
    missing = [column for column in required if column not in sales]

    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    if sales.empty:
        raise ValueError("The file has headers but no sales rows.")

    for column in ["Product", "Category", "Region"]:
        sales[column] = sales[column].astype("string").str.strip()
        if sales[column].fillna("").eq("").any():
            raise ValueError(f"{column} contains blank values.")

    for column in ["Sales", "Quantity"]:
        numbers = pd.to_numeric(sales[column], errors="coerce")
        if numbers.isna().any() or numbers.isin([float("inf"), float("-inf")]).any():
            raise ValueError(f"{column} contains missing or invalid numbers.")
        sales[column] = numbers

    if sales.duplicated().any():
        raise ValueError("The file contains duplicate rows.")


def sales_analysis_report(sales):
    return {
        "Total Sales": sales["Sales"].sum(),
        "Average Sales": sales["Sales"].mean(),
        "Highest Sales": sales["Sales"].max(),
        "Lowest Sales": sales["Sales"].min(),
        "Total Quantity": sales["Quantity"].sum(),
        "Best Selling Product": sales.groupby("Product")["Sales"].sum().idxmax(),
        "Best Category": sales.groupby("Category")["Sales"].sum().idxmax(),
        "Best Region": sales.groupby("Region")["Sales"].sum().idxmax(),
    }


def main():
    parser = argparse.ArgumentParser(description="Validate and analyze sales data.")
    parser.add_argument("dataset", type=Path, help="Path to a CSV or XLSX file")
    args = parser.parse_args()

    try:
        sales = load_dataset(args.dataset)
        validate_dataset(sales)
        report = sales_analysis_report(sales)
        reports_dir = Path(__file__).resolve().parent / "reports"
        reports_dir.mkdir(exist_ok=True)

        output = reports_dir / f"{args.dataset.stem}_validated.csv"
        sales.to_csv(output, index=False)

        summary_path = reports_dir / f"{args.dataset.stem}_summary.csv"
        summary = pd.DataFrame(list(report.items()), columns=["Metric", "Value"])
        summary.to_csv(summary_path, index=False)        
        print(f"Sales summary saved to: {summary_path}") 
        insights_path = reports_dir / f"{args.dataset.stem}_insights.txt"
        insights = (
            f"Total sales reached {report['Total Sales']:,.2f} "
            f"across {report['Total Quantity']:,} units.\n"
            f"By sales value, {report['Best Selling Product']} was the top product "
            f"and {report['Best Region']} was the top region.\n\n"
            "This summary does not compare sales across time periods.\n"
        )
        insights_path.write_text(insights, encoding="utf-8")
        print(f"Sales insights saved to: {insights_path}")
        save_sales_ai_insights(summary_path)
    except (OSError, ValueError, ImportError) as error:
        parser.exit(1, f"Error: {error}\n")

    print(f"Validated {len(sales)} sales rows.")
    for label, value in report.items():
        print(f"{label}: {value}")
    print(f"Exported: {output}")


if __name__ == "__main__":
    main()