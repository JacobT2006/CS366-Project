-- Checkpoint 4 secondary indexes.
-- Run the five selected queries and capture EXPLAIN output before this file.

CREATE INDEX idx_sales_store_date ON sales (store_id, sale_date);
CREATE INDEX idx_sale_items_product_sale ON sale_items (product_id, sale_id);
CREATE INDEX idx_warranty_sale_product ON warranty_cases (sale_id, product_id);
CREATE INDEX idx_products_category_active ON products (category_id, is_active);
