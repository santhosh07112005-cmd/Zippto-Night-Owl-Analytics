import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parent / "app.py"


class DashboardTest(unittest.TestCase):
    def test_five_views_render_their_five_requested_visuals(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=90)
        self.assertFalse(app.exception, [error.message for error in app.exception])
        self.assertEqual(len(app.metric), 6)
        self.assertEqual(app.metric[0].value, "173,726")
        self.assertEqual(len(app.echarts_chart) + len(app.dataframe), 5)
        self.assertEqual(len(app.echarts_chart), 4)
        self.assertEqual(len(app.dataframe), 1)
        self.assertEqual(app.echarts_chart[2].spec["textStyle"]["fontWeight"], 600)
        self.assertEqual(
            app.echarts_chart[2].spec["series"][0]["label"]["fontWeight"],
            700,
        )

        expected_visuals = {
            "Customers": (5, 0),
            "Profitability": (5, 0),
            "Operations": (5, 0),
            "Experiment": (4, 1),
        }
        for dashboard, (charts, tables) in expected_visuals.items():
            app.segmented_control(key="dashboard_view").set_value(dashboard).run(
                timeout=90
            )
            self.assertFalse(
                app.exception,
                f"{dashboard}: {[error.message for error in app.exception]}",
            )
            self.assertEqual(len(app.echarts_chart), charts, dashboard)
            self.assertEqual(len(app.dataframe), tables, dashboard)
            self.assertEqual(len(app.echarts_chart) + len(app.dataframe), 5, dashboard)
            expected_metrics = 8 if dashboard == "Profitability" else 6
            self.assertEqual(len(app.metric), expected_metrics, dashboard)
            for chart in app.echarts_chart:
                self.assertEqual(chart.spec["textStyle"]["fontWeight"], 600)
                for series in chart.spec["series"]:
                    label = series.get("label", {})
                    if label.get("show"):
                        self.assertEqual(label.get("fontWeight"), 700)

    def test_night_customer_kpis_match_the_order_data(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=90)
        app.segmented_control(key="dashboard_view").set_value("Customers")
        app.segmented_control(key="filter_period").set_value("Night").run(timeout=90)

        self.assertFalse(app.exception, [error.message for error in app.exception])
        self.assertEqual(len(app.metric), 6)
        self.assertEqual(app.metric[0].value, "8,968")
        self.assertEqual(app.metric[1].value, "7,687")
        self.assertEqual(app.metric[2].value, "85.72%")
        self.assertEqual(app.metric[4].value, "₹475.08")
        self.assertEqual(app.metric[5].value, "₹10.84")

    def test_city_sales_labels_show_only_rounded_currency(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=90)

        self.assertFalse(app.exception, [error.message for error in app.exception])
        chart = app.echarts_chart[2]
        self.assertEqual(
            chart.spec["series"][0]["label"]["formatter"],
            "{@SalesLabel}",
        )
        source = chart.datasets[chart.spec["dataset"]["source"]["name"]]
        self.assertEqual(source["SalesLabel"].iloc[0], "₹321.24 L")

    def test_economics_opens_on_night_and_exposes_the_break_even_simulator(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=90)
        app.segmented_control(key="dashboard_view").set_value("Profitability").run(
            timeout=90
        )

        self.assertFalse(app.exception, [error.message for error in app.exception])
        self.assertEqual(app.segmented_control(key="economics_period").value, "Night")
        self.assertEqual(app.metric[0].value, "₹113.71")
        self.assertEqual(app.metric[4].value, "-₹21.52")
        self.assertEqual(app.metric[5].value, "-₹6.32 L")
        self.assertEqual(app.metric[6].value, "47.22")
        self.assertEqual(app.slider(key="scenario_orders").value, 33)

        waterfall = app.echarts_chart[0]
        waterfall_source = waterfall.datasets[
            waterfall.spec["dataset"]["source"]["name"]
        ]
        self.assertEqual(
            waterfall.spec["series"][1]["label"]["formatter"],
            "{@IncreaseLabel}",
        )
        self.assertEqual(
            waterfall.spec["series"][1]["encode"]["tooltip"],
            ["Stage", "Increase"],
        )
        self.assertEqual(waterfall_source["IncreaseLabel"].iloc[0], "₹104.52")
        self.assertEqual(waterfall_source["DecreaseLabel"].iloc[1], "-₹2.38")
        self.assertEqual(waterfall_source["FinalLabel"].iloc[-1], "-₹21.52")

        heatmap = app.echarts_chart[3]
        heatmap_source = heatmap.datasets[heatmap.spec["dataset"]["source"]["name"]]
        self.assertEqual(
            heatmap.spec["series"][0]["label"]["formatter"],
            "{@HeatmapLabel}",
        )
        self.assertEqual(
            heatmap.spec["series"][0]["encode"]["tooltip"],
            ["Band", "City", "CM / order"],
        )
        self.assertTrue(all(len(label) <= 8 for label in heatmap_source["HeatmapLabel"]))

    def test_experiment_results_are_independent_of_main_order_filters(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=90)
        app.multiselect(key="filter_cities").set_value(["Mumbai"])
        app.segmented_control(key="filter_period").set_value("Day")
        app.segmented_control(key="dashboard_view").set_value("Experiment").run(
            timeout=90
        )

        self.assertFalse(app.exception, [error.message for error in app.exception])
        self.assertEqual(len(app.metric), 6)
        self.assertEqual(app.metric[0].value, "42,000")
        self.assertEqual(app.metric[1].value, "0.650129")
        self.assertEqual(app.metric[2].value, "0.746706")
        self.assertEqual(app.metric[3].value, "14.85%")
        self.assertEqual(app.metric[4].value, "+0.35 pp")
        self.assertEqual(app.metric[5].value, "-₹12.48")
        self.assertEqual(len(app.echarts_chart), 4)
        self.assertEqual(len(app.dataframe), 1)


if __name__ == "__main__":
    unittest.main()
