# Parts 1-5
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