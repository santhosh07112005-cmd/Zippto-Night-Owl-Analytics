import streamlit as st

from dashboard_views import (
    render_delivery_operations,
    render_executive_overview,
    render_experiment_analysis,
    render_sales_customer_behaviour,
    render_unit_economics,
)
from data_loader import load_data, load_experiment_data
from styles import apply_dashboard_styles


required_streamlit_apis = ("grid", "card", "echarts_chart")
missing_streamlit_apis = [
    api_name
    for api_name in required_streamlit_apis
    if not hasattr(st, api_name)
]
if missing_streamlit_apis:
    st.error(
        "This dashboard requires Streamlit 1.69 or newer. "
        f"The active environment is missing: {', '.join(missing_streamlit_apis)}.",
        title="Unsupported Streamlit version",
        icon=":material/error:",
    )
    st.code(
        "python -m pip install --upgrade -r Dashboard\\requirements.txt\n"
        "python -m streamlit run Dashboard\\app.py",
        language="powershell",
    )
    st.stop()


st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon=":material/insights:",
    layout="wide",
    initial_sidebar_state="collapsed",
)
apply_dashboard_styles()

DASHBOARDS = {
    "Executive": "Executive overview",
    "Customers": "Sales & customer behaviour",
    "Profitability": "Unit economics & profitability",
    "Operations": "Delivery & operational performance",
    "Experiment": "A/B testing & experiment analysis",
}


def reset_filters() -> None:
    st.session_state["filter_cities"] = cities
    st.session_state["filter_weeks"] = week_options
    st.session_state["filter_bands"] = hour_bands
    st.session_state["filter_group"] = "All"
    st.session_state["filter_period"] = "All"
    st.session_state["economics_period"] = "Night"
    st.session_state["scenario_orders"] = 33


with st.container(key="dashboard_surface"):
    with st.container(key="dashboard_hero"):
        st.title("Zippto Night Owl Analytics", icon=":material/bedtime:")
        st.caption(
            "Five focused views for executive performance, customer behaviour, "
            "unit economics, delivery operations, and experiment impact."
        )

    dashboard = st.segmented_control(
        "Dashboard",
        list(DASHBOARDS),
        default="Executive",
        key="dashboard_view",
        width="stretch",
    )
    dashboard = dashboard or "Executive"

    if dashboard == "Experiment":
        try:
            experiment = load_experiment_data()
        except (FileNotFoundError, ValueError) as error:
            st.error(str(error), icon=":material/error:")
            st.stop()
        render_experiment_analysis(experiment)
    else:
        try:
            df = load_data()
        except (FileNotFoundError, ValueError) as error:
            st.error(str(error), icon=":material/error:")
            st.stop()

        cities = sorted(df["city"].dropna().unique().tolist())
        week_options = (
            df[["week_label", "week_start"]]
            .drop_duplicates()
            .sort_values("week_start")["week_label"]
            .tolist()
        )
        hour_bands = (
            df[["hour_band", "order_hour"]]
            .dropna()
            .drop_duplicates(subset="hour_band")
            .sort_values("order_hour")["hour_band"]
            .tolist()
        )
        groups = sorted(df["experiment_label"].dropna().unique().tolist())

        with st.container(border=True):
            period_col, filters_col, reset_col = st.columns(
                [1.3, 0.65, 0.55],
                vertical_alignment="bottom",
            )
            with period_col:
                if dashboard == "Profitability":
                    selected_period = st.segmented_control(
                        "Delivery period",
                        ["Night", "Day"],
                        default="Night",
                        key="economics_period",
                        width="stretch",
                    )
                else:
                    selected_period = st.segmented_control(
                        "Delivery period",
                        ["All", "Day", "Night"],
                        default="All",
                        key="filter_period",
                        width="stretch",
                    )
            with filters_col:
                with st.popover(
                    "Filters",
                    icon=":material/tune:",
                    width="stretch",
                ):
                    st.multiselect(
                        "Cities",
                        options=cities,
                        default=cities,
                        key="filter_cities",
                        help="Clear the selection to include every city.",
                    )
                    st.multiselect(
                        "Weeks",
                        options=week_options,
                        default=week_options,
                        key="filter_weeks",
                        help="Clear the selection to include every week.",
                    )
                    st.multiselect(
                        "Time bands",
                        options=hour_bands,
                        default=hour_bands,
                        key="filter_bands",
                        help="Clear the selection to include every time band.",
                    )
                    st.selectbox(
                        "Experiment group",
                        options=["All", *groups],
                        key="filter_group",
                    )
            with reset_col:
                st.button(
                    "Reset",
                    icon=":material/restart_alt:",
                    on_click=reset_filters,
                    width="stretch",
                    help="Restore all cities, weeks, time bands, and delivery periods.",
                )

        selected_cities = st.session_state.get("filter_cities") or cities
        selected_weeks = st.session_state.get("filter_weeks") or week_options
        selected_bands = st.session_state.get("filter_bands") or hour_bands
        selected_group = st.session_state.get("filter_group", "All")

        common_orders = df.loc[
            df["city"].isin(selected_cities)
            & df["week_label"].isin(selected_weeks)
            & df["hour_band"].isin(selected_bands)
        ].copy()
        if selected_group != "All":
            common_orders = common_orders.loc[
                common_orders["experiment_label"] == selected_group
            ]

        if dashboard == "Profitability":
            selected_period = selected_period or "Night"
        else:
            selected_period = selected_period or "All"

        filtered = (
            common_orders
            if selected_period == "All"
            else common_orders.loc[common_orders["time_period"] == selected_period]
        )

        active_filters = [
            "All cities"
            if selected_cities == cities
            else ", ".join(selected_cities),
            f"{len(selected_weeks)} week(s)",
            selected_period.lower() + " orders",
            f"{len(selected_bands)} time band(s)",
        ]
        if selected_group != "All":
            active_filters.append(selected_group)
        st.caption(
            f"Showing **{len(filtered):,} orders** · " + " · ".join(active_filters)
        )

        if filtered.empty:
            st.warning(
                "No delivered orders match these filters. Widen the week or time-band "
                "selection, or choose another city or experiment group.",
                title="No matching orders",
                icon=":material/filter_alt_off:",
            )
            st.stop()

        if dashboard == "Executive":
            render_executive_overview(filtered)
        elif dashboard == "Customers":
            render_sales_customer_behaviour(filtered)
        elif dashboard == "Profitability":
            night_orders = common_orders.loc[common_orders["time_period"] == "Night"]
            render_unit_economics(
                filtered,
                common_orders,
                night_orders,
                selected_period,
            )
        elif dashboard == "Operations":
            render_delivery_operations(filtered)
