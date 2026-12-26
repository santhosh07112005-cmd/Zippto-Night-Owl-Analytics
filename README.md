# Zippto Night Owl Analytics

An interactive Streamlit dashboard and notebook-based analysis of Zippto food-delivery orders. The project explores night-time demand, customer behaviour, delivery operations, unit economics, and a free-delivery experiment.

## Dashboard

The dashboard provides five views:

- **Executive** - headline order, revenue, customer, and delivery metrics.
- **Customers** - sales and customer behaviour.
- **Profitability** - day/night unit economics and a break-even scenario simulator.
- **Operations** - delivery performance and operational trends.
- **Experiment** - results and statistical analysis for the free-delivery A/B test.

Most views can be filtered by city, week, delivery time band, experiment group, and day/night period.

## Run locally (Windows)

From the project root, create and activate a virtual environment, install the dashboard dependencies, and launch Streamlit:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade -r Dashboard\requirements.txt
python -m streamlit run Dashboard\app.py
```

Streamlit prints a local URL in the terminal, usually `http://localhost:8501`.

## Data requirements

The dashboard expects these local files:

- `Data\cleaned\orders_with_economics.csv` - required for the Executive, Customers, Profitability, and Operations views.
- `Data\raw\experiment_assignment.csv` and the experiment result CSVs in `outputs\experiment\` - required for the Experiment view.

The raw and cleaned data directories are excluded by `.gitignore`, so they may not be present in a fresh checkout. Keep the source files in `Data\raw\` and create the cleaned data and analysis outputs using the notebooks in `Notebook\`. The app displays an error with the missing file path if a required dataset is unavailable.

## Project layout

| Path | Purpose |
| --- | --- |
| `Dashboard\` | Streamlit application, views, charts, styles, and dashboard tests |
| `Data\raw\` | Source order, customer, store, rider, cost, and experiment-assignment data |
| `Data\cleaned\` | Cleaned orders and order-level economics used by the dashboard |
| `Notebook\` | Numbered notebooks for data understanding, cleaning, analysis, experiments, and forecasting |
| `outputs\` | Generated KPI, experiment, customer-behaviour, forecasting, and chart outputs |
| `static\` | Hero artwork served as a dashboard background image |
| `.streamlit\config.toml` | Dashboard theme configuration |

## Run tests

With the project dependencies installed, run the dashboard tests from the project root:

```powershell
python -m unittest discover -s Dashboard -p "test_*.py"
```

## SQL analysis questions (Q7-Q12)

The Q7 excerpt starts midway through its query and depends on definitions from the preceding SQL analysis.

```sql
FROM launch JOIN fixed_cost USING(city)
WHERE period_name='Night' GROUP BY city
ORDER BY (sum(variable_cm)-max(cost))/count(*) LIMIT 1;

-- Q8 What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?
WITH buyers AS (
  SELECT customer_id,count(*) AS n FROM launch
  WHERE period_name='Night' GROUP BY customer_id
)
SELECT round(100.0*count(*) FILTER (WHERE n>=2)/count(*),4) AS repeat_pct FROM buyers;

-- Q9 What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?
SELECT period_name, round(100.0*sum(refund_inr)/sum(gmv),4) AS refund_pct
FROM launch GROUP BY period_name ORDER BY 1;

-- Q10 How many duplicate order rows did you remove?
SELECT count(*)-count(DISTINCT order_id) AS duplicate_rows FROM raw_orders;

-- Q11 How many raw rows have timestamps stamped in UTC?
SELECT count(*) FILTER (WHERE ends_with(created_at,'Z')) AS utc_rows FROM raw_orders;

-- Q12 Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift?
WITH per_user AS (
  SELECT a.experiment_group,a.customer_id,count(l.order_id) AS n
  FROM assignments a LEFT JOIN launch l
    ON a.customer_id=l.customer_id AND l.period_name='Night'
  GROUP BY a.experiment_group,a.customer_id
), rates AS (
  SELECT avg(n) FILTER (WHERE experiment_group='free_delivery') AS free_rate,
         avg(n) FILTER (WHERE experiment_group='control') AS control_rate FROM per_user
)
SELECT round(free_rate,6) AS free_per_user, round(control_rate,6) AS control_per_user,
       round(100*(free_rate/control_rate-1),6) AS lift_pct FROM rates;
```
