# SQL Business Analysis

## Overview

DuckDB was used as the SQL engine to perform data analysis
and answer all 12 business questions for the Zippto Night
Owl project.

The SQL queries were executed directly within a Python
Jupyter Notebook using the DuckDB Python library.

## SQL Implementation

All 12 SQL queries, their execution and corresponding
results are available in the following notebook:

[05_business_questions.ipynb](../Notebook/05_business_questions.ipynb)

## SQL Concepts Used

- Data aggregation
- GROUP BY and ORDER BY
- INNER JOIN and LEFT JOIN
- Common Table Expressions (CTEs)
- Window functions (RANK)
- CASE WHEN statements
- Subqueries
- Conditional aggregation
- Date and time filtering
- Financial calculations

## Tools and Technologies

- DuckDB
- SQL
- Python
- Pandas
- Jupyter Notebook
- Visual Studio Code


## 12 Business Questions and SQL Queries

### Q1. How many delivered orders are there after cleaning?

```sql
SELECT
    COUNT(*) AS delivered_orders
FROM delivered;
```

**Answer:** 316,981 delivered orders.

---

### Q2. What is the net GMV by city since launch, ranked?

```sql
SELECT
    RANK() OVER (
        ORDER BY SUM(net_gmv) DESC
    ) AS city_rank,
    city,
    ROUND(SUM(net_gmv), 2) AS total_net_gmv
FROM post_launch
GROUP BY city
ORDER BY city_rank;
```

| Rank | City | Net GMV (INR) |
|---|---|---:|
| 1 | Bengaluru | 32,123,771.74 |
| 2 | Mumbai | 29,164,027.49 |
| 3 | Gurugram | 17,017,372.66 |
| 4 | Hyderabad | 16,815,852.52 |

**Insight:** Bengaluru generated the highest net GMV.

---

### Q3. What percentage of orders since launch are night orders?

```sql
SELECT
    COUNT(*) AS total_orders,

    SUM(
        CASE WHEN time_period = 'Night'
        THEN 1 ELSE 0 END
    ) AS night_orders,

    ROUND(
        100.0 * SUM(
            CASE WHEN time_period = 'Night'
            THEN 1 ELSE 0 END
        ) / COUNT(*), 2
    ) AS night_order_percentage

FROM post_launch;
```

**Answer:** 16.89%

Approximately one in six delivered orders occurred
during night hours.

---

### Q4. What is the average order value of night and day orders?

```sql
SELECT
    time_period,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM post_launch
GROUP BY time_period
ORDER BY time_period;
```

| Period | Orders | AOV |
|---|---:|---:|
| Day | 144,383 | ₹575.30 |
| Night | 29,343 | ₹475.08 |

**Insight:** Night average order value was approximately
17.42% lower than daytime average order value.

---

### Q5. What is the on-time delivery percentage for night and day orders?

```sql
SELECT
    time_period,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1
                ELSE 0
            END
        ) / COUNT(*), 2
    ) AS on_time_percentage

FROM post_launch

GROUP BY time_period

ORDER BY time_period;
```

| Period | On-Time Delivery |
|---|---:|
| Day | 66.58% |
| Night | 80.31% |

**Insight:** Night deliveries achieved a higher on-time
percentage under a longer promised delivery window.

---

### Q6. What is the contribution margin per order for night and day orders?

```sql
WITH total_store_cost AS (

    SELECT
        SUM(fixed_store_cost) AS store_cost
    FROM store_costs

),

margin_summary AS (

    SELECT
        time_period,
        COUNT(*) AS total_orders,
        SUM(net_revenue) AS revenue,
        SUM(rider_cost) AS rider_expense,
        SUM(packaging_cost) AS packaging_expense,

        CASE
            WHEN time_period = 'Night'
            THEN (
                SELECT store_cost
                FROM total_store_cost
            )
            ELSE 0
        END AS store_expense

    FROM economics

    GROUP BY time_period
)

SELECT
    time_period,

    ROUND(
        (
            revenue
            - rider_expense
            - packaging_expense
            - store_expense
        ) / total_orders,
        2
    ) AS cm_per_order

FROM margin_summary

ORDER BY time_period;
```

| Period | Contribution Margin per Order |
|---|---:|
| Day | ₹97.17 |
| Night | -₹21.52 |

**Insight:** Night delivery generated a negative
contribution margin after accounting for rider,
packaging and all scheduled night store expenses.

---

### Q7. Which city has the most negative contribution margin per night order?

```sql
WITH city_store_cost AS (

    SELECT
        city,
        SUM(fixed_store_cost) AS store_cost

    FROM store_costs

    GROUP BY city

),

city_margin AS (

    SELECT
        city,
        COUNT(*) AS total_orders,

        SUM(
            net_revenue
            - rider_cost
            - packaging_cost
        ) AS variable_margin

    FROM economics

    WHERE time_period = 'Night'

    GROUP BY city
)

SELECT
    m.city,

    ROUND(
        (m.variable_margin - s.store_cost)
        / m.total_orders,
        2
    ) AS cm_per_night_order

FROM city_margin m

INNER JOIN city_store_cost s
    ON m.city = s.city

ORDER BY cm_per_night_order ASC

LIMIT 1;
```

