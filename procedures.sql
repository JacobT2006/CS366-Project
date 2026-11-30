-- stored_procedures.sql : Part 3 stored procedures (built from queries Q01, Q02, Q03, Q06, Q09)
-- Run with:  SOURCE ~/stored_procedures.sql;
-- Each procedure can be re-run safely (DROP PROCEDURE IF EXISTS first).

DELIMITER $$

-- ---------------------------------------------------------------------------
-- SP1 | Based on Q01
-- Purpose : Revenue report by product category, for one year or for all years.
-- Input   : p_year INT  (NULL = all years)
-- Result  : one row per category: units_sold, revenue, sale_count
-- ---------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_category_revenue$$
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
END$$

-- ---------------------------------------------------------------------------
-- SP2 | Based on Q02
-- Purpose : Yearly revenue and order count for one store (a store manager's report).
-- Input   : p_store_id VARCHAR(20)
-- Result  : one row per year with sale_count and revenue; an error is raised
--           if the store does not exist.
-- ---------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_store_revenue_report$$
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
END$$

-- ---------------------------------------------------------------------------
-- SP3 | Based on Q03
-- Purpose : Top-selling products, optionally limited to one category.
-- Input   : p_category_id VARCHAR(20) (NULL = all categories),
--           p_limit INT (how many products to return)
-- Result  : products ranked by units sold, then revenue
-- ---------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_top_products$$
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
END$$

-- ---------------------------------------------------------------------------
-- SP4 | Based on Q09
-- Purpose : Open warranty workload by store for a chosen repair status.
-- Input   : p_status VARCHAR(30)  ('Pending','In Progress','Completed','Rejected')
-- Result  : claims per store with that status; an error is raised if the
--           status is not one of the four allowed values.
-- ---------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_warranty_by_status$$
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
END$$

-- ---------------------------------------------------------------------------
-- SP5 | Data change (warranty desk)
-- Purpose : Move a warranty claim to a new repair status, with validation.
-- Input   : p_claim_id VARCHAR(20), p_new_status VARCHAR(30)
-- Output  : p_message VARCHAR(100) -> 'OK: ...' or the reason it was refused
-- Rules   : claim must exist; status must be valid; a Completed or Rejected
--           claim is final and cannot be reopened.
-- ---------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_update_warranty_status$$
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
END$$

-- ---------------------------------------------------------------------------
-- SP6 | Data change (point of sale)
-- Purpose : Record a new sale (header + item) as one all-or-nothing transaction.
-- Input   : p_sale_id, p_sale_date, p_store_id, p_product_id, p_quantity
-- Output  : p_message -> 'OK: ... total $X' or the reason it was refused
-- Rules   : store and product must exist, quantity > 0, sale_id must be new.
--           Any unexpected error rolls both inserts back.
-- ---------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_record_sale$$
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
END$$

-- ---------------------------------------------------------------------------
-- SP7 | Based on Q02 (rebuilds the summary table)
-- Purpose : Recalculate store_sales for one year from the raw sales data, so the
--           summary table stays correct after new sales are recorded.
--           Profit is estimated as sales x that year's gross margin.
-- Input   : p_year INT (must exist in year_sales)
-- Output  : p_rows_written INT = number of store rows rebuilt, or -1 if it
--           failed (for example a year that is not in year_sales); a failure
--           changes nothing.
-- ---------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_refresh_store_sales$$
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
END$$

DELIMITER ;