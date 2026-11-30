# Parts 2 and 3
=================================================================================================
2. SQL Queries
Write at least 10 SQL queries that will be used in your application.

All 10 queries must be Level 2 or Level 3. Level 1 queries do not count toward the minimum requirement.

For each query, include:

The SQL query with the query level: Level 2 or Level 3.
A short description of what the query does.
Why this query is useful in your application.
A screenshot or copied result showing that the query works.
SQL Query Level Requirement
Level

Description

#### Level 1: Standard SQL query using only one table. Level 1 queries do not count toward the 10 required queries.

#### Level 2: Query involving multiple tables, joins, or subqueries using more than one table. These queries may also include GROUP BY, HAVING, ORDER BY, aggregate functions, or built-in functions.

#### Level 3: A Level 2 query that also includes more advanced logic, such as complicated calculations, a subquery in the FROM clause, a self-join, a nested subquery in the WHERE clause, conditional logic, or another feature that goes beyond basic joins and grouping.
=================================================================================================
3. Stored Procedures
Write at least 5 stored procedures. Each stored procedure should support a meaningful application task. It should not simply wrap a SELECT * query.

For each stored procedure, include:

The stored procedure code.
The purpose of the procedure.
Input parameters, output or expected results
A screenshot or copied result showing that the procedure works.

=================================================================================================
### Q01: Revenue by product category (Level 2)

**What it does:** Calculates units sold, revenue, and distinct sales for every category.

**Why it is useful:** Comparing category demand and revenue to guide inventory and promotions.

```sql
SELECT c.category_id, c.category_name,
       SUM(si.quantity) AS units_sold,
       ROUND(SUM(p.price * si.quantity), 2) AS revenue,
       COUNT(DISTINCT s.sale_id) AS sale_count
FROM categories AS c
JOIN products AS p ON p.category_id = c.category_id
JOIN sale_items AS si ON si.product_id = p.product_id
JOIN sales AS s ON s.sale_id = si.sale_id
GROUP BY c.category_id, c.category_name
ORDER BY revenue DESC;
```

**Result:**

```text
+-------------+----------------------+------------+--------------+------------+
| category_id | category_name        | units_sold | revenue      | sale_count |
+-------------+----------------------+------------+--------------+------------+
| CAT-3       | Tablet               |     645303 | 953443623.00 |     117142 |
| CAT-10      | Accessories          |     899734 | 927115953.00 |     163849 |
| CAT-4       | Smartphone           |     834006 | 865147932.00 |     151636 |
| CAT-2       | Audio                |     707354 | 794980579.00 |     128731 |
| CAT-1       | Laptop               |     640336 | 763382551.00 |     116369 |
| CAT-5       | Wearable             |     582445 | 667537447.00 |     105521 |
| CAT-7       | Desktop              |     642140 | 538481345.00 |     116812 |
| CAT-8       | Subscription Service |     447062 | 368463489.00 |      81561 |
| CAT-6       | Streaming Device     |     192534 | 191622603.00 |      35014 |
| CAT-9       | Smart Speaker        |     130430 |  96117508.00 |      23565 |
+-------------+----------------------+------------+--------------+------------+
```

### Q02: Annual revenue by store (Level 2)

**What it does:** Aggregates yearly sales revenue and order counts for each store.

**Why it is useful:** Comparing store performance across locations and years.

```sql
SELECT st.store_id, st.store_name, YEAR(s.sale_date) AS sale_year,
       COUNT(DISTINCT s.sale_id) AS sale_count,
       ROUND(SUM(p.price * si.quantity), 2) AS revenue
FROM stores AS st
JOIN sales AS s ON s.store_id = st.store_id
JOIN sale_items AS si ON si.sale_id = s.sale_id
JOIN products AS p ON p.product_id = si.product_id
GROUP BY st.store_id, st.store_name, YEAR(s.sale_date)
ORDER BY sale_year DESC, revenue DESC;
```

**Result:**

```text
+----------+------------------------------+-----------+------------+-------------+
| store_id | store_name                   | sale_year | sale_count | revenue     |
+----------+------------------------------+-----------+------------+-------------+
| ST-12    | Apple North Michigan Avenue  |      2024 |       2604 | 15655964.00 |
| ST-34    | Apple Fukuoka                |      2024 |       2600 | 15589787.00 |
| ST-2     | Apple Union Square           |      2024 |       2550 | 15238048.00 |
| ST-11    | Apple Ala Moana              |      2024 |       2551 | 15215747.00 |
| ST-8     | Apple Pioneer Place          |      2024 |       2534 | 15205713.00 |
| ST-4     | Apple The Grove              |      2024 |       2515 | 15197692.00 |
| ST-67    | Apple Chadstone              |      2024 |       2513 | 15191874.00 |
| ST-36    | Apple Nanjing East           |      2024 |       2507 | 15152839.00 |
| ST-40    | Apple Causeway Bay           |      2024 |       2497 | 15128546.00 |
| ST-73    | Apple Covent Garden          |      2024 |       2538 | 15124787.00 |
... (375 rows in total, first 10 shown)
```

### Q03: Top-selling products (Level 2)

**What it does:** Ranks products by units sold and revenue.

**Why it is useful:** Identifying products to prioritize for stock and marketing.

