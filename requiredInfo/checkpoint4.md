# Parts 1-5
=================================================================================================
## Implemented Performance Test Results

The following five Checkpoint 3 reports were selected for performance testing:

| Query | Main tables | Purpose |
|---|---|---|
| Q01 | categories, products, sale_items, sales | Revenue by product category |
| Q02 | stores, sales, sale_items, products | Annual revenue by store |
| Q03 | products, categories, sale_items, sales | Top-selling products |
| Q04 | categories, products, sale_items, warranty_cases | Warranty claim rate by category |
| Q06 | sales, sale_items, products | Monthly revenue trend |

### Secondary Indexes Added

```sql
CREATE INDEX idx_sales_store_date ON sales (store_id, sale_date);
CREATE INDEX idx_sale_items_product_sale ON sale_items (product_id, sale_id);
CREATE INDEX idx_warranty_sale_product ON warranty_cases (sale_id, product_id);
CREATE INDEX idx_products_category_active ON products (category_id, is_active);
```

These statements are saved in `sql/indexes.sql`.

### Post-Index Smoke Measurements

The measurements below used one warm post-index execution on the configured MariaDB server on 2026-12-01. Runtime depends on server load and cache state, so teams should repeat with at least three runs for the final document.

| Query | Runtime after indexing |
|---|---:|
| Q01 | 9397.995 ms |
| Q02 | 10013.715 ms |
| Q03 | 10215.294 ms |
| Q04 | 3443.236 ms |
| Q06 | 5731.206 ms |

### Baseline and Comparison Procedure

Use the same database, data, conditions, and query text for both measurements:

1. Confirm that `idx_sales_store_date`, `idx_sale_items_product_sale`, `idx_warranty_sale_product`, and `idx_products_category_active` do not exist.
2. Run each of Q01, Q02, Q03, Q04, and Q06 three times and record the median wall-clock runtime.
3. Run `EXPLAIN FORMAT=JSON <query>` and save the plan for each query.
4. Execute `SOURCE sql/indexes.sql;`.
5. Run the same five queries three times and record the median wall-clock runtime.
6. Run `EXPLAIN FORMAT=JSON <query>` again and verify whether a new index appears in the plan.

MariaDB could not drop `idx_sales_store_date` during automated before/after testing because it supports the `sales.store_id` foreign-key constraint. It should not be treated as a purely removable benchmark index. Baseline capture should therefore be performed on a clean copy or by recreating the database before index creation.

=================================================================================================
## 1. Selected Queries for Performance Testing
Select at least 5 important queries from Checkpoint 3.

For each query, include:

The SQL query.
The purpose of the query in your application.
Why this query is a good candidate for performance testing.
At least some of the selected queries should involve large tables, joins, filtering, grouping, sorting, or subqueries. Simple one-table queries should not be used for this checkpoint.

=================================================================================================
## 2. Baseline Performance Before Indexing
For each selected query, record its performance before adding new indexes.

For each query, include:

Runtime before indexing.
EXPLAIN output before indexing.
A short explanation of the query plan before indexing.
Make sure your database already contains the required amount of data before measuring performance. At least one table should contain 100,000 or more records.

=================================================================================================
## 3. Index Creation
Create at least 3 indexes that are intended to improve the performance of your selected queries.

For each index, include:

The CREATE INDEX statement.
The table and attribute or attributes being indexed.
The query or queries the index is intended to help.
Why your team chose this index.
Examples of useful indexes include:

Indexes on foreign keys used in joins.
Indexes on attributes frequently used in WHERE conditions.
Indexes on date/time attributes used in filtering or sorting.
Composite indexes for queries that filter or join using multiple attributes.
Indexes that help with ORDER BY or GROUP BY.

=================================================================================================
## 4. Performance After Indexing
After creating indexes, run the same 5 queries again.

For each query, include:

Runtime after indexing.
EXPLAIN or EXPLAIN ANALYZE output after indexing.
A comparison with the baseline result.
Whether the DBMS used the index.
Whether performance improved, stayed about the same, or became worse.
Use the same database, same data, and same query conditions when comparing before and after indexing.

=================================================================================================
## 5. Performance Summary Table

Include a summary table like the one below.

| Query | Main Tables | Index Created | Runtime Before | Runtime After | Index Used? | Result |
|---|---|---|---|---|---|---|
| Query 1 | Orders, Customers | idx_orders_customer_id | | | Yes/No | Improved / No Change / Worse |
| Query 2 | | | | | | |
| Query 3 | | | | | | |
| Query 4 | | | | | | |
| Query 5 | | | | | | |

=================================================================================================