import pandas as pd


DAY_COLOR = "#1687E8"
NIGHT_COLOR = "#8157E5"
ON_TIME_COLOR = "#159B77"
LATE_COLOR = "#E66B73"
POSITIVE_COLOR = "#159B77"
NEGATIVE_COLOR = "#E05260"
CITY_COLORS = ["#5368E8", "#18A999", "#EC8B40", "#D856A5"]


def _base_options() -> dict:
    return {
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "grid": {
            "left": 18,
            "right": 30,
            "top": 38,
            "bottom": 22,
            "containLabel": True,
        },
        "xAxis": {
            "axisLine": {"show": False},
            "axisTick": {"show": False},
            "splitLine": {"lineStyle": {"type": "dashed"}},
        },
        "yAxis": {
            "axisLine": {"show": False},
            "axisTick": {"show": False},
        },
    }


def weekly_trend(df: pd.DataFrame) -> dict:
    periods = [
        period
        for period in ("Day", "Night")
        if period in df["time_period"].dropna().unique()
    ]
    data = (
        df.groupby(["week_start", "time_period"], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(columns=periods, fill_value=0)
        .sort_index()
        .rename_axis("week_start")
        .reset_index()
    )
    data["Week"] = data["week_start"].dt.strftime("%d %b")

    options = _base_options()
    options.update(
        {
            "legend": {"top": 0, "right": 0},
            "tooltip": {"trigger": "axis"},
            "xAxis": {
                "type": "category",
                "boundaryGap": False,
                "axisTick": {"show": False},
            },
            "yAxis": {
                "type": "value",
                "name": "Delivered orders",
                "minInterval": 1,
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "dataZoom": [{"type": "inside", "start": 0, "end": 100}],
            "dataset": {"source": data[["Week", *periods]]},
            "series": [
                {
                    "name": period,
                    "type": "line",
                    "smooth": True,
                    "showSymbol": True,
                    "symbolSize": 7,
                    "lineStyle": {"width": 3},
                    "areaStyle": {"opacity": 0.08},
                    "encode": {"x": "Week", "y": period},
                    "itemStyle": {
                        "color": DAY_COLOR if period == "Day" else NIGHT_COLOR
                    },
                }
                for period in periods
            ],
        }
    )
    return options


def city_revenue(df: pd.DataFrame) -> dict:
    data = (
        df.groupby("city", observed=True)["net_gmv"]
        .sum()
        .div(100000)
        .rename("Net sales (₹ lakh)")
        .sort_values()
        .rename_axis("City")
        .reset_index()
    )

    options = _base_options()
    options.update(
        {
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
                "valueFormatter": "compact",
            },
            "xAxis": {
                "type": "value",
                "name": "₹ lakh",
                "axisLabel": {"formatter": "compact"},
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "yAxis": {"type": "category"},
            "visualMap": {
                "show": False,
                "dimension": 0,
                "pieces": [
                    {"value": city, "color": CITY_COLORS[index % len(CITY_COLORS)]}
                    for index, city in enumerate(data["City"])
                ],
            },
            "dataset": {"source": data},
            "series": [
                {
                    "type": "bar",
                    "encode": {"x": "Net sales (₹ lakh)", "y": "City"},
                    "label": {
                        "show": True,
                        "position": "right",
                        "formatter": "compact",
                    },
                }
            ],
        }
    )
    return options


def hourly_demand(df: pd.DataFrame) -> dict:
    data = (
        df.groupby("order_hour")
        .size()
        .reindex(range(24), fill_value=0)
        .rename("Orders")
        .rename_axis("Hour")
        .reset_index()
    )
    data["Hour"] = data["Hour"].map(lambda hour: f"{hour:02d}:00")

    options = _base_options()
    options.update(
        {
            "tooltip": {"trigger": "axis"},
            "xAxis": {
                "type": "category",
                "axisLabel": {"interval": 2},
                "axisTick": {"show": False},
            },
            "yAxis": {
                "type": "value",
                "name": "Delivered orders",
                "minInterval": 1,
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "dataset": {"source": data},
            "series": [
                {
                    "type": "line",
                    "smooth": True,
                    "showSymbol": False,
                    "lineStyle": {"width": 3, "color": "#E27A32"},
                    "areaStyle": {"opacity": 0.16, "color": "#E27A32"},
                    "encode": {"x": "Hour", "y": "Orders"},
                }
            ],
        }
    )
    return options


def city_period_mix(df: pd.DataFrame) -> dict:
    periods = [
        period
        for period in ("Day", "Night")
        if period in df["time_period"].dropna().unique()
    ]
    data = (
        df.groupby(["city", "time_period"], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(columns=periods, fill_value=0)
    )
    data["Total"] = data.sum(axis=1)
    data = (
        data.sort_values("Total")
        .drop(columns="Total")
        .rename_axis("City")
        .reset_index()
    )

    options = _base_options()
    options.update(
        {
            "legend": {"top": 0, "right": 0},
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "xAxis": {
                "type": "value",
                "name": "Delivered orders",
                "minInterval": 1,
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "yAxis": {"type": "category"},
            "dataset": {"source": data},
            "series": [
                {
                    "name": period,
                    "type": "bar",
                    "stack": "orders",
                    "encode": {"x": period, "y": "City"},
                    "itemStyle": {
                        "color": DAY_COLOR if period == "Day" else NIGHT_COLOR
                    },
                    "label": {
                        "show": True,
                        "position": "inside",
                        "formatter": "compact",
                        "color": "#FFFFFF",
                    },
                }
                for period in periods
            ],
        }
    )
    return options


def delivery_performance(df: pd.DataFrame) -> dict:
    data = (
        df.groupby("time_period", observed=True)["on_time"]
        .mean()
        .mul(100)
        .round(1)
        .rename("On time")
        .to_frame()
    )
    data["Late"] = (100 - data["On time"]).round(1)
    data = data.reindex(
        [period for period in ("Day", "Night") if period in data.index]
    )
    data = data.rename_axis("Delivery window").reset_index()

    options = _base_options()
    options.update(
        {
            "legend": {"top": 0, "right": 0},
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "xAxis": {
                "type": "category",
                "axisTick": {"show": False},
            },
            "yAxis": {
                "type": "value",
                "name": "Share of orders",
                "min": 0,
                "max": 100,
                "axisLabel": {"formatter": "{value}%"},
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "dataset": {"source": data},
            "series": [
                {
                    "name": "On time",
                    "type": "bar",
                    "stack": "delivery",
                    "encode": {"x": "Delivery window", "y": "On time"},
                    "itemStyle": {"color": ON_TIME_COLOR},
                    "label": {
                        "show": True,
                        "position": "inside",
                        "formatter": "{c}%",
                        "color": "#FFFFFF",
                    },
                },
                {
                    "name": "Late",
                    "type": "bar",
                    "stack": "delivery",
                    "encode": {"x": "Delivery window", "y": "Late"},
                    "itemStyle": {"color": LATE_COLOR},
                    "label": {
                        "show": True,
                        "position": "inside",
                        "formatter": "{c}%",
                        "color": "#FFFFFF",
                    },
                },
            ],
        }
    )
    return options


def refund_rate_by_city(df: pd.DataFrame) -> dict:
    data = (
        df.groupby("city", observed=True)
        .agg(refunds=("refund_amount", "sum"), gmv=("gmv", "sum"))
        .assign(
            refund_rate=lambda values: (
                values["refunds"] / values["gmv"] * 100
            ).round(2)
        )
        .sort_values("refund_rate")
        .rename_axis("City")
        .reset_index()
        .rename(columns={"refund_rate": "Refunded GMV (%)"})
    )

    options = _base_options()
    options.update(
        {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "xAxis": {
                "type": "value",
                "name": "Refunded GMV",
                "min": 0,
                "axisLabel": {"formatter": "{value}%"},
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "yAxis": {"type": "category"},
            "dataset": {"source": data[["City", "Refunded GMV (%)"]]},
            "series": [
                {
                    "type": "bar",
                    "encode": {"x": "Refunded GMV (%)", "y": "City"},
                    "itemStyle": {"color": "#D856A5"},
                    "label": {
                        "show": True,
                        "position": "right",
                        "formatter": "{c}%",
                    },
                }
            ],
        }
    )
    return options


def city_profitability(df: pd.DataFrame) -> dict:
    data = (
        df.groupby("city", observed=True)["contribution_margin"]
        .mean()
        .round(2)
        .rename("Contribution / order")
        .sort_values()
        .rename_axis("City")
        .reset_index()
    )

    options = _base_options()
    options.update(
        {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "xAxis": {
                "type": "value",
                "name": "₹ per order",
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "yAxis": {"type": "category"},
            "visualMap": {
                "show": False,
                "dimension": 1,
                "pieces": [
                    {"lte": 0, "color": NEGATIVE_COLOR},
                    {"gt": 0, "color": POSITIVE_COLOR},
                ],
            },
            "dataset": {"source": data},
            "series": [
                {
                    "type": "bar",
                    "encode": {"x": "Contribution / order", "y": "City"},
                    "label": {
                        "show": True,
                        "position": "right",
                        "formatter": "₹{c}",
                    },
                    "markLine": {
                        "symbol": "none",
                        "lineStyle": {"type": "dashed"},
                        "data": [{"xAxis": 0}],
                    },
                }
            ],
        }
    )
    return options


def hour_band_profitability(df: pd.DataFrame) -> dict:
    data = (
        df.groupby("hour_band", observed=True)["contribution_margin"]
        .mean()
        .round(2)
        .rename("Contribution / order")
        .sort_values()
        .rename_axis("Time band")
        .reset_index()
    )

    options = _base_options()
    options.update(
        {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "xAxis": {
                "type": "value",
                "name": "₹ per order",
                "splitLine": {"lineStyle": {"type": "dashed"}},
            },
            "yAxis": {"type": "category"},
            "visualMap": {
                "show": False,
                "dimension": 1,
                "pieces": [
                    {"lte": 0, "color": NEGATIVE_COLOR},
                    {"gt": 0, "color": POSITIVE_COLOR},
                ],
            },
            "dataset": {"source": data},
            "series": [
                {
                    "type": "bar",
                    "encode": {"x": "Contribution / order", "y": "Time band"},
                    "label": {
                        "show": True,
                        "position": "right",
                        "formatter": "₹{c}",
                    },
                    "markLine": {
                        "symbol": "none",
                        "lineStyle": {"type": "dashed"},
                        "data": [{"xAxis": 0}],
                    },
                }
            ],
        }
    )
    return options