```sql
SELECT p.product_id, p.product_name, c.category_name,
       SUM(si.quantity) AS units_sold,
       ROUND(SUM(p.price * si.quantity), 2) AS revenue
FROM products AS p
JOIN categories AS c ON c.category_id = p.category_id
JOIN sale_items AS si ON si.product_id = p.product_id
JOIN sales AS s ON s.sale_id = si.sale_id
GROUP BY p.product_id, p.product_name, c.category_name
ORDER BY units_sold DESC, revenue DESC
LIMIT 15;
```

**Result:**

```text
+------------+----------------------------+---------------+------------+--------------+
| product_id | product_name               | category_name | units_sold | revenue      |
+------------+----------------------------+---------------+------------+--------------+
| P-51       | Apple Watch Series 7       | Wearable      |      65739 |  94072509.00 |
| P-74       | HomePod                    | Smart Speaker |      65623 |  78878846.00 |
| P-45       | Apple Watch Series 9       | Wearable      |      65481 |  66397734.00 |
| P-39       | iPhone 13 Pro Max          | Smartphone    |      65465 |  53681300.00 |
| P-29       | iPad Pro 12.9-inch         | Tablet        |      65311 |  76217937.00 |
| P-60       | iMac with Retina Display   | Desktop       |      65252 |  22381436.00 |
| P-84       | Leather Case for iPhone    | Accessories   |      65229 |  56488314.00 |
| P-49       | Apple Watch Hermès         | Wearable      |      65206 | 111632672.00 |
| P-20       | HomePod (2nd Generation)   | Audio         |      65173 |  44904197.00 |
| P-6        | MacBook Pro 16-inch        | Laptop        |      65104 |  76757616.00 |
... (15 rows in total, first 10 shown)
```

### Q04: Warranty claim rate by category (Level 3)

**What it does:** Uses conditional aggregation to compare distinct claimed sales with total sales by category.

**Why it is useful:** Finding product categories with unusually high warranty claim rates.

```sql
SELECT c.category_name,
       COUNT(DISTINCT si.sale_id) AS sales_count,
       COUNT(DISTINCT w.claim_id) AS claim_count,
       ROUND(100.0 * COUNT(DISTINCT w.claim_id) /
             NULLIF(COUNT(DISTINCT si.sale_id), 0), 2) AS claim_rate_percent
FROM categories AS c
JOIN products AS p ON p.category_id = c.category_id
JOIN sale_items AS si ON si.product_id = p.product_id
LEFT JOIN warranty_cases AS w ON w.sale_id = si.sale_id AND w.product_id = si.product_id
GROUP BY c.category_id, c.category_name
ORDER BY claim_rate_percent DESC;
```

**Result:**

```text
+----------------------+-------------+-------------+--------------------+
| category_name        | sales_count | claim_count | claim_rate_percent |
+----------------------+-------------+-------------+--------------------+
| Smart Speaker        |       23565 |         695 |               2.95 |
| Audio                |      128731 |        3768 |               2.93 |
| Smartphone           |      151636 |        4434 |               2.92 |
| Subscription Service |       81561 |        2374 |               2.91 |
| Laptop               |      116369 |        3384 |               2.91 |
| Tablet               |      117142 |        3397 |               2.90 |
| Desktop              |      116812 |        3372 |               2.89 |
| Accessories          |      163849 |        4650 |               2.84 |
| Wearable             |      105521 |        2986 |               2.83 |
| Streaming Device     |       35014 |         940 |               2.68 |
+----------------------+-------------+-------------+--------------------+
```

### Q05: Above-category-average product prices (Level 3)

**What it does:** Uses a correlated subquery to find products priced above their category average.

**Why it is useful:** Reviewing premium-priced items within comparable product groups.

```sql
SELECT p.product_id, p.product_name, c.category_name, p.price,
       (SELECT ROUND(AVG(p2.price), 2)
        FROM products AS p2
        WHERE p2.category_id = p.category_id) AS category_average_price
FROM products AS p
JOIN categories AS c ON c.category_id = p.category_id
WHERE p.price > (
    SELECT AVG(p2.price)
    FROM products AS p2
    WHERE p2.category_id = p.category_id
)
ORDER BY c.category_name, p.price DESC;
```

**Result:**

```text
+------------+-------------------------------+----------------------+---------+------------------------+
| product_id | product_name                  | category_name        | price   | category_average_price |
+------------+-------------------------------+----------------------+---------+------------------------+
| P-87       | MagSafe Charger               | Accessories          | 1744.00 |                1030.14 |
| P-81       | Apple Pencil (2nd Generation) | Accessories          | 1506.00 |                1030.14 |
| P-89       | Lightning to USB Cable        | Accessories          | 1434.00 |                1030.14 |
| P-86       | MagSafe Battery Pack          | Accessories          | 1389.00 |                1030.14 |
| P-79       | Magic Trackpad                | Accessories          | 1242.00 |                1030.14 |
| P-85       | Silicone Case for iPhone      | Accessories          | 1210.00 |                1030.14 |
| P-77       | Magic Keyboard with Touch ID  | Accessories          | 1162.00 |                1030.14 |
| P-12       | AirPods (3rd Generation)      | Audio                | 1842.00 |                1124.82 |
| P-17       | Beats Fit Pro                 | Audio                | 1839.00 |                1124.82 |
| P-18       | Beats Solo Pro                | Audio                | 1773.00 |                1124.82 |
... (45 rows in total, first 10 shown)
```

### Q06: Monthly revenue trend (Level 3)

**What it does:** Uses a derived monthly aggregate and LAG to calculate month-over-month revenue change.

**Why it is useful:** Tracking seasonality and identifying meaningful sales increases or drops.

```sql
WITH monthly_revenue AS (
    SELECT DATE_FORMAT(s.sale_date, '%Y-%m') AS sales_month,
           SUM(p.price * si.quantity) AS revenue
    FROM sales AS s
    JOIN sale_items AS si ON si.sale_id = s.sale_id
    JOIN products AS p ON p.product_id = si.product_id
    GROUP BY DATE_FORMAT(s.sale_date, '%Y-%m')
)
SELECT sales_month, ROUND(revenue, 2) AS revenue,
       ROUND(LAG(revenue) OVER (ORDER BY sales_month), 2) AS previous_month_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY sales_month)) /
             NULLIF(LAG(revenue) OVER (ORDER BY sales_month), 0), 2) AS change_percent
FROM monthly_revenue
ORDER BY sales_month;
```

**Result:**

```text
+-------------+--------------+------------------------+----------------+
| sales_month | revenue      | previous_month_revenue | change_percent |
+-------------+--------------+------------------------+----------------+
| 2020-01     | 106891963.00 |                   NULL |           NULL |
| 2020-02     |  99162102.00 |           106891963.00 |          -7.23 |
| 2020-03     | 108589580.00 |            99162102.00 |           9.51 |
| 2020-04     | 104823207.00 |           108589580.00 |          -3.47 |
| 2020-05     | 107754080.00 |           104823207.00 |           2.80 |
| 2020-06     | 104581441.00 |           107754080.00 |          -2.94 |
| 2020-07     | 108083906.00 |           104581441.00 |           3.35 |
| 2020-08     | 107937381.00 |           108083906.00 |          -0.14 |
| 2020-09     | 104406496.00 |           107937381.00 |          -3.27 |
| 2020-10     | 107038736.00 |           104406496.00 |           2.52 |
... (59 rows in total, first 10 shown)
```

### Q07: Stores above their country average (Level 3)

**What it does:** Compares each store's total revenue with its country's average using derived tables.

**Why it is useful:** Finding high-performing locations relative to their regional peers.

```sql
SELECT store_totals.store_id, store_totals.store_name, store_totals.country,
       ROUND(store_totals.revenue, 2) AS revenue,
       ROUND(country_averages.average_revenue, 2) AS country_average
FROM (
    SELECT st.store_id, st.store_name, st.country,
           SUM(p.price * si.quantity) AS revenue
    FROM stores AS st
    JOIN sales AS s ON s.store_id = st.store_id
    JOIN sale_items AS si ON si.sale_id = s.sale_id
    JOIN products AS p ON p.product_id = si.product_id
    GROUP BY st.store_id, st.store_name, st.country
) AS store_totals
JOIN (
    SELECT country, AVG(revenue) AS average_revenue
    FROM (
        SELECT st.country, st.store_id,
               SUM(p.price * si.quantity) AS revenue
        FROM stores AS st
        JOIN sales AS s ON s.store_id = st.store_id
        JOIN sale_items AS si ON si.sale_id = s.sale_id
        JOIN products AS p ON p.product_id = si.product_id
        GROUP BY st.country, st.store_id
    ) AS per_store
    GROUP BY country
) AS country_averages ON country_averages.country = store_totals.country
WHERE store_totals.revenue > country_averages.average_revenue
ORDER BY store_totals.country, store_totals.revenue DESC;
```

**Result:**

```text
+----------+------------------------------+----------------+-------------+-----------------+
| store_id | store_name                   | country        | revenue     | country_average |
+----------+------------------------------+----------------+-------------+-----------------+
| ST-56    | Apple Southland              | Australia      | 83830993.00 |     82455957.14 |
| ST-52    | Apple Chadstone              | Australia      | 82809038.00 |     82455957.14 |
| ST-55    | Apple Highpoint              | Australia      | 82760317.00 |     82455957.14 |
| ST-54    | Apple Bondi                  | Australia      | 82470887.00 |     82455957.14 |
| ST-49    | Apple Yorkdale               | Canada         | 82695573.00 |     82148166.60 |
| ST-46    | Apple Eaton Centre           | Canada         | 82464065.00 |     82148166.60 |
| ST-36    | Apple Nanjing East           | China          | 83143180.00 |     82164499.43 |
| ST-75    | Apple Beijing SKP            | China          | 83001950.00 |     82164499.43 |
| ST-37    | Apple Sanlitun               | China          | 82717242.00 |     82164499.43 |
| ST-63    | Apple Parque La Colina       | Colombia       | 81590212.00 |     80986313.00 |
... (37 rows in total, first 10 shown)
```

### Q08: Apple financial trends (Level 3)

**What it does:** Joins annual financial tables and uses LAG to compare revenue and net income year over year.

**Why it is useful:** Showing whether company-level financial performance is improving over time.

```sql
SELECT ys.year, ys.revenue, ys.net_income, yf.total_assets, yf.employees,
       LAG(ys.revenue) OVER (ORDER BY ys.year) AS previous_year_revenue,
       ROUND(100.0 * (ys.revenue - LAG(ys.revenue) OVER (ORDER BY ys.year)) /
             NULLIF(LAG(ys.revenue) OVER (ORDER BY ys.year), 0), 2) AS revenue_growth_percent
FROM year_sales AS ys
JOIN year_financials AS yf ON yf.year = ys.year
ORDER BY ys.year;
```

**Result:**

```text
+------+-----------------+----------------+-----------------+-----------+-----------------------+------------------------+
| year | revenue         | net_income     | total_assets    | employees | previous_year_revenue | revenue_growth_percent |
+------+-----------------+----------------+-----------------+-----------+-----------------------+------------------------+
| 2009 |  42905000000.00 |  8235000000.00 |  47501000000.00 |     36800 |                  NULL |                   NULL |
| 2010 |  65225000000.00 | 14013000000.00 |  75183000000.00 |     49400 |        42905000000.00 |                  52.02 |
| 2011 | 108249000000.00 | 25922000000.00 | 116371000000.00 |     63300 |        65225000000.00 |                  65.96 |
| 2012 | 156508000000.00 | 41733000000.00 | 176064000000.00 |     76100 |       108249000000.00 |                  44.58 |
| 2013 | 170910000000.00 | 37037000000.00 | 207000000000.00 |     84400 |       156508000000.00 |                   9.20 |
| 2014 | 182795000000.00 | 39510000000.00 | 231839000000.00 |     97000 |       170910000000.00 |                   6.95 |
| 2015 | 233715000000.00 | 53394000000.00 | 290345000000.00 |    110000 |       182795000000.00 |                  27.86 |
| 2016 | 215639000000.00 | 45687000000.00 | 321686000000.00 |    116000 |       233715000000.00 |                  -7.73 |
| 2017 | 229234000000.00 | 48351000000.00 | 375319000000.00 |    123000 |       215639000000.00 |                   6.30 |
| 2018 | 265595000000.00 | 59531000000.00 | 365725000000.00 |    132000 |       229234000000.00 |                  15.86 |
... (16 rows in total, first 10 shown)
```

### Q09: Warranty claims by store and repair status (Level 2)

**What it does:** Groups warranty claims by store and status, including product details.

**Why it is useful:** Monitoring repair workload and identifying stores with open claims.

```sql
SELECT st.store_id, st.store_name, w.repair_status,
       COUNT(*) AS claim_count,
       COUNT(DISTINCT p.product_id) AS affected_products
FROM warranty_cases AS w
JOIN sales AS s ON s.sale_id = w.sale_id
JOIN stores AS st ON st.store_id = s.store_id
JOIN products AS p ON p.product_id = w.product_id
GROUP BY st.store_id, st.store_name, w.repair_status
ORDER BY claim_count DESC;
```

**Result:**

```text
+----------+------------------------------+---------------+-------------+-------------------+
| store_id | store_name                   | repair_status | claim_count | affected_products |
+----------+------------------------------+---------------+-------------+-------------------+
| ST-16    | Apple Regent Street          | Completed     |         127 |                66 |
| ST-39    | Apple Taipei 101             | Pending       |         126 |                65 |
| ST-75    | Apple Beijing SKP            | In Progress   |         124 |                66 |
| ST-54    | Apple Bondi                  | In Progress   |         122 |                68 |
| ST-31    | Apple Shinjuku               | Completed     |         120 |                65 |
| ST-47    | Apple Rideau Centre          | In Progress   |         120 |                67 |
| ST-5     | Apple SoHo                   | In Progress   |         120 |                65 |
| ST-31    | Apple Shinjuku               | In Progress   |         119 |                70 |
| ST-58    | Apple The Dubai Mall         | Pending       |         119 |                67 |
| ST-15    | Apple Downtown Brooklyn      | Rejected      |         119 |                70 |
... (300 rows in total, first 10 shown)
```

### Q10: Products in the top sales quartile (Level 3)

**What it does:** Uses a derived aggregate and window ranking to identify the top quartile of products by revenue.

**Why it is useful:** Focusing sales efforts on products that contribute most to revenue.

```sql
WITH product_revenue AS (
    SELECT p.product_id, p.product_name, c.category_name,
           SUM(p.price * si.quantity) AS revenue
    FROM products AS p
    JOIN categories AS c ON c.category_id = p.category_id
    JOIN sale_items AS si ON si.product_id = p.product_id
    JOIN sales AS s ON s.sale_id = si.sale_id
    GROUP BY p.product_id, p.product_name, c.category_name
),
ranked_products AS (
    SELECT product_id, product_name, category_name, revenue,
           NTILE(4) OVER (ORDER BY revenue DESC) AS revenue_quartile
    FROM product_revenue
)
SELECT product_id, product_name, category_name, ROUND(revenue, 2) AS revenue,
       revenue_quartile
FROM ranked_products
WHERE revenue_quartile = 1
ORDER BY revenue DESC;
```

**Result:**