**Answer:** Hyderabad – ₹52.14 loss per night order.

---

### Q8. What is the night customer repeat rate?

```sql
WITH customer_orders AS (

    SELECT
        customer_id,
        COUNT(*) AS night_order_count

    FROM post_launch

    WHERE time_period = 'Night'

    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_night_customers,

    SUM(
        CASE
            WHEN night_order_count >= 2
            THEN 1 ELSE 0
        END
    ) AS repeat_customers,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN night_order_count >= 2
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS repeat_rate_percentage

FROM customer_orders;
```

| Metric | Result |
|---|---:|
| Night Customers | 8,968 |
| Repeat Customers | 7,687 |
| Repeat Rate | 85.72% |

**Insight:** The majority of night customers placed
at least two night orders during the observation period.

---

### Q9. What is the refund rate for night and day orders?

```sql
SELECT
    time_period,

    ROUND(SUM(gmv), 2) AS total_gmv,

    ROUND(
        SUM(refund_amount), 2
    ) AS total_refund_amount,

    ROUND(
        100.0 * SUM(refund_amount)
        / NULLIF(SUM(gmv), 0),
        2
    ) AS refund_rate_percentage

FROM post_launch

GROUP BY time_period

ORDER BY time_period;
```

| Period | Refund Rate |
|---|---:|
| Day | 1.81% |
| Night | 2.72% |

**Insight:** Night orders experienced a higher
refund rate than daytime orders.

---

### Q10. How many duplicate order rows were removed?

```sql
SELECT
    COUNT(*) AS total_raw_records,

    COUNT(DISTINCT order_id) AS unique_order_ids,

    COUNT(*) - COUNT(DISTINCT order_id)
    AS duplicate_rows_removed

FROM raw_orders;
```

| Metric | Result |
|---|---:|
| Raw Records | 340,249 |
| Unique Order IDs | 336,547 |
| Duplicate Rows | 3,702 |

**Answer:** 3,702 duplicate order rows were removed.

---

### Q11. How many raw rows contain UTC timestamps?

```sql
SELECT
    COUNT(*) AS total_raw_records,

    SUM(
        CASE
            WHEN created_at LIKE '%Z'
            THEN 1 ELSE 0
        END
    ) AS utc_records,

    SUM(
        CASE
            WHEN created_at NOT LIKE '%Z'
            THEN 1 ELSE 0
        END
    ) AS ist_records

FROM raw_orders;
```

| Timestamp Format | Records |
|---|---:|
| UTC | 102,224 |
| IST | 238,025 |
| Total | 340,249 |

**Insight:** UTC timestamps were converted into IST
before classifying daytime and nighttime deliveries.

---

### Q12. What is the percentage lift in night orders per assigned user?

```sql
WITH customer_experiment AS (

    SELECT
        a.customer_id,
        a.experiment_group,
        COUNT(p.order_id) AS night_orders

    FROM assignments a

    LEFT JOIN post_launch p
        ON a.customer_id = p.customer_id
        AND p.time_period = 'Night'

    GROUP BY
        a.customer_id,
        a.experiment_group

),

experiment_summary AS (

    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS total_night_orders,
        AVG(night_orders) AS orders_per_user

    FROM customer_experiment

    GROUP BY experiment_group

),

experiment_comparison AS (

    SELECT

        MAX(
            CASE
                WHEN experiment_group = 'free_delivery'
                THEN orders_per_user
            END
        ) AS free_delivery_rate,

        MAX(
            CASE
                WHEN experiment_group = 'control'
                THEN orders_per_user
            END
        ) AS control_rate

    FROM experiment_summary
)

SELECT

    ROUND(
        free_delivery_rate, 6
    ) AS free_delivery_orders_per_user,

    ROUND(
        control_rate, 6
    ) AS control_orders_per_user,

    ROUND(
        (
            (free_delivery_rate - control_rate)
            / NULLIF(control_rate, 0)
        ) * 100,
        2
    ) AS percentage_lift

FROM experiment_comparison;
```

| Metric | Result |
|---|---:|
| Control Group Users | 20,902 |
| Free Delivery Users | 21,098 |
| Control Orders per User | 0.650129 |
| Free Delivery Orders per User | 0.746706 |
| Percentage Lift | 14.85% |

**Insight:** Free delivery increased night order
frequency by 14.85%. All assigned customers, including
those with zero orders, were included in the analysis
using a LEFT JOIN.

---

## Key Business Findings

- Night orders contributed 16.89% of post-launch orders.
- Night average order value was 17.42% lower than daytime.
- Night contribution margin was negative at ₹21.52 per order.
- Hyderabad recorded the highest loss per night order.
- Night customer repeat rate reached 85.72%.
- Free delivery increased order frequency by 14.85%.
- Night operations generated a contribution loss of
  approximately ₹6.32 lakh over eight weeks.

## Business Recommendation

Zippto should prioritise store utilisation, targeted
delivery incentives and city-specific operational
improvements before expanding night delivery services.

## Author

**Santhosh Kumar J**

Data Analyst | India AI Open 2026 – Round 2

Python | SQL | DuckDB | Streamlit | Data Analytics