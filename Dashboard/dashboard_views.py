from typing import Any

import pandas as pd
import streamlit as st

from data_loader import calculate_kpis, format_currency


DAY_COLOR = "#1687E8"
NIGHT_COLOR = "#8157E5"
POSITIVE_COLOR = "#159B77"
NEGATIVE_COLOR = "#E05260"
NEUTRAL_COLOR = "#64748B"


def _base_options() -> dict[str, Any]:
    return {
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "grid": {
            "left": 24,
            "right": 22,
            "top": 44,
            "bottom": 28,
            "containLabel": True,
        },
    }


def _currency_chart_label(value: float, *, decimals: int = 2) -> str:
    sign = "-" if value < 0 else ""
    return f"{sign}₹{abs(value):,.{decimals}f}"


def _bar_options(
    data: pd.DataFrame,
    category: str,
    metrics: list[str],
    *,
    horizontal: bool = False,
    value_name: str = "",
    axis_format: str | None = None,
    value_min: float | None = None,
    value_max: float | None = None,
    zero_line: bool = False,
    show_labels: bool = False,
    label_format: str = "{c}",
    tooltip_fields: list[str] | None = None,
    colors: list[str] | None = None,
) -> dict[str, Any]:
    options = _base_options()
    category_axis: dict[str, Any] = {
        "type": "category",
        "axisTick": {"show": False},
        "axisLabel": {
            "interval": 0,
            **({"rotate": 20, "hideOverlap": True} if not horizontal else {}),
        },
    }
    value_axis: dict[str, Any] = {
        "type": "value",
        "name": value_name,
        "splitLine": {"lineStyle": {"type": "dashed"}},
    }
    if value_min is not None:
        value_axis["min"] = value_min
    if value_max is not None:
        value_axis["max"] = value_max
    if axis_format:
        value_axis["axisLabel"] = {"formatter": axis_format}

    options.update(
        {
            "legend": {"show": len(metrics) > 1, "top": 0, "right": 0},
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "xAxis": value_axis if horizontal else category_axis,
            "yAxis": category_axis if horizontal else value_axis,
            "dataset": {"source": data},
        }
    )

    series: list[dict[str, Any]] = []
    for index, metric in enumerate(metrics):
        encode = (
            {"x": metric, "y": category}
            if horizontal
            else {"x": category, "y": metric}
        )
        if tooltip_fields:
            encode["tooltip"] = tooltip_fields
        item: dict[str, Any] = {
            "name": metric,
            "type": "bar",
            "barMaxWidth": 38,
            "encode": encode,
            "label": (
                {
                    "show": True,
                    "position": "right" if horizontal else "top",
                    "formatter": label_format,
                }
                if show_labels
                else {"show": False}
            ),
        }
        if colors and index < len(colors):
            item["itemStyle"] = {"color": colors[index]}
        if zero_line and index == 0:
            item["markLine"] = {
                "symbol": "none",
                "lineStyle": {"type": "dashed", "color": NEUTRAL_COLOR},
                "data": [{"xAxis": 0} if horizontal else {"yAxis": 0}],
            }
        series.append(item)

    options["series"] = series
    return options