```text
+------------+-------------------------------+----------------------+--------------+------------------+
| product_id | product_name                  | category_name        | revenue      | revenue_quartile |
+------------+-------------------------------+----------------------+--------------+------------------+
| P-68       | Apple Music                   | Subscription Service | 125453460.00 |                1 |
| P-58       | iMac 27-inch                  | Desktop              | 124006372.00 |                1 |
| P-25       | iPad mini (5th Generation)    | Tablet               | 123951136.00 |                1 |
| P-23       | iPad (9th Generation)         | Tablet               | 123950553.00 |                1 |
| P-17       | Beats Fit Pro                 | Audio                | 118449990.00 |                1 |
| P-8        | MacBook Air (Retina)          | Laptop               | 118110109.00 |                1 |
| P-12       | AirPods (3rd Generation)      | Audio                | 118075884.00 |                1 |
| P-31       | iPad Pro (M2)                 | Tablet               | 116029518.00 |                1 |
| P-28       | iPad Pro 11-inch              | Tablet               | 114056448.00 |                1 |
| P-2        | MacBook Air (M1)              | Laptop               | 113204453.00 |                1 |
... (23 rows in total, first 10 shown)
```

## Part 4: Stored Procedures

| Procedure | Based on | Task it supports |
|---|---|---|
| `sp_category_revenue` | Q01 | Category revenue report for one year or all years |
| `sp_store_revenue_report` | Q02 | A store manager's yearly revenue report |
| `sp_top_products` | Q03 | Best sellers overall or within one category |
| `sp_warranty_by_status` | Q09 | Warranty workload by store for a chosen status |
| `sp_update_warranty_status` | data change | Warranty desk moves a claim to a new status, with rules |
| `sp_record_sale` | data change | Point of sale saves a sale and its item in one transaction |
| `sp_refresh_store_sales` | Q02 | Rebuilds the `store_sales` summary table for a year |

### sp_category_revenue

```sql
CREATE PROCEDURE sp_category_revenue(IN p_year INT)
BEGIN
    SELECT c.category_id, c.category_name,
           SUM(si.quantity) AS units_sold,
           ROUND(SUM(p.price * si.quantity), 2) AS revenue,
           COUNT(DISTINCT s.sale_id) AS sale_count
    FROM categories AS c
    JOIN products AS p ON p.category_id = c.category_id
    JOIN sale_items AS si ON si.product_id = p.product_id
    JOIN sales AS s ON s.sale_id = si.sale_id
    WHERE p_year IS NULL OR YEAR(s.sale_date) = p_year
    GROUP BY c.category_id, c.category_name
    ORDER BY revenue DESC;
END
```

**Purpose, inputs and outputs:**

```text
Purpose : Revenue report by product category, for one year or for all years.
Input   : p_year INT  (NULL = all years)
Result  : one row per category: units_sold, revenue, sale_count
```

**Test calls and results:**

```sql
CALL sp_category_revenue(2024);
```
```text
+-------------+----------------------+------------+--------------+------------+
| category_id | category_name        | units_sold | revenue      | sale_count |
+-------------+----------------------+------------+--------------+------------+
| CAT-3       | Tablet               |     115955 | 171374631.00 |      20999 |
| CAT-10      | Accessories          |     160802 | 165584535.00 |      29207 |
| CAT-4       | Smartphone           |     148475 | 153829994.00 |      27035 |
| CAT-2       | Audio                |     126025 | 142108189.00 |      22924 |
| CAT-1       | Laptop               |     113706 | 136070435.00 |      20619 |
| CAT-5       | Wearable             |     103076 | 118316948.00 |      18761 |
| CAT-7       | Desktop              |     115549 |  96307331.00 |      20976 |
| CAT-8       | Subscription Service |      79804 |  66309568.00 |      14483 |
| CAT-6       | Streaming Device     |      34876 |  34389086.00 |       6368 |
| CAT-9       | Smart Speaker        |      23283 |  17166942.00 |       4170 |
+-------------+----------------------+------------+--------------+------------+
```

```sql
CALL sp_category_revenue(NULL);
```
```text
+-------------+----------------------+------------+--------------+------------+
| category_id | category_name        | units_sold | revenue      | sale_count |
+-------------+----------------------+------------+--------------+------------+
| CAT-3       | Tablet               |     645303 | 953443623.00 |     117142 |
| CAT-10      | Accessories          |     899734 | 927115953.00 |     163849 |
| CAT-4       | Smartphone           |     834006 | 865147932.00 |     151636 |
| CAT-2       | Audio                |     707354 | 794980579.00 |     128731 |
| CAT-1       | Laptop               |     640336 | 763382551.00 |     116369 |
| CAT-5       | Wearable             |     582445 | 667537447.00 |     105521 |
| CAT-7       | Desktop              |     642140 | 538481345.00 |     116812 |
| CAT-8       | Subscription Service |     447062 | 368463489.00 |      81561 |
| CAT-6       | Streaming Device     |     192534 | 191622603.00 |      35014 |
| CAT-9       | Smart Speaker        |     130430 |  96117508.00 |      23565 |
+-------------+----------------------+------------+--------------+------------+
```

### sp_store_revenue_report

```sql
CREATE PROCEDURE sp_store_revenue_report(IN p_store_id VARCHAR(20))
BEGIN
    IF NOT EXISTS (SELECT 1 FROM stores WHERE store_id = p_store_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Unknown store_id';
    END IF;

    SELECT st.store_id, st.store_name, YEAR(s.sale_date) AS sale_year,
           COUNT(DISTINCT s.sale_id) AS sale_count,
           ROUND(SUM(p.price * si.quantity), 2) AS revenue
    FROM stores AS st
    JOIN sales AS s ON s.store_id = st.store_id
    JOIN sale_items AS si ON si.sale_id = s.sale_id
    JOIN products AS p ON p.product_id = si.product_id
    WHERE st.store_id = p_store_id
    GROUP BY st.store_id, st.store_name, YEAR(s.sale_date)
    ORDER BY sale_year DESC;
END
```

**Purpose, inputs and outputs:**

```text
Purpose : Yearly revenue and order count for one store (a store manager's report).
Input   : p_store_id VARCHAR(20)
Result  : one row per year with sale_count and revenue; an error is raised
          if the store does not exist.
```

**Test calls and results:**

```sql
CALL sp_store_revenue_report('ST-1');
```
```text
+----------+--------------------+-----------+------------+-------------+
| store_id | store_name         | sale_year | sale_count | revenue     |
+----------+--------------------+-----------+------------+-------------+
| ST-1     | Apple Fifth Avenue |      2024 |       2467 | 14930907.00 |
| ST-1     | Apple Fifth Avenue |      2023 |       2950 | 17075387.00 |
| ST-1     | Apple Fifth Avenue |      2022 |       2833 | 17265607.00 |
| ST-1     | Apple Fifth Avenue |      2021 |       2836 | 16879172.00 |
| ST-1     | Apple Fifth Avenue |      2020 |       2971 | 17410280.00 |
+----------+--------------------+-----------+------------+-------------+
```

```sql
CALL sp_store_revenue_report('ST-999');
```
```text
--------------
CALL sp_store_revenue_report('ST-999')
--------------

ERROR 1644 (45000) at line 1: Unknown store_id
```

### sp_top_products

```sql
CREATE PROCEDURE sp_top_products(IN p_category_id VARCHAR(20), IN p_limit INT)
BEGIN
    SELECT p.product_id, p.product_name, c.category_name,
           SUM(si.quantity) AS units_sold,
           ROUND(SUM(p.price * si.quantity), 2) AS revenue
    FROM products AS p
    JOIN categories AS c ON c.category_id = p.category_id
    JOIN sale_items AS si ON si.product_id = p.product_id
    JOIN sales AS s ON s.sale_id = si.sale_id
    WHERE p_category_id IS NULL OR p.category_id = p_category_id
    GROUP BY p.product_id, p.product_name, c.category_name
    ORDER BY units_sold DESC, revenue DESC
    LIMIT p_limit;
END
```

**Purpose, inputs and outputs:**

```text
Purpose : Top-selling products, optionally limited to one category.
Input   : p_category_id VARCHAR(20) (NULL = all categories),
          p_limit INT (how many products to return)
Result  : products ranked by units sold, then revenue
```

**Test calls and results:**

```sql
CALL sp_top_products('CAT-4', 5);
```
```text
+------------+-------------------+---------------+------------+--------------+
| product_id | product_name      | category_name | units_sold | revenue      |
+------------+-------------------+---------------+------------+--------------+
| P-39       | iPhone 13 Pro Max | Smartphone    |      65465 |  53681300.00 |
| P-42       | iPhone 12 mini    | Smartphone    |      64883 | 104266981.00 |
| P-33       | iPhone 14 Plus    | Smartphone    |      64391 |  81068269.00 |
| P-44       | iPhone 12 Pro Max | Smartphone    |      64358 |  35010752.00 |
| P-32       | iPhone 14         | Smartphone    |      64280 |  94877280.00 |
+------------+-------------------+---------------+------------+--------------+
```

```sql
CALL sp_top_products(NULL, 5);
```
```text
+------------+----------------------+---------------+------------+-------------+
| product_id | product_name         | category_name | units_sold | revenue     |
+------------+----------------------+---------------+------------+-------------+
| P-51       | Apple Watch Series 7 | Wearable      |      65739 | 94072509.00 |
| P-74       | HomePod              | Smart Speaker |      65623 | 78878846.00 |
| P-45       | Apple Watch Series 9 | Wearable      |      65481 | 66397734.00 |
| P-39       | iPhone 13 Pro Max    | Smartphone    |      65465 | 53681300.00 |
| P-29       | iPad Pro 12.9-inch   | Tablet        |      65311 | 76217937.00 |
+------------+----------------------+---------------+------------+-------------+
```

### sp_warranty_by_status

```sql
CREATE PROCEDURE sp_warranty_by_status(IN p_status VARCHAR(30))
BEGIN
    IF p_status NOT IN ('Pending','In Progress','Completed','Rejected') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid repair status';
    END IF;

    SELECT st.store_id, st.store_name, w.repair_status,
           COUNT(*) AS claim_count,
           COUNT(DISTINCT p.product_id) AS affected_products
    FROM warranty_cases AS w
    JOIN sales AS s ON s.sale_id = w.sale_id
    JOIN stores AS st ON st.store_id = s.store_id
    JOIN products AS p ON p.product_id = w.product_id
    WHERE w.repair_status = p_status
    GROUP BY st.store_id, st.store_name, w.repair_status
    ORDER BY claim_count DESC;
END
```

**Purpose, inputs and outputs:**

```text
Purpose : Open warranty workload by store for a chosen repair status.
Input   : p_status VARCHAR(30)  ('Pending','In Progress','Completed','Rejected')
Result  : claims per store with that status; an error is raised if the
          status is not one of the four allowed values.
```

**Test calls and results:**

