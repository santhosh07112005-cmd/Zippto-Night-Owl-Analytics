from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "Data" / "cleaned"
OUTPUT_PATH = ROOT / "outputs"
RAW_PATH = ROOT / "Data" / "raw"

ORDER_COLUMNS = {
    "order_id",
    "customer_id",
    "store_id",
    "city",
    "gmv",
    "net_gmv",
    "discount",
    "delivery_fee",
    "discount_adjusted_gmv",
    "merchandise_margin",
    "net_revenue",
    "rider_cost",
    "packaging_cost",
    "variable_contribution",
    "store_cost_per_order",
    "allocated_store_cost",
    "contribution_margin",
    "refund_amount",
    "promised_minutes",
    "delivered_minutes",
    "on_time",
    "time_period",
    "hour_band",
    "order_hour",
    "day_name",
    "order_date",
    "week_start",
    "experiment_group",
}


@st.cache_data
def load_data() -> pd.DataFrame:
    file_path = ROOT / "Dashboard" / "data" / "orders_with_economics.csv.gz"
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    df = pd.read_csv(file_path)
    missing = ORDER_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    if not df["order_id"].is_unique:
        raise ValueError("Duplicate order IDs detected.")

    for column in ("created_at_ist", "order_date", "week_start"):
        if column in df:
            df[column] = pd.to_datetime(df[column])

    df["week_label"] = df["week_start"].dt.strftime("%d %b %Y")
    df["experiment_label"] = df["experiment_group"].replace(
        {"control": "Control", "free_delivery": "Free Delivery"}
    )
    return df


@st.cache_data
def load_experiment_data() -> dict[str, pd.DataFrame]:
    assignment_path = ROOT / "Dashboard" / "data" / "experiment_assignment.csv.gz"
    experiment_path = OUTPUT_PATH / "experiment"
    paths = {
        "assignment": assignment_path,
        "summary": experiment_path / "experiment_summary.csv",
        "statistics": experiment_path / "statistical_results.csv",
        "weekly": experiment_path / "weekly_analysis.csv",
        "novelty": experiment_path / "novelty_test.csv",
    }
    for path in paths.values():
        if not path.exists():
            raise FileNotFoundError(f"Experiment dataset not found: {path}")

    assignment = pd.read_csv(paths["assignment"])
    summary = pd.read_csv(paths["summary"])
    statistics = (
        pd.read_csv(paths["statistics"], index_col=0)
        .rename_axis("Metric")
        .reset_index()
    )
    weekly = pd.read_csv(paths["weekly"])
    novelty = pd.read_csv(paths["novelty"])

    required_columns = {
        "assignment": {"customer_id", "experiment_group"},
        "summary": {
            "experiment_group",
            "Assigned_Users",
            "Converted_Users",
            "Conversion_Rate",
            "Orders_Per_User",
            "Variable_Margin_Per_User",
            "Contribution_Per_User",
            "AOV",
        },
        "statistics": {
            "Metric",
            "Control",
            "Free_Delivery",
            "Difference",
            "Lower_95_CI",
            "Upper_95_CI",
            "P_Value",
            "Adjusted_P_Value",
            "Adjusted_Result",
        },
        "weekly": {
            "Week",
            "Control",
            "Free_Delivery",
            "Difference",
            "Lower_95_CI",
            "Upper_95_CI",
            "P_Value",
        },
        "novelty": {"Difference", "P_Value", "Result"},
    }
    frames = {
        "assignment": assignment,
        "summary": summary,
        "statistics": statistics,
        "weekly": weekly,
        "novelty": novelty,
    }
    for name, required in required_columns.items():
        missing = required.difference(frames[name].columns)
        if missing:
            raise ValueError(
                f"Experiment dataset '{paths[name].name}' is missing columns: "
                f"{sorted(missing)}"
            )

    if assignment["customer_id"].duplicated().any():
        raise ValueError("Experiment assignment contains duplicate customers.")

    assigned_by_group = assignment["experiment_group"].value_counts().to_dict()
    summary_by_group = (
        summary.set_index("experiment_group")["Assigned_Users"].astype(int).to_dict()
    )
    if assigned_by_group != summary_by_group:
        raise ValueError(
            "Experiment summary assignment counts do not match the raw assignment file."
        )

    if len(weekly) != 8:
        raise ValueError(
            f"Expected 8 experiment weeks, found {len(weekly)}."
        )

    return frames


def calculate_kpis(df: pd.DataFrame) -> dict[str, float | int]:
    if df.empty:
        return {}

    total_orders = len(df)
    total_gmv = float(df["gmv"].sum())
    total_cm = float(df["contribution_margin"].sum())
    customer_orders = df.groupby("customer_id", observed=True)["order_id"].count()

    return {
        "orders": total_orders,
        "gmv": total_gmv,
        "net_gmv": float(df["net_gmv"].sum()),
        "customers": int(df["customer_id"].nunique()),
        "aov": float(df["gmv"].mean()),
        "total_cm": total_cm,
        "cm_per_order": total_cm / total_orders,
        "on_time": float(df["on_time"].mean() * 100),
        "repeat_rate": float((customer_orders >= 2).mean() * 100),
        "refund_rate": (
            float(df["refund_amount"].sum() / total_gmv * 100)
            if total_gmv
            else 0.0
        ),
        "night_share": float((df["time_period"] == "Night").mean() * 100),
    }


def format_currency(value: float) -> str:
    sign = "-" if value < 0 else ""
    value = abs(value)

    if value >= 10_000_000:
        return f"{sign}₹{value / 10_000_000:.2f} Cr"
    if value >= 100_000:
        return f"{sign}₹{value / 100_000:.2f} L"
    if value >= 1_000:
        return f"{sign}₹{value / 1_000:.2f} K"
    return f"{sign}₹{value:,.2f}"