def _line_options(
    data: pd.DataFrame,
    category: str,
    metrics: list[str],
    *,
    value_name: str = "",
    zero_line: bool = False,
    colors: dict[str, str] | None = None,
    dashed: set[str] | None = None,
    tooltip_fields: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    options = _base_options()
    options.update(
        {
            "legend": {"show": len(metrics) > 1, "top": 0, "right": 0},
            "tooltip": {"trigger": "axis"},
            "xAxis": {
                "type": "category",
                "axisTick": {"show": False},
            },
            "yAxis": {
                "type": "value",
                "name": value_name,
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "dataZoom": [{"type": "inside", "start": 0, "end": 100}],
            "dataset": {"source": data},
        }
    )

    series: list[dict[str, Any]] = []
    for index, metric in enumerate(metrics):
        encode: dict[str, Any] = {"x": category, "y": metric}
        if tooltip_fields and metric in tooltip_fields:
            encode["tooltip"] = tooltip_fields[metric]
        item: dict[str, Any] = {
            "name": metric,
            "type": "line",
            "smooth": True,
            "showSymbol": True,
            "symbol": "circle",
            "symbolSize": 7,
            "lineStyle": {"width": 3},
            "encode": encode,
        }
        if colors and metric in colors:
            item["itemStyle"] = {"color": colors[metric]}
            item["lineStyle"]["color"] = colors[metric]
        if dashed and metric in dashed:
            item["lineStyle"]["type"] = "dashed"
        if zero_line and index == 0:
            item["markLine"] = {
                "symbol": "none",
                "lineStyle": {"type": "dashed", "color": NEUTRAL_COLOR},
                "data": [{"yAxis": 0}],
            }
        series.append(item)

    options["series"] = series
    return options


def _combo_options(
    data: pd.DataFrame,
    category: str,
    bar_metric: str,
    line_metric: str,
    *,
    left_name: str,
    right_name: str,
    line_color: str = NIGHT_COLOR,
    tooltip_fields: list[str] | None = None,
) -> dict[str, Any]:
    options = _base_options()
    options.update(
        {
            "legend": {"top": 0, "right": 0},
            "tooltip": {"trigger": "axis"},
            "xAxis": {
                "type": "category",
                "axisTick": {"show": False},
                "axisLabel": {"interval": 1},
            },
            "yAxis": [
                {
                    "type": "value",
                    "name": left_name,
                    "splitLine": {"lineStyle": {"type": "dashed"}},
                },
                {
                    "type": "value",
                    "name": right_name,
                    "splitLine": {"show": False},
                },
            ],
            "dataZoom": [{"type": "inside", "start": 0, "end": 100}],
            "dataset": {"source": data},
            "series": [
                {
                    "name": bar_metric,
                    "type": "bar",
                    "barMaxWidth": 32,
                    "encode": {"x": category, "y": bar_metric},
                },
                {
                    "name": line_metric,
                    "type": "line",
                    "yAxisIndex": 1,
                    "smooth": True,
                    "showSymbol": True,
                    "symbolSize": 7,
                    "lineStyle": {"width": 3, "color": line_color},
                    "itemStyle": {"color": line_color},
                    "encode": {"x": category, "y": line_metric},
                },
            ],
        }
    )
    if tooltip_fields:
        options["series"][0]["encode"]["tooltip"] = tooltip_fields
        options["series"][1]["encode"]["tooltip"] = tooltip_fields
    return options


def _heatmap_options(
    data: pd.DataFrame,
    x_dimension: str,
    y_dimension: str,
    value_dimension: str,
    x_categories: list[str],
    y_categories: list[str],
    *,
    diverging: bool = False,
    tooltip_dimensions: list[str] | None = None,
) -> dict[str, Any]:
    values = data[value_dimension]
    chart_data = data.copy()
    chart_data["HeatmapLabel"] = values.map(
        lambda value: (
            _currency_chart_label(float(value), decimals=1)
            if diverging
            else f"{value:,.0f}"
        )
    )
    if diverging:
        limit = max(float(values.abs().max()), 1.0)
        color_range = ["#D9534F", "#FFFDF8", "#159B77"]
        minimum, maximum = -limit, limit
    else:
        color_range = ["#EDE9FE", "#5B21B6"]
        minimum, maximum = 0, max(float(values.max()), 1.0)

    options = _base_options()
    options.update(
        {
            "tooltip": {"trigger": "item"},
            "grid": {
                "left": 74,
                "right": 22,
                "top": 36,
                "bottom": 66,
                "containLabel": True,
            },
            "xAxis": {
                "type": "category",
                "data": x_categories,
                "splitArea": {"show": True},
                "axisTick": {"show": False},
            },
            "yAxis": {
                "type": "category",
                "data": y_categories,
                "splitArea": {"show": True},
                "axisTick": {"show": False},
            },
            "visualMap": {
                "min": minimum,
                "max": maximum,
                "dimension": chart_data.columns.get_loc(value_dimension),
                "calculable": True,
                "orient": "horizontal",
                "left": "center",
                "bottom": 0,
                "inRange": {"color": color_range},
            },
            "dataset": {"source": chart_data},
            "series": [
                {
                    "type": "heatmap",
                    "encode": {
                        "x": x_dimension,
                        "y": y_dimension,
                        "value": value_dimension,
                        "tooltip": tooltip_dimensions
                        or [x_dimension, y_dimension, value_dimension],
                    },
                    "label": {
                        "show": True,
                        "formatter": "{@HeatmapLabel}",
                        "color": "#172033",
                    },
                    "emphasis": {
                        "itemStyle": {
                            "shadowBlur": 8,
                            "shadowColor": "rgba(0, 0, 0, 0.25)",
                        }
                    },
                }
            ],
        }
    )
    return options


def _render_chart(
    title: str,
    caption: str,
    options: dict[str, Any],
    alt: str,
    *,
    height: int = 310,
    icon: str = ":material/monitoring:",
) -> None:
    options.setdefault("textStyle", {})["fontWeight"] = 600
    for component_name in ("legend", "tooltip"):
        component = options.get(component_name)
        if isinstance(component, dict):
            component.setdefault("textStyle", {})["fontWeight"] = 600

    for axis_name in ("xAxis", "yAxis"):
        axes = options.get(axis_name, [])
        if isinstance(axes, dict):
            axes = [axes]
        for axis in axes:
            if not isinstance(axis, dict):
                continue
            axis.setdefault("axisLabel", {})["fontWeight"] = 600
            axis.setdefault("nameTextStyle", {})["fontWeight"] = 600

    for series in options.get("series", []):
        label = series.get("label")
        if isinstance(label, dict) and label.get("show"):
            label["fontWeight"] = 700

    with st.card(title, caption=caption, icon=icon):
        st.echarts_chart(options, height=height, alt=alt)


def _render_kpis(metrics: list[tuple[str, str, str]]) -> None:
    with st.grid("auto", min_column_width=172, row_height=116, gap="small"):
        for label, value, help_text in metrics:
            st.metric(
                label,
                value,
                help=help_text,
                border=True,
                height="stretch",
            )


def _selected_periods(df: pd.DataFrame) -> list[str]:
    return [
        period
        for period in ("Day", "Night")
        if period in df["time_period"].dropna().unique()
    ]


def _customer_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for (city, period), group in df.groupby(
        ["city", "time_period"], observed=True, sort=True
    ):
        orders_per_customer = group.groupby("customer_id", observed=True).size()
        buyers = int(len(orders_per_customer))
        repeat_buyers = int((orders_per_customer >= 2).sum())
        rows.append(
            {
                "City": city,
                "Period": period,
                "Buyers": buyers,
                "Repeat buyers": repeat_buyers,
                "Repeat rate (%)": (
                    repeat_buyers / buyers * 100 if buyers else 0.0
                ),
            }
        )
    return pd.DataFrame(rows)


def _pivot_periods(
    data: pd.DataFrame,
    *,
    category: str,
    period_column: str,
    value: str,
    periods: list[str],
) -> pd.DataFrame:
    result = (
        data.pivot(index=category, columns=period_column, values=value)
        .reindex(columns=periods)
        .reset_index()
    )
    result.columns.name = None
    return result


def _hour_labels(hours: pd.Series) -> pd.Series:
    return hours.map(
        lambda hour: f"{hour % 12 or 12} {'AM' if hour < 12 else 'PM'}"
    )


def _matrix_row(city: str, store: str, group: pd.DataFrame) -> dict[str, Any]:
    orders_per_customer = group.groupby("customer_id", observed=True).size()
    buyers = int(len(orders_per_customer))
    repeat_buyers = int((orders_per_customer >= 2).sum())
    return {
        "City": city,
        "Store": store,
        "Order count": len(group),
        "Net GMV": float(group["net_gmv"].sum()),
        "Basket AOV": float(group["gmv"].mean()),
        "CM / order": float(group["contribution_margin"].mean()),
        "Repeat rate (%)": repeat_buyers / buyers * 100 if buyers else 0.0,
        "On-time rate (%)": float(group["on_time"].mean() * 100),
    }


def _performance_matrix(df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for city, city_orders in df.groupby("city", observed=True, sort=True):
        rows.append(_matrix_row(city, "City total", city_orders))
        for store, store_orders in city_orders.groupby(
            "store_id", observed=True, sort=True
        ):
            rows.append(_matrix_row(city, store, store_orders))
    return pd.DataFrame(rows)


def _matrix_cm_style(value: float) -> str:
    if value < 0:
        return "background-color: #FEE2E2; color: #991B1B"
    return "background-color: #DCFCE7; color: #166534"


def render_executive_overview(df: pd.DataFrame) -> None:
    st.header("Executive overview", icon=":material/insights:")
    st.caption(
        "A fast read on demand, sales, profitability, and delivery quality."
    )

    kpis = calculate_kpis(df)
    _render_kpis(
        [
            ("Total orders", f"{kpis['orders']:,}", "Delivered orders in the current selection."),
            ("Gross GMV", format_currency(kpis["gmv"]), "Merchandise value before refunds."),
            ("Net GMV", format_currency(kpis["net_gmv"]), "GMV after customer refunds."),
            ("Average order value", format_currency(kpis["aov"]), "Average gross merchandise value per order."),
            ("Contribution / order", format_currency(kpis["cm_per_order"]), "Average contribution after variable and allocated store costs."),
            ("Night order share", f"{kpis['night_share']:.2f}%", "Share of selected delivered orders placed from midnight to 4 AM."),
        ]
    )

    periods = _selected_periods(df)
    distribution = (
        df.groupby("time_period", observed=True)
        .agg(
            Orders=("order_id", "size"),
            **{"Gross GMV": ("gmv", "sum")},
            **{"CM / order": ("contribution_margin", "mean")},
        )
        .reindex(periods)
        .rename_axis("Period")
        .reset_index()
    )
    donut_options = _base_options()
    donut_options.update(
        {
            "tooltip": {"trigger": "item", "valueFormatter": "compact"},
            "legend": {"bottom": 0, "left": "center"},
            "dataset": {"source": distribution},
            "series": [
                {
                    "type": "pie",
                    "radius": ["55%", "76%"],
                    "center": ["50%", "44%"],
                    "encode": {
                        "itemName": "Period",
                        "value": "Orders",
                        "tooltip": ["Period", "Orders", "Gross GMV", "CM / order"],
                    },
                    "label": {
                        "show": True,
                        "formatter": "{b} · {d}%",
                    },
                    "labelLine": {"show": True},
                }
            ],
        }
    )
    night_orders = int(
        distribution.loc[distribution["Period"] == "Night", "Orders"].sum()
    )
    total_orders = int(distribution["Orders"].sum())
    night_share = night_orders / total_orders * 100

    weekly = (
        df.groupby(["week_start", "time_period"], observed=True)
        .agg(
            Orders=("order_id", "size"),
            AOV=("gmv", "mean"),
            **{"Net GMV": ("net_gmv", "sum")},
        )
        .reset_index()
    )
    weekly["Week"] = weekly["week_start"].dt.strftime("%d %b")
    weekly_wide = weekly.pivot(
        index="week_start", columns="time_period", values="Orders"
    ).sort_index()
    weekly_wide = weekly_wide.reindex(columns=periods)
    for period in periods:
        weekly_wide[f"{period} AOV"] = (
            weekly.pivot(index="week_start", columns="time_period", values="AOV")
            .reindex(columns=periods)
            .get(period)
        )
        weekly_wide[f"{period} Net GMV"] = (
            weekly.pivot(
                index="week_start", columns="time_period", values="Net GMV"
            )
            .reindex(columns=periods)
            .get(period)
        )
    weekly_wide = weekly_wide.reset_index()
    weekly_wide["Week"] = weekly_wide["week_start"].dt.strftime("%d %b")
    weekly_wide = weekly_wide.drop(columns="week_start")
    weekly_wide.columns.name = None
    weekly_options = _line_options(
        weekly_wide,
        "Week",
        periods,
        value_name="Delivered orders",
        colors={"Day": DAY_COLOR, "Night": NIGHT_COLOR},
        tooltip_fields={
            period: ["Week", period, f"{period} AOV", f"{period} Net GMV"]
            for period in periods
        },
    )
    weekly_options["yAxis"]["minInterval"] = 1
    weekly_options["dataZoom"] = [
        {"type": "inside", "start": 0, "end": 100},
        {"type": "slider", "height": 14, "bottom": 0},
    ]

    city_sales = (
        df.groupby("city", observed=True)
        .agg(
            Orders=("order_id", "size"),
            Buyers=("customer_id", "nunique"),
            **{"Basket AOV": ("gmv", "mean")},
            **{"Net sales (₹ Lakh)": ("net_gmv", lambda values: values.sum() / 100_000)},
        )
        .sort_values("Net sales (₹ Lakh)", ascending=False)
        .rename_axis("City")
        .reset_index()
    )
    city_sales["SalesLabel"] = city_sales["Net sales (₹ Lakh)"].map(
        lambda value: f"₹{value:,.2f} L"
    )
    city_sales_options = _bar_options(
        city_sales,
        "City",
        ["Net sales (₹ Lakh)"],
        horizontal=True,
        value_name="₹ lakh",
        show_labels=True,
        label_format="{@SalesLabel}",
        tooltip_fields=["City", "Net sales (₹ Lakh)", "Orders", "Buyers", "Basket AOV"],
    )

    city_period = (
        df.groupby(["city", "time_period"], observed=True)
        .agg(
            **{"CM / order": ("contribution_margin", "mean")},
            **{"Total CM": ("contribution_margin", "sum")},
        )
        .reset_index()
    )
    city_cm = _pivot_periods(
        city_period,
        category="city",
        period_column="time_period",
        value="CM / order",
        periods=periods,
    ).rename(columns={"city": "City"})
    city_total = _pivot_periods(
        city_period,
        category="city",
        period_column="time_period",
        value="Total CM",
        periods=periods,
    ).rename(columns={"city": "City"})
    for period in periods:
        city_cm[f"{period} Total CM"] = city_total[period]
    city_cm = city_cm.sort_values(
        by=periods,
        ascending=True,
        na_position="first",
    )
    city_cm_options = _bar_options(
        city_cm,
        "City",
        periods,
        value_name="₹ / order",
        zero_line=True,
        label_format="₹{c}",
        colors=[DAY_COLOR if period == "Day" else NIGHT_COLOR for period in periods],
    )
    for series, period in zip(city_cm_options["series"], periods):
        series["encode"]["tooltip"] = ["City", period, f"{period} Total CM"]

    st.subheader("Demand and financial performance")
    top_left, top_middle = st.columns(2)
    with top_left:
        _render_chart(
            "Day vs night order mix",
            "Order share and financial context on hover",
            donut_options,
            f"Day and night order split; night orders are {night_share:.1f}% of the selected total.",
            height=280,
            icon=":material/donut_large:",
        )
    with top_middle:
        _render_chart(
            "Weekly order trend",
            "Delivered orders by week and delivery period",
            weekly_options,
            "Weekly delivered orders, with separate day and night trends.",
            height=280,
            icon=":material/show_chart:",
        )
    _render_chart(
        "Net GMV by city",
        "Ranked sales after refunds · ₹ lakh",
        city_sales_options,
        "Net GMV by city, with order and customer counts available on hover.",
        height=300,
        icon=":material/location_city:",
    )

    st.subheader("Profitability and store detail")
    margin_col, matrix_col = st.columns([0.9, 1.6])
    with margin_col:
        _render_chart(
            "Contribution by city and period",
            "Average contribution per order · zero marks break-even",
            city_cm_options,
            "Average contribution per order by city and delivery period, compared with zero.",
            height=365,
            icon=":material/account_balance:",
        )
    with matrix_col:
        with st.card(
            "Executive performance matrix",
            caption="City totals and store detail · use the selector to drill into a city",
            icon=":material/table_chart:",
        ):
            cities = sorted(df["city"].dropna().unique().tolist())
            matrix_choices = ["All selected cities", *cities]
            if st.session_state.get("matrix_city") not in matrix_choices:
                st.session_state["matrix_city"] = matrix_choices[0]
            selected_city = st.selectbox(
                "City drill-down",
                matrix_choices,
                key="matrix_city",
            )
            matrix_orders = (
                df
                if selected_city == "All selected cities"
                else df.loc[df["city"] == selected_city]
            )
            matrix = _performance_matrix(matrix_orders)
            styled_matrix = (
                matrix.style.format(
                    {
                        "Order count": "{:,.0f}",
                        "Net GMV": "₹{:,.0f}",
                        "Basket AOV": "₹{:,.2f}",
                        "CM / order": "₹{:,.2f}",
                        "Repeat rate (%)": "{:.2f}%",
                        "On-time rate (%)": "{:.2f}%",
                    }
                )
                .map(_matrix_cm_style, subset=["CM / order"])
            )
            st.dataframe(
                styled_matrix,
                hide_index=True,
                height=306,
                alt="City totals and store-level performance for orders, GMV, basket size, contribution, repeat rate, and on-time delivery.",
            )
            st.caption(
                "Contribution is marked with both a sign and a red/green background; "
                "city total rows appear before their stores."
            )

    st.info(
        f"Night orders are **{night_share:.2f}%** of this selection. "
        "Use the matrix city selector to move from city totals to individual stores.",
        title="Executive read",
        icon=":material/bolt:",
    )


def _heatmap_frame(
    grouped: pd.DataFrame,
    *,
    x_column: str,
    y_column: str,
    value_column: str,
    x_categories: list[str],
    y_categories: list[str],
) -> pd.DataFrame:
    result = grouped.copy()
    result["x_index"] = pd.Categorical(
        result[x_column], categories=x_categories, ordered=True
    ).codes
    result["y_index"] = pd.Categorical(
        result[y_column], categories=y_categories, ordered=True
    ).codes
    return result


def render_sales_customer_behaviour(df: pd.DataFrame) -> None:
    st.header("Sales & customer behaviour", icon=":material/groups:")
    st.caption("Understand where customers shop, how often they return, and when demand arrives.")

    kpis = calculate_kpis(df)
    customer_summary = _customer_summary(df)
    repeat_buyers = int(
        (df.groupby("customer_id", observed=True).size() >= 2).sum()
    )
    _render_kpis(
        [
            ("Unique customers", f"{kpis['customers']:,}", "Distinct customers in the current selection."),
            ("Repeat customers", f"{repeat_buyers:,}", "Customers with at least two selected orders."),
            ("Repeat rate", f"{kpis['repeat_rate']:.2f}%", "Repeat customers divided by unique customers."),
            ("Orders per customer", f"{kpis['orders'] / kpis['customers']:.2f}", "Delivered orders divided by unique customers."),
            ("Average order value", format_currency(kpis["aov"]), "Average gross basket value."),
            ("Average discount", format_currency(float(df["discount"].mean())), "Average discount amount per delivered order."),
        ]
    )

    periods = _selected_periods(df)
    buyer_by_city = _pivot_periods(
        customer_summary,
        category="City",
        period_column="Period",
        value="Buyers",
        periods=periods,
    )
    buyer_options = _bar_options(
        buyer_by_city,
        "City",
        periods,
        horizontal=True,
        value_name="Unique buyers",
        label_format="{c}",
        colors=[DAY_COLOR if period == "Day" else NIGHT_COLOR for period in periods],
    )
    for series, period in zip(buyer_options["series"], periods):
        series["encode"]["tooltip"] = [
            "City",
            period,
            f"{period} Repeat buyers",
            f"{period} Repeat rate (%)",
        ]
    for period in periods:
        buyer_by_city[f"{period} Repeat buyers"] = (
            customer_summary.loc[customer_summary["Period"] == period]
            .set_index("City")["Repeat buyers"]
            .reindex(buyer_by_city["City"])
            .to_numpy()
        )
        buyer_by_city[f"{period} Repeat rate (%)"] = (
            customer_summary.loc[customer_summary["Period"] == period]
            .set_index("City")["Repeat rate (%)"]
            .reindex(buyer_by_city["City"])
            .to_numpy()
        )

    repeat_by_city = _pivot_periods(
        customer_summary,
        category="City",
        period_column="Period",
        value="Repeat rate (%)",
        periods=periods,
    )
    repeat_options = _bar_options(
        repeat_by_city,
        "City",
        periods,
        value_name="Repeat customers",
        value_min=0,
        value_max=100,
        axis_format="{value}%",
        label_format="{c}%",
        colors=[DAY_COLOR if period == "Day" else NIGHT_COLOR for period in periods],
    )
    for series, period in zip(repeat_options["series"], periods):
        series["encode"]["tooltip"] = [
            "City",
            period,
            f"{period} Buyers",
            f"{period} Repeat buyers",
        ]
    for period in periods:
        period_customers = customer_summary.loc[
            customer_summary["Period"] == period
        ].set_index("City")
        repeat_by_city[f"{period} Buyers"] = (
            period_customers["Buyers"].reindex(repeat_by_city["City"]).to_numpy()
        )
        repeat_by_city[f"{period} Repeat buyers"] = (
            period_customers["Repeat buyers"]
            .reindex(repeat_by_city["City"])
            .to_numpy()
        )

    city_aov = (
        df.groupby(["city", "time_period"], observed=True)
        .agg(
            **{"Basket AOV": ("gmv", "mean")},
            **{"Discount / order": ("discount", "mean")},
        )
        .reset_index()
    )
    aov_by_city = _pivot_periods(
        city_aov,
        category="city",
        period_column="time_period",
        value="Basket AOV",
        periods=periods,
    ).rename(columns={"city": "City"})
    aov_by_city["City"] = pd.Categorical(
        aov_by_city["City"],
        categories=(
            df.groupby("city", observed=True)["gmv"]
            .mean()
            .sort_values(ascending=False)
            .index.tolist()
        ),
        ordered=True,
    )
    aov_by_city = aov_by_city.sort_values("City").reset_index(drop=True)
    aov_by_city["City"] = aov_by_city["City"].astype(str)
    aov_options = _bar_options(
        aov_by_city,
        "City",
        periods,
        horizontal=True,
        value_name="₹ / order",
        label_format="₹{c}",
        colors=[DAY_COLOR if period == "Day" else NIGHT_COLOR for period in periods],
    )
    for series, period in zip(aov_options["series"], periods):
        series["encode"]["tooltip"] = ["City", period, f"{period} Discount / order"]
    for period in periods:
        period_discount = city_aov.loc[
            city_aov["time_period"] == period
        ].set_index("city")["Discount / order"]
        aov_by_city[f"{period} Discount / order"] = (
            period_discount.reindex(aov_by_city["City"]).to_numpy()
        )

    hourly = (
        df.groupby("order_hour", observed=True)
        .agg(
            Orders=("order_id", "size"),
            **{"Basket AOV": ("gmv", "mean")},
            Buyers=("customer_id", "nunique"),
        )
        .reindex(range(24))
        .rename_axis("Hour")
        .reset_index()
    )
    hourly["Orders"] = hourly["Orders"].fillna(0).astype(int)
    hourly["Hour"] = _hour_labels(hourly["Hour"])
    hour_options = _combo_options(
        hourly,
        "Hour",
        "Orders",
        "Basket AOV",
        left_name="Orders",
        right_name="₹ basket AOV",
        tooltip_fields=["Hour", "Orders", "Basket AOV", "Buyers"],
    )

    weekday_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    weekday_data = df.assign(Weekday=df["order_date"].dt.day_name())
    demand = (
        weekday_data.groupby(["Weekday", "hour_band"], observed=True)
        .size()
        .rename("Orders")
        .reset_index()
    )
    bands = (
        df[["hour_band", "order_hour"]]
        .drop_duplicates(subset="hour_band")
        .sort_values("order_hour")["hour_band"]
        .tolist()
    )
    demand = _heatmap_frame(
        demand,
        x_column="hour_band",
        y_column="Weekday",
        value_column="Orders",
        x_categories=bands,
        y_categories=weekday_order,
    )
    demand_options = _heatmap_options(
        demand,
        "x_index",
        "y_index",
        "Orders",
        bands,
        weekday_order,
        tooltip_dimensions=["Weekday", "hour_band", "Orders"],
    )
    demand_options["grid"]["left"] = 84
    demand_options["series"][0]["label"]["show"] = False

    st.subheader("Customer segments")
    first, second = st.columns(2)
    with first:
        _render_chart(
            "Customers by city",
            "Distinct buyers by delivery period; one buyer may use both",
            buyer_options,
            "Unique customer counts by city, separated into day and night periods.",
            height=300,
            icon=":material/location_city:",
        )
    with second:
        _render_chart(
            "Repeat rate by city",
            "Customers with 2+ selected orders · 0–100%",
            repeat_options,
            "Repeat-customer rate by city and delivery period, shown on a zero-to-100 percent scale.",
            height=300,
            icon=":material/repeat:",
        )
    st.subheader("Basket size and purchasing time")
    aov_col, hour_col = st.columns(2)
    with aov_col:
        _render_chart(
            "Average basket by city",
            "Average gross basket value · discount on hover",
            aov_options,
            "Average order value by city and delivery period.",
            height=330,
            icon=":material/shopping_basket:",
        )
    with hour_col:
        _render_chart(
            "Purchasing by hour",
            "Order volume and basket AOV use separate axes",
            hour_options,
            "Orders peak around midnight; the line compares average basket value across the day.",
            height=330,
            icon=":material/schedule:",
        )
    _render_chart(
        "Weekday × time-band demand",
        "Darker cells indicate more delivered orders",
        demand_options,
        "Order demand by weekday and time band; hover to read exact volume.",
        height=330,
        icon=":material/grid_on:",
    )

    midnight_share = (
        df.loc[df["order_hour"] < 2].shape[0] / len(df) * 100
        if len(df)
        else 0.0
    )
    if "Night" in df["time_period"].unique():
        night = df.loc[df["time_period"] == "Night"]
        early_share = (night["order_hour"] < 2).mean() * 100 if len(night) else 0.0
        night_caption = (
            f"Within the selected night orders, **{early_share:.2f}%** arrive "
            "before 2 AM. Treat this as a staffing signal, not a closure recommendation."
        )
    else:
        night_caption = (
            f"**{midnight_share:.2f}%** of the selected orders arrive before 2 AM. "
            "Treat this as a staffing signal, not a closure recommendation."
        )
    st.info(night_caption, title="Demand insight", icon=":material/lightbulb:")


def _bridge_data(df: pd.DataFrame, period: str) -> pd.DataFrame:
    margin_rate = float(
        df["merchandise_margin"].sum() / df["discount_adjusted_gmv"].sum()
    )
    components = [
        ("Gross merchandise margin", float(df["gmv"].mean() * margin_rate)),
        ("Discount impact", float(-df["discount"].mean() * margin_rate)),
        ("Delivery fee", float(df["delivery_fee"].mean())),
        ("Rider expenses", float(-df["rider_cost"].mean())),
        ("Packaging expenses", float(-df["packaging_cost"].mean())),
        (
            "Night store expenses" if period == "Night" else "Allocated store expenses",
            float(-df["allocated_store_cost"].mean()),
        ),
    ]

    rows: list[dict[str, Any]] = []
    running = 0.0
    for stage, change in components:
        rows.append(
            {
                "Stage": stage,
                "Base": running,
                "Increase": max(change, 0.0),
                "Decrease": min(change, 0.0),
                "Final": 0.0,
            }
        )
        running += change
    rows.append(
        {
            "Stage": "Final contribution",
            "Base": 0.0,
            "Increase": 0.0,
            "Decrease": 0.0,
            "Final": float(df["contribution_margin"].mean()),
        }
    )
    return pd.DataFrame(rows)


def _waterfall_options(data: pd.DataFrame) -> dict[str, Any]:
    chart_data = data.copy()
    for dimension in ("Increase", "Decrease", "Final"):
        label_dimension = f"{dimension}Label"
        chart_data[label_dimension] = chart_data[dimension].map(
            lambda value: (
                _currency_chart_label(float(value))
                if value
                else ""
            )
        )
    final_label_position = (
        "bottom" if float(chart_data["Final"].iloc[-1]) < 0 else "top"
    )
    options = _base_options()
    options.update(
        {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "legend": {"show": False},
            "xAxis": {
                "type": "category",
                "axisTick": {"show": False},
                "axisLabel": {"interval": 0, "rotate": 16},
            },
            "yAxis": {
                "type": "value",
                "name": "₹ / order",
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "dataset": {"source": chart_data},
            "series": [
                {
                    "name": "Base",
                    "type": "bar",
                    "stack": "bridge",
                    "stackStrategy": "all",
                    "silent": True,
                    "itemStyle": {"color": "rgba(0, 0, 0, 0)"},
                    "encode": {
                        "x": "Stage",
                        "y": "Base",
                        "tooltip": ["Stage", "Base"],
                    },
                },
                {
                    "name": "Increase",
                    "type": "bar",
                    "stack": "bridge",
                    "stackStrategy": "all",
                    "itemStyle": {"color": POSITIVE_COLOR},
                    "encode": {
                        "x": "Stage",
                        "y": "Increase",
                        "tooltip": ["Stage", "Increase"],
                    },
                    "label": {
                        "show": True,
                        "position": "top",
                        "formatter": "{@IncreaseLabel}",
                    },
                    "markLine": {
                        "symbol": "none",
                        "lineStyle": {"type": "dashed", "color": NEUTRAL_COLOR},
                        "data": [{"yAxis": 0}],
                    },
                },
                {
                    "name": "Decrease",
                    "type": "bar",
                    "stack": "bridge",
                    "stackStrategy": "all",
                    "itemStyle": {"color": NEGATIVE_COLOR},
                    "encode": {
                        "x": "Stage",
                        "y": "Decrease",
                        "tooltip": ["Stage", "Decrease"],
                    },
                    "label": {
                        "show": True,
                        "position": "bottom",
                        "formatter": "{@DecreaseLabel}",
                    },
                },
                {
                    "name": "Final contribution",
                    "type": "bar",
                    "itemStyle": {"color": "#17294F"},
                    "encode": {
                        "x": "Stage",
                        "y": "Final",
                        "tooltip": ["Stage", "Final"],
                    },
                    "label": {
                        "show": True,
                        "position": final_label_position,
                        "formatter": "{@FinalLabel}",
                    },
                },
            ],
        }
    )
    return options


def _store_scatter(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    data = (
        df.groupby(["store_id", "city"], observed=True)
        .agg(
            Orders=("order_id", "size"),
            **{"CM / order": ("contribution_margin", "mean")},
            **{"Total CM": ("contribution_margin", "sum")},
            **{"Store cost / order": ("allocated_store_cost", "mean")},
            GMV=("gmv", "sum"),
        )
        .reset_index()
    )
    cm_dimension = data.columns.get_loc("CM / order")
    gmv_dimension = data.columns.get_loc("GMV")
    cm_min = float(data["CM / order"].min())
    cm_max = float(data["CM / order"].max())
    gmv_min = float(data["GMV"].min())
    gmv_max = float(data["GMV"].max())
    if cm_min == cm_max:
        cm_min -= 1
        cm_max += 1
    if gmv_min == gmv_max:
        gmv_min = max(0, gmv_min - 1)
        gmv_max += 1
    options = _base_options()
    options.update(
        {
            "tooltip": {"trigger": "item"},
            "xAxis": {
                "type": "value",
                "name": "Delivered orders",
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "yAxis": {
                "type": "value",
                "name": "₹ contribution / order",
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "visualMap": [
                {
                    "show": False,
                    "type": "continuous",
                    "dimension": cm_dimension,
                    "min": cm_min,
                    "max": cm_max,
                    "inRange": {"color": [NEGATIVE_COLOR, POSITIVE_COLOR]},
                },
                {
                    "show": False,
                    "type": "continuous",
                    "dimension": gmv_dimension,
                    "min": gmv_min,
                    "max": gmv_max,
                    "inRange": {"symbolSize": [9, 30]},
                },
            ],
            "dataset": {"source": data},
            "series": [
                {
                    "name": "Store",
                    "type": "scatter",
                    "encode": {
                        "x": "Orders",
                        "y": "CM / order",
                        "tooltip": [
                            "store_id",
                            "city",
                            "Orders",
                            "CM / order",
                            "Total CM",
                            "Store cost / order",
                            "GMV",
                        ],
                    },
                    "markLine": {
                        "symbol": "none",
                        "lineStyle": {"type": "dashed", "color": NEUTRAL_COLOR},
                        "data": [{"yAxis": 0}],
                    },
                }
            ],
        }
    )
    return data, options


def _city_economics(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("city", observed=True)
        .agg(
            Orders=("order_id", "size"),
            **{"CM / order": ("contribution_margin", "mean")},
            **{"Total CM": ("contribution_margin", "sum")},
            **{"Variable / order": ("variable_contribution", "mean")},
            **{"Store / order": ("allocated_store_cost", "mean")},
        )
        .sort_values("CM / order")
        .rename_axis("City")
        .reset_index()
    )


def _city_band_economics(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str], list[str]]:
    bands = (
        df[["hour_band", "order_hour"]]
        .drop_duplicates(subset="hour_band")
        .sort_values("order_hour")["hour_band"]
        .tolist()
    )
    cities = sorted(df["city"].dropna().unique().tolist())
    grouped = (
        df.groupby(["city", "hour_band"], observed=True)
        .agg(**{"CM / order": ("contribution_margin", "mean")})
        .rename_axis(["City", "Band"])
        .reset_index()
    )
    heatmap = _heatmap_frame(
        grouped,
        x_column="Band",
        y_column="City",
        value_column="CM / order",
        x_categories=bands,
        y_categories=cities,
    )
    return heatmap, bands, cities


def render_unit_economics(
    df: pd.DataFrame,
    all_period_orders: pd.DataFrame,
    night_orders: pd.DataFrame,
    period: str,
) -> None:
    st.header("Unit economics & profitability", icon=":material/account_balance:")
    st.caption(
        "See exactly where each order earns or loses money. Night is the default; "
        "use the period control above to compare daytime economics."
    )

    orders = len(df)
    kpis = [
        ("Net revenue / order", format_currency(float(df["net_revenue"].mean())), "Merchandise margin after discount plus delivery fee."),
        ("Rider cost / order", format_currency(float(df["rider_cost"].mean())), "Average rider cost per delivered order."),
        ("Variable contribution", format_currency(float(df["variable_contribution"].mean())), "Net revenue less rider and packaging costs, before store allocation."),
        ("Store cost / order", format_currency(float(df["allocated_store_cost"].mean())), "Allocated store operating cost per order."),
        ("Contribution / order", format_currency(float(df["contribution_margin"].mean())), "Variable contribution less allocated store costs."),
        ("Total contribution", format_currency(float(df["contribution_margin"].sum())), f"Total contribution across {orders:,} selected orders."),
    ]
    _render_kpis(kpis)

    bridge = _bridge_data(df, period)
    bridge_options = _waterfall_options(bridge)
    by_city = _city_economics(df)
    city_unit_options = _bar_options(
        by_city,
        "City",
        ["CM / order"],
        horizontal=True,
        value_name="₹ / order",
        zero_line=True,
        label_format="₹{c}",
        tooltip_fields=["City", "CM / order", "Orders", "Variable / order", "Store / order"],
    )
    city_unit_options["visualMap"] = {
        "show": False,
        "dimension": by_city.columns.get_loc("CM / order"),
        "pieces": [
            {"lte": 0, "color": NEGATIVE_COLOR},
            {"gt": 0, "color": POSITIVE_COLOR},
        ],
    }

    city_total_options = _bar_options(
        by_city.sort_values("Total CM"),
        "City",
        ["Total CM"],
        value_name="₹ total contribution",
        zero_line=True,
        label_format="₹{c}",
        tooltip_fields=["City", "Total CM", "Orders", "CM / order"],
    )
    city_total_options["visualMap"] = {
        "show": False,
        "dimension": by_city.sort_values("Total CM").columns.get_loc("Total CM"),
        "pieces": [
            {"lte": 0, "color": NEGATIVE_COLOR},
            {"gt": 0, "color": POSITIVE_COLOR},
        ],
    }

    heatmap, bands, cities = _city_band_economics(all_period_orders)
    heatmap_options = _heatmap_options(
        heatmap,
        "x_index",
        "y_index",
        "CM / order",
        bands,
        cities,
        diverging=True,
        tooltip_dimensions=["Band", "City", "CM / order"],
    )
    scatter_data, scatter_options = _store_scatter(df)

    st.subheader("From basket margin to contribution")
    title = (
        "Where Night Delivery Loses Money"
        if period == "Night"
        else "Daytime contribution bridge"
    )
    _render_chart(
        title,
        "Average ₹ per order · hover for exact bridge values",
        bridge_options,
        f"Per-order contribution bridge for {period.lower()} orders, from merchandise margin through delivery and operating costs.",
        height=360,
        icon=":material/waterfall_chart:",
    )
    unit_col, total_col = st.columns(2)
    with unit_col:
        _render_chart(
            f"Contribution per order by city · {period}",
            "Unit profitability · zero marks break-even",
            city_unit_options,
            f"Average contribution per order by city for {period.lower()} orders; positive and negative values are labeled.",
            height=330,
            icon=":material/location_city:",
        )
    with total_col:
        _render_chart(
            f"Total contribution by city · {period}",
            "Financial exposure, not unit profitability",
            city_total_options,
            f"Total contribution by city for {period.lower()} orders, distinguishing total financial exposure from per-order margin.",
            height=330,
            icon=":material/bar_chart:",
        )

    st.subheader("Store and time-band economics")
    heatmap_col, scatter_col = st.columns(2)
    with heatmap_col:
        _render_chart(
            "City × time-band contribution",
            "₹ contribution per order · all periods, independent of Day/Night",
            heatmap_options,
            "All-period average contribution per order by city and time band; hover for exact values.",
            height=360,
            icon=":material/grid_on:",
        )
        st.caption(
            "Values are rounded to one decimal; hover for exact contribution. "
            "Red cells are below break-even; green cells are above break-even."
        )
    with scatter_col:
        _render_chart(
            f"Store profitability scatter · {period}",
            "Bubble size represents GMV; zero line marks break-even",
            scatter_options,
            f"Store order volume versus average contribution per order for {period.lower()} orders; bubble size indicates GMV.",
            height=360,
            icon=":material/scatter_plot:",
        )
        sben01 = scatter_data.loc[scatter_data["store_id"] == "SBEN01"]
        if not sben01.empty:
            st.caption(
                f"SBEN01 contribution / order: "
                f"**{format_currency(float(sben01['CM / order'].iloc[0]))}**."
            )

    st.subheader("Break-even simulator")
    if night_orders.empty:
        st.info(
            "The simulator needs night orders in the current city, week, band, "
            "and experiment selection.",
            icon=":material/info:",
        )
        return

    variable_per_order = float(night_orders["variable_contribution"].mean())
    if variable_per_order <= 0:
        st.warning(
            "The selected night orders have no positive variable contribution, "
            "so a break-even order target cannot be calculated.",
            title="No positive margin base",
        )
        return

    slider_col, break_even_col, scenario_col = st.columns(
        [1.5, 1, 1], vertical_alignment="bottom"
    )
    with slider_col:
        scenario_orders = st.slider(
            "Orders per store-night",
            min_value=10,
            max_value=100,
            value=33,
            step=1,
            key="scenario_orders",
            help="Change the order volume to estimate contribution after ₹2,300 fixed store cost.",
        )
    with break_even_col:
        st.metric(
            "Break-even orders",
            f"{2300 / variable_per_order:.2f}",
            help="₹2,300 fixed nightly cost divided by selected night variable contribution per order.",
            border=True,
            height="stretch",
        )
    with scenario_col:
        scenario_profit = scenario_orders * variable_per_order - 2300
        st.metric(
            "Scenario contribution",
            format_currency(scenario_profit),
            delta="above break-even" if scenario_profit >= 0 else "below break-even",
            delta_color="normal" if scenario_profit >= 0 else "inverse",
            help="Scenario orders × variable contribution per night order − ₹2,300 fixed store cost.",
            border=True,
            height="stretch",
        )
    st.caption(
        f"Scenario uses **{format_currency(variable_per_order)}** variable contribution "
        "per night order and assumes the fixed store schedule does not change."
    )


def _delivery_period_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for period, group in df.groupby("time_period", observed=True, sort=True):
        orders = len(group)
        gmv = float(group["gmv"].sum())
        rows.append(
            {
                "Period": period,
                "Actual minutes": float(group["delivered_minutes"].mean()),
                "Promised minutes": float(group["promised_minutes"].mean()),
                "P90 minutes": float(group["delivered_minutes"].quantile(0.9)),
                "On-time rate (%)": float(group["on_time"].mean() * 100),
                "Within 10 min (%)": float((group["delivered_minutes"] <= 10).mean() * 100),
                "Refund rate (%)": (
                    float(group["refund_amount"].sum() / gmv * 100) if gmv else 0.0
                ),
                "Late orders": int((group["on_time"] == 0).sum()),
                "Orders": orders,
            }
        )
    return pd.DataFrame(rows)


def _city_delivery_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (city, period), group in df.groupby(
        ["city", "time_period"], observed=True, sort=True
    ):
        gmv = float(group["gmv"].sum())
        rows.append(
            {
                "City": city,
                "Period": period,
                "On-time rate (%)": float(group["on_time"].mean() * 100),
                "Late orders": int((group["on_time"] == 0).sum()),
                "Average minutes": float(group["delivered_minutes"].mean()),
                "Refund rate (%)": (
                    float(group["refund_amount"].sum() / gmv * 100) if gmv else 0.0
                ),
                "Refund INR": float(group["refund_amount"].sum()),
                "Gross GMV": gmv,
            }
        )
    return pd.DataFrame(rows)


def render_delivery_operations(df: pd.DataFrame) -> None:
    st.header("Delivery & operational performance", icon=":material/delivery_dining:")
    st.caption("Compare delivery promises, reliability, refunds, and the hourly workload.")

    summary = _delivery_period_summary(df)
    orders = len(df)
    gmv = float(df["gmv"].sum())
    kpis = [
        ("Average delivery time", f"{df['delivered_minutes'].mean():.2f} min", "Mean actual delivery time."),
        ("Promised time", f"{df['promised_minutes'].mean():.0f} min", "Mean customer-facing delivery promise."),
        ("On-time rate", f"{df['on_time'].mean() * 100:.2f}%", "Orders delivered within their promise."),
        ("Within 10 minutes", f"{(df['delivered_minutes'] <= 10).mean() * 100:.2f}%", "Common benchmark across day and night periods."),
        ("Refund rate", f"{df['refund_amount'].sum() / gmv * 100:.2f}%" if gmv else "—", "Refund value as a share of gross GMV."),
        ("Late deliveries", f"{int((df['on_time'] == 0).sum()):,}", f"Late orders out of {orders:,} selected deliveries."),
    ]
    _render_kpis(kpis)

    periods = _selected_periods(df)
    period_delivery = summary.set_index("Period").reindex(periods).rename_axis("Period").reset_index()
    time_options = _bar_options(
        period_delivery,
        "Period",
        ["Actual minutes", "Promised minutes"],
        value_name="Minutes",
        label_format="{c}",
        colors=[NIGHT_COLOR, DAY_COLOR],
        tooltip_fields=["Period", "Actual minutes", "Promised minutes", "P90 minutes"],
    )
    city_delivery = _city_delivery_summary(df)
    on_time_by_city = _pivot_periods(
        city_delivery,
        category="City",
        period_column="Period",
        value="On-time rate (%)",
        periods=periods,
    )
    for period in periods:
        period_city = city_delivery.loc[
            city_delivery["Period"] == period
        ].set_index("City")
        on_time_by_city[f"{period} Late orders"] = (
            period_city["Late orders"].reindex(on_time_by_city["City"]).to_numpy()
        )
        on_time_by_city[f"{period} Average minutes"] = (
            period_city["Average minutes"]
            .reindex(on_time_by_city["City"])
            .to_numpy()
        )
    on_time_options = _bar_options(
        on_time_by_city,
        "City",
        periods,
        horizontal=True,
        value_name="On-time rate",
        value_min=0,
        value_max=100,
        axis_format="{value}%",
        label_format="{c}%",
        colors=[DAY_COLOR if period == "Day" else NIGHT_COLOR for period in periods],
    )
    for series, period in zip(on_time_options["series"], periods):
        series["encode"]["tooltip"] = [
            "City",
            period,
            f"{period} Late orders",
            f"{period} Average minutes",
        ]

    benchmark = period_delivery[["Period", "On-time rate (%)", "Within 10 min (%)"]]
    benchmark_options = _bar_options(
        benchmark,
        "Period",
        ["On-time rate (%)", "Within 10 min (%)"],
        value_name="Share of orders",
        value_min=0,
        value_max=100,
        axis_format="{value}%",
        label_format="{c}%",
        colors=[POSITIVE_COLOR, NIGHT_COLOR],
    )

    refund_by_city = _pivot_periods(
        city_delivery,
        category="City",
        period_column="Period",
        value="Refund rate (%)",
        periods=periods,
    )
    for period in periods:
        period_city = city_delivery.loc[
            city_delivery["Period"] == period
        ].set_index("City")
        refund_by_city[f"{period} Refund INR"] = (
            period_city["Refund INR"].reindex(refund_by_city["City"]).to_numpy()
        )
        refund_by_city[f"{period} Gross GMV"] = (
            period_city["Gross GMV"].reindex(refund_by_city["City"]).to_numpy()
        )
    refund_options = _bar_options(
        refund_by_city,
        "City",
        periods,
        value_name="Refund rate",
        axis_format="{value}%",
        label_format="{c}%",
        colors=[DAY_COLOR if period == "Day" else NIGHT_COLOR for period in periods],
    )
    for series, period in zip(refund_options["series"], periods):
        series["encode"]["tooltip"] = [
            "City",
            period,
            f"{period} Refund INR",
            f"{period} Gross GMV",
        ]

    hourly = (
        df.groupby("order_hour", observed=True)
        .agg(
            Orders=("order_id", "size"),
            **{"Average minutes": ("delivered_minutes", "mean")},
            **{"On-time rate (%)": ("on_time", lambda values: values.mean() * 100)},
            **{"P90 minutes": ("delivered_minutes", lambda values: values.quantile(0.9))},
        )
        .reindex(range(24))
        .rename_axis("Hour")
        .reset_index()
    )
    hourly["Orders"] = hourly["Orders"].fillna(0).astype(int)
    hourly["Hour"] = _hour_labels(hourly["Hour"])
    hourly_options = _combo_options(
        hourly,
        "Hour",
        "Orders",
        "Average minutes",
        left_name="Orders",
        right_name="Minutes",
        line_color=NIGHT_COLOR,
        tooltip_fields=["Hour", "Orders", "Average minutes", "On-time rate (%)", "P90 minutes"],
    )

    st.subheader("Promise and reliability")
    first, second = st.columns(2)
    with first:
        time_options["series"][0]["itemStyle"] = {"color": NIGHT_COLOR}
        time_options["series"][1]["itemStyle"] = {"color": DAY_COLOR}
        _render_chart(
            "Actual vs promised time",
            "Mean delivery duration · P90 on hover",
            time_options,
            "Actual and promised delivery times by period, with the 90th percentile available on hover.",
            height=300,
            icon=":material/timer:",
        )
    with second:
        _render_chart(
            "On-time delivery by city",
            "Percentage axis fixed at 0–100%",
            on_time_options,
            "On-time delivery rate by city and period on a common zero-to-100 percent scale.",
            height=300,
            icon=":material/check_circle:",
        )
    st.subheader("Common delivery benchmark and refunds")
    benchmark_col, refund_col = st.columns(2)
    with benchmark_col:
        _render_chart(
            "Against a common 10-minute benchmark",
            "A stricter comparison than each period's own promise",
            benchmark_options,
            "On-time rate versus delivery within ten minutes for each period.",
            height=300,
            icon=":material/speed:",
        )
    with refund_col:
        _render_chart(
            "Refund rate by city and period",
            "Refund amount divided by gross GMV",
            refund_options,
            "Refund rate by city and delivery period; refund amount and GMV are available on hover.",
            height=330,
            icon=":material/assignment_return:",
        )
    _render_chart(
        "Hourly demand vs delivery time",
        "Orders and average delivery minutes use separate axes",
        hourly_options,
        "Hourly delivered-order volume compared with average delivery minutes; hover includes on-time rate and P90.",
        height=350,
        icon=":material/schedule:",
    )

    if "Night" in summary["Period"].values:
        night_summary = summary.loc[summary["Period"] == "Night"].iloc[0]
        st.info(
            f"Night orders average **{night_summary['Actual minutes']:.2f} minutes** "
            f"against a **{night_summary['Promised minutes']:.0f}-minute** promise, "
            f"but only **{night_summary['Within 10 min (%)']:.2f}%** finish within "
            "the common 10-minute benchmark.",
            title="Operational insight",
            icon=":material/lightbulb:",
        )


def _experiment_metric_text(metric: str, value: float) -> str:
    if metric == "Conversion Rate (pp)":
        return f"{value:.2f}%"
    if metric == "Order Frequency":
        return f"{value:.3f}"
    return format_currency(value)


def _experiment_difference_text(metric: str, value: float) -> str:
    sign = "+" if value > 0 else ""
    if metric == "Conversion Rate (pp)":
        return f"{sign}{value:.2f} pp"
    if metric == "Order Frequency":
        return f"{sign}{value:.3f}"
    return f"{sign}{format_currency(value)}"


def _experiment_effects_table(statistics: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in statistics.itertuples(index=False):
        metric = str(row.Metric)
        rows.append(
            {
                "Business metric": metric,
                "Control": _experiment_metric_text(metric, float(row.Control)),
                "Free delivery": _experiment_metric_text(
                    metric, float(row.Free_Delivery)
                ),
                "Difference": _experiment_difference_text(
                    metric, float(row.Difference)
                ),
                "95% confidence interval": (
                    f"{_experiment_difference_text(metric, float(row.Lower_95_CI))} "
                    f"to {_experiment_difference_text(metric, float(row.Upper_95_CI))}"
                ),
                "P-value": f"{float(row.P_Value):.3g}",
                "Adjusted p-value": f"{float(row.Adjusted_P_Value):.3g}",
                "Adjusted result": str(row.Adjusted_Result),
            }
        )
    return pd.DataFrame(rows)


def render_experiment_analysis(experiment: dict[str, pd.DataFrame]) -> None:
    st.header("A/B testing & experiment analysis", icon=":material/science:")
    st.caption(
        "Assignment-level results across all 42,000 assigned customers and eight weeks. "
        "These results do not change with the order-dashboard filters."
    )

    summary = experiment["summary"].set_index("experiment_group")
    control = summary.loc["control"]
    free = summary.loc["free_delivery"]
    assigned = len(experiment["assignment"])
    frequency_lift = (
        (free["Orders_Per_User"] / control["Orders_Per_User"] - 1) * 100
    )
    conversion_gap = float(free["Conversion_Rate"] - control["Conversion_Rate"])
    variable_gap = float(
        free["Variable_Margin_Per_User"] - control["Variable_Margin_Per_User"]
    )
    _render_kpis(
        [
            ("Assigned customers", f"{assigned:,}", "Includes assigned customers with no delivered order."),
            ("Control frequency", f"{control['Orders_Per_User']:.6f}", "Control night orders per assigned user."),
            ("Free delivery frequency", f"{free['Orders_Per_User']:.6f}", "Treatment night orders per assigned user."),
            ("Frequency lift", f"{frequency_lift:.2f}%", "Relative increase in orders per assigned customer."),
            ("Conversion difference", f"{conversion_gap:+.2f} pp", "Free delivery conversion minus control conversion."),
            ("Variable margin difference", format_currency(variable_gap), "Free delivery minus control variable margin per assigned user."),
        ]
    )

    arms = (
        experiment["summary"]
        .set_index("experiment_group")
        .loc[["control", "free_delivery"]]
        .rename_axis("Arm")
        .reset_index()
    )
    arms["Arm"] = arms["Arm"].replace(
        {"control": "Control", "free_delivery": "Free delivery"}
    )
    conversion = arms[
        ["Arm", "Conversion_Rate", "Assigned_Users", "Converted_Users"]
    ].rename(
        columns={
            "Conversion_Rate": "Conversion rate (%)",
            "Assigned_Users": "Assigned",
            "Converted_Users": "Converted",
        }
    )
    conversion_options = _bar_options(
        conversion,
        "Arm",
        ["Conversion rate (%)"],
        value_name="Conversion",
        axis_format="{value}%",
        label_format="{c}%",
        colors=[DAY_COLOR],
        tooltip_fields=["Arm", "Conversion rate (%)", "Assigned", "Converted"],
    )

    frequency = arms[
        ["Arm", "Orders_Per_User", "Assigned_Users", "Total_Orders"]
    ].rename(
        columns={
            "Orders_Per_User": "Orders / assigned user",
            "Assigned_Users": "Assigned",
            "Total_Orders": "Night orders",
        }
    )
    frequency_options = _bar_options(
        frequency,
        "Arm",
        ["Orders / assigned user"],
        horizontal=True,
        value_name="Orders / user",
        label_format="{c}",
        colors=[DAY_COLOR],
        tooltip_fields=[
            "Arm",
            "Orders / assigned user",
            "Night orders",
            "Assigned",
        ],
    )

    margin = arms[
        ["Arm", "Variable_Margin_Per_User", "Contribution_Per_User"]
    ].rename(
        columns={
            "Variable_Margin_Per_User": "Variable CM / user",
            "Contribution_Per_User": "Allocated CM / user",
        }
    )
    margin_options = _bar_options(
        margin,
        "Arm",
        ["Variable CM / user", "Allocated CM / user"],
        value_name="₹ / assigned user",
        zero_line=True,
        label_format="₹{c}",
        colors=[POSITIVE_COLOR, NIGHT_COLOR],
    )

    weekly = experiment["weekly"].copy()
    weekly["Week"] = weekly["Week"].astype(str)
    weekly = weekly.rename(
        columns={
            "Difference": "Gap",
            "Lower_95_CI": "Lower 95% CI",
            "Upper_95_CI": "Upper 95% CI",
            "Control": "Control frequency",
            "Free_Delivery": "Free-delivery frequency",
        }
    )
    novelty_options = _line_options(
        weekly,
        "Week",
        ["Gap", "Lower 95% CI", "Upper 95% CI"],
        value_name="Additional orders / assigned user",
        zero_line=True,
        colors={
            "Gap": NIGHT_COLOR,
            "Lower 95% CI": "#A8B0BD",
            "Upper 95% CI": "#A8B0BD",
        },
        dashed={"Lower 95% CI", "Upper 95% CI"},
        tooltip_fields={
            "Gap": ["Week", "Gap", "Control frequency", "Free-delivery frequency", "P_Value"],
            "Lower 95% CI": ["Week", "Lower 95% CI"],
            "Upper 95% CI": ["Week", "Upper 95% CI"],
        },
    )
    novelty_options["dataZoom"] = []
    effects_table = _experiment_effects_table(experiment["statistics"])

    st.subheader("Assignment impact")
    first, second = st.columns(2)
    with first:
        _render_chart(
            "Customer conversion",
            "Conversion is shown as a percentage of assigned users",
            conversion_options,
            "Conversion was 21.18% for control and 21.53% for free delivery.",
            height=300,
            icon=":material/person_add:",
        )
    with second:
        _render_chart(
            "Orders per assigned customer",
            f"Frequency lift: {frequency_lift:.2f}%",
            frequency_options,
            "Free delivery increased orders per assigned customer from 0.650129 to 0.746706.",
            height=300,
            icon=":material/shopping_cart:",
        )
    _render_chart(
        "Contribution margin per user",
        "Variable CM is primary; allocated CM includes fixed operating cost",
        margin_options,
        "Variable contribution per assigned user fell under free delivery; allocated contribution fell further after fixed store costs.",
        height=330,
        icon=":material/account_balance:",
    )

    st.subheader("Novelty effect and statistical evidence")
    trend_col, effects_col = st.columns([1.25, 1])
    with trend_col:
        _render_chart(
            "Weekly free-delivery advantage",
            "Additional night orders per assigned user · dashed lines are 95% bounds",
            novelty_options,
            "The free-delivery order-frequency gap declines from about 0.029 orders per assigned user in week one to approximately zero by week eight.",
            height=360,
            icon=":material/trending_down:",
        )
        last_week = weekly.sort_values("Week").iloc[-1]
        novelty_test = experiment["novelty"].iloc[0]
        st.caption(
            f"Week 8 gap: **{last_week['Gap']:+.5f} orders/user**. "
            f"The paired early-versus-late decline was "
            f"**{novelty_test['Result'].lower()}** (p = {float(novelty_test['P_Value']):.3g})."
        )
    with effects_col:
        with st.card(
            "Statistical significance",
            caption="Two-sided tests with multiple-testing adjustment",
            icon=":material/fact_check:",
        ):
            st.dataframe(
                effects_table,
                hide_index=True,
                height=340,
                alt="Control and free-delivery results with differences, 95 percent confidence intervals, p-values, and adjusted significance.",
            )

    conversion_effect = experiment["statistics"].loc[
        experiment["statistics"]["Metric"] == "Conversion Rate (pp)"
    ].iloc[0]
    frequency_effect = experiment["statistics"].loc[
        experiment["statistics"]["Metric"] == "Order Frequency"
    ].iloc[0]
    st.info(
        f"Conversion increased by **{conversion_gap:.2f} percentage points**, "
        f"but was not statistically conclusive (p = {float(conversion_effect['P_Value']):.3f}). "
        f"Order frequency increased by **{frequency_lift:.2f}%** and remained "
        f"significant after adjustment (adjusted p = "
        f"{float(frequency_effect['Adjusted_P_Value']):.3g}). "
        f"Variable margin per assigned user fell by **{format_currency(abs(variable_gap))}**.",
        title="Experiment read",
        icon=":material/insights:",
    )