```sql
CALL sp_warranty_by_status('Pending');
```
```text
+----------+------------------------------+---------------+-------------+-------------------+
| store_id | store_name                   | repair_status | claim_count | affected_products |
+----------+------------------------------+---------------+-------------+-------------------+
| ST-39    | Apple Taipei 101             | Pending       |         126 |                65 |
| ST-58    | Apple The Dubai Mall         | Pending       |         119 |                67 |
| ST-62    | Apple Via Santa Fe           | Pending       |         118 |                66 |
| ST-30    | Apple Dubai Mall             | Pending       |         116 |                66 |
| ST-69    | Apple The Dubai Mall         | Pending       |         114 |                63 |
| ST-37    | Apple Sanlitun               | Pending       |         113 |                63 |
| ST-12    | Apple North Michigan Avenue  | Pending       |         113 |                62 |
| ST-15    | Apple Downtown Brooklyn      | Pending       |         113 |                68 |
| ST-3     | Apple Michigan Avenue        | Pending       |         113 |                67 |
| ST-56    | Apple Southland              | Pending       |         112 |                63 |
... (75 rows in total, first 10 shown)
```

```sql
CALL sp_warranty_by_status('Lost');
```
```text
--------------
CALL sp_warranty_by_status('Lost')
--------------

ERROR 1644 (45000) at line 1: Invalid repair status
```

### sp_update_warranty_status

```sql
CREATE PROCEDURE sp_update_warranty_status(
    IN  p_claim_id   VARCHAR(20),
    IN  p_new_status VARCHAR(30),
    OUT p_message    VARCHAR(100))
proc: BEGIN
    DECLARE v_old VARCHAR(30);

    SELECT repair_status INTO v_old FROM warranty_cases WHERE claim_id = p_claim_id;

    IF v_old IS NULL THEN
        SET p_message = 'Refused: claim not found';
        LEAVE proc;
    END IF;
    IF p_new_status NOT IN ('Pending','In Progress','Completed','Rejected') THEN
        SET p_message = 'Refused: invalid status';
        LEAVE proc;
    END IF;
    IF v_old IN ('Completed','Rejected') THEN
        SET p_message = CONCAT('Refused: claim is already ', v_old, ' (final)');
        LEAVE proc;
    END IF;

    UPDATE warranty_cases SET repair_status = p_new_status WHERE claim_id = p_claim_id;
    SET p_message = CONCAT('OK: ', v_old, ' -> ', p_new_status);
END
```

**Purpose, inputs and outputs:**

```text
Purpose : Move a warranty claim to a new repair status, with validation.
Input   : p_claim_id VARCHAR(20), p_new_status VARCHAR(30)
Output  : p_message VARCHAR(100) -> 'OK: ...' or the reason it was refused
Rules   : claim must exist; status must be valid; a Completed or Rejected
          claim is final and cannot be reopened.
```

**Test calls and results:**

```sql
SELECT claim_id, repair_status FROM warranty_cases WHERE claim_id='CL-100';
CALL sp_update_warranty_status('CL-100','In Progress',@m);  SELECT @m AS message;
SELECT claim_id, repair_status FROM warranty_cases WHERE claim_id='CL-100';
SELECT claim_id INTO @done FROM warranty_cases WHERE repair_status='Completed' LIMIT 1;
CALL sp_update_warranty_status(@done,'Pending',@m);        SELECT @done AS claim, @m AS message;
CALL sp_update_warranty_status('CL-100','Lost',@m);        SELECT @m AS message;
CALL sp_update_warranty_status('CL-NOPE','Pending',@m);    SELECT @m AS message;
```
```text
+----------+---------------+
| claim_id | repair_status |
+----------+---------------+
| CL-100   | Pending       |
+----------+---------------+
+----------------------------+
| message                    |
+----------------------------+
| OK: Pending -> In Progress |
+----------------------------+
+----------+---------------+
| claim_id | repair_status |
+----------+---------------+
| CL-100   | In Progress   |
+----------+---------------+
+---------+---------------------------------------------+
| claim   | message                                     |
+---------+---------------------------------------------+
| CL-1000 | Refused: claim is already Completed (final) |
+---------+---------------------------------------------+
+-------------------------+
| message                 |
+-------------------------+
| Refused: invalid status |
+-------------------------+
+--------------------------+
| message                  |
+--------------------------+
| Refused: claim not found |
+--------------------------+
```

### sp_record_sale

```sql
CREATE PROCEDURE sp_record_sale(
    IN  p_sale_id    VARCHAR(20),
    IN  p_sale_date  DATE,
    IN  p_store_id   VARCHAR(20),
    IN  p_product_id VARCHAR(20),
    IN  p_quantity   INT,
    OUT p_message    VARCHAR(100))
proc: BEGIN
    DECLARE v_price DECIMAL(10,2);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_message = 'Refused: database error, nothing saved';
    END;

    IF p_quantity IS NULL OR p_quantity <= 0 THEN
        SET p_message = 'Refused: quantity must be greater than 0';
        LEAVE proc;
    END IF;
    IF EXISTS (SELECT 1 FROM sales WHERE sale_id = p_sale_id) THEN
        SET p_message = 'Refused: sale_id already exists';
        LEAVE proc;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM stores WHERE store_id = p_store_id) THEN
        SET p_message = 'Refused: unknown store';
        LEAVE proc;
    END IF;
    SELECT price INTO v_price FROM products WHERE product_id = p_product_id;
    IF v_price IS NULL THEN
        SET p_message = 'Refused: unknown product';
        LEAVE proc;
    END IF;

    START TRANSACTION;
        INSERT INTO sales (sale_id, sale_date, store_id) VALUES (p_sale_id, p_sale_date, p_store_id);
        INSERT INTO sale_items (sale_id, product_id, quantity) VALUES (p_sale_id, p_product_id, p_quantity);
    COMMIT;

    SET p_message = CONCAT('OK: sale ', p_sale_id, ' saved, total $', FORMAT(v_price * p_quantity, 2));
END
```

**Purpose, inputs and outputs:**

```text
Purpose : Record a new sale (header + item) as one all-or-nothing transaction.
Input   : p_sale_id, p_sale_date, p_store_id, p_product_id, p_quantity
Output  : p_message -> 'OK: ... total $X' or the reason it was refused
Rules   : store and product must exist, quantity > 0, sale_id must be new.
          Any unexpected error rolls both inserts back.
```

**Test calls and results:**

```sql
CALL sp_record_sale('TEST-001','2024-10-01','ST-1','P-1',3,@m);  SELECT @m AS message;
SELECT s.sale_id, s.sale_date, s.store_id, si.product_id, si.quantity
FROM sales s JOIN sale_items si ON si.sale_id=s.sale_id WHERE s.sale_id='TEST-001';
CALL sp_record_sale('TEST-001','2024-10-01','ST-1','P-1',3,@m);  SELECT @m AS duplicate_sale;
CALL sp_record_sale('TEST-002','2024-10-01','ST-999','P-1',1,@m); SELECT @m AS bad_store;
CALL sp_record_sale('TEST-003','2024-10-01','ST-1','P-1',0,@m);   SELECT @m AS zero_quantity;
CALL sp_record_sale('TEST-004','2024-10-01','ST-1','P-999',1,@m); SELECT @m AS bad_product;
```
```text
+------------------------------------------+
| message                                  |
+------------------------------------------+
| OK: sale TEST-001 saved, total $3,447.00 |
+------------------------------------------+
+----------+------------+----------+------------+----------+
| sale_id  | sale_date  | store_id | product_id | quantity |
+----------+------------+----------+------------+----------+
| TEST-001 | 2024-10-01 | ST-1     | P-1        |        3 |
+----------+------------+----------+------------+----------+
+---------------------------------+
| duplicate_sale                  |
+---------------------------------+
| Refused: sale_id already exists |
+---------------------------------+
+------------------------+
| bad_store              |
+------------------------+
| Refused: unknown store |
+------------------------+
+------------------------------------------+
| zero_quantity                            |
+------------------------------------------+
| Refused: quantity must be greater than 0 |
+------------------------------------------+
+--------------------------+
| bad_product              |
+--------------------------+
| Refused: unknown product |
+--------------------------+
```

### sp_refresh_store_sales

```sql
CREATE PROCEDURE sp_refresh_store_sales(IN p_year INT, OUT p_rows_written INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_rows_written = -1;
    END;

    IF NOT EXISTS (SELECT 1 FROM year_sales WHERE year = p_year) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Year not found in year_sales';
    END IF;

    START TRANSACTION;
        DELETE FROM store_sales WHERE year = p_year;

        INSERT INTO store_sales (store_id, year, total_sales, total_profit)
        SELECT s.store_id, p_year,
               SUM(p.price * si.quantity),
               ROUND(SUM(p.price * si.quantity) * ys.gross_margin / 100, 2)
        FROM sales AS s
        JOIN sale_items AS si ON si.sale_id = s.sale_id
        JOIN products AS p ON p.product_id = si.product_id
        JOIN year_sales AS ys ON ys.year = p_year
        WHERE YEAR(s.sale_date) = p_year
        GROUP BY s.store_id, ys.gross_margin;

        SET p_rows_written = ROW_COUNT();
    COMMIT;
END
```

**Purpose, inputs and outputs:**

```text
Purpose : Recalculate store_sales for one year from the raw sales data, so the
          summary table stays correct after new sales are recorded.
          Profit is estimated as sales x that year's gross margin.
Input   : p_year INT (must exist in year_sales)
Output  : p_rows_written INT = number of store rows rebuilt, or -1 if it
          failed (for example a year that is not in year_sales); a failure
          changes nothing.
```

**Test calls and results:**

```sql
SELECT total_sales, total_profit FROM store_sales WHERE store_id='ST-1' AND year=2024;
CALL sp_refresh_store_sales(2024,@n);  SELECT @n AS rows_rebuilt;
SELECT total_sales, total_profit FROM store_sales WHERE store_id='ST-1' AND year=2024;
CALL sp_refresh_store_sales(2099,@n);  SELECT @n AS rows_rebuilt_bad_year;
```
```text
+-------------+--------------+
| total_sales | total_profit |
+-------------+--------------+
| 14930907.00 |   6899572.12 |
+-------------+--------------+
+--------------+
| rows_rebuilt |
+--------------+
|           75 |
+--------------+
+-------------+--------------+
| total_sales | total_profit |
+-------------+--------------+
| 14934354.00 |   6901164.98 |
+-------------+--------------+
+-----------------------+
| rows_rebuilt_bad_year |
+-----------------------+
|                    -1 |
+-----------------------+
```

The first two total values differ by exactly the $3,447 test sale recorded above (3 x $1,149), which shows the summary table was rebuilt from the sales data. The test sale was then deleted and the table rebuilt again.