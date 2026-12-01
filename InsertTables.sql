-- Drop in child-to-parent order so the script can be re-run
-- Import marker prevents loading the large CSV dataset twice.
DROP VIEW IF EXISTS vw_product_catalog;
DROP VIEW IF EXISTS vw_store_sales;
DROP TABLE IF EXISTS dataset_imports;
DROP TABLE IF EXISTS store_sales;
DROP TABLE IF EXISTS year_financials;
DROP TABLE IF EXISTS year_sales;
DROP TABLE IF EXISTS warranty_cases;
DROP TABLE IF EXISTS sale_items;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS stores;
DROP TABLE IF EXISTS categories;

-- Product category lookup table.
CREATE TABLE categories (
  category_id   VARCHAR(20) PRIMARY KEY,
  category_name VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Store locations used by sales records.
CREATE TABLE stores (
  store_id   VARCHAR(20) PRIMARY KEY,
  store_name VARCHAR(100) NOT NULL,
  city       VARCHAR(60)  NOT NULL,
  country    VARCHAR(60)  NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Product catalog, including category and active status.
CREATE TABLE products (
  product_id   VARCHAR(20) PRIMARY KEY,
  product_name VARCHAR(120) NOT NULL,
  category_id  VARCHAR(20)  NOT NULL,
  launch_date  DATE NOT NULL,
  price        DECIMAL(10,2) NOT NULL,
  is_active    BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT chk_price CHECK (price >= 0),
  CONSTRAINT fk_prod_cat FOREIGN KEY (category_id) REFERENCES categories(category_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Sale header with date and store reference.
CREATE TABLE sales (
  sale_id   VARCHAR(20) PRIMARY KEY,
  sale_date DATE NOT NULL,
  store_id  VARCHAR(20) NOT NULL,
  CONSTRAINT fk_sale_store FOREIGN KEY (store_id) REFERENCES stores(store_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Bridge table resolving the many-to-many between sales and products
-- Product and quantity rows belonging to each sale.
CREATE TABLE sale_items (
  sale_id    VARCHAR(20) NOT NULL,
  product_id VARCHAR(20) NOT NULL,
  quantity   INT NOT NULL,
  PRIMARY KEY (sale_id, product_id),
  CONSTRAINT chk_qty CHECK (quantity > 0),
  CONSTRAINT fk_si_sale FOREIGN KEY (sale_id)    REFERENCES sales(sale_id),
  CONSTRAINT fk_si_prod FOREIGN KEY (product_id) REFERENCES products(product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Warranty claims linked to the related sale and product.
CREATE TABLE warranty_cases (
  claim_id      VARCHAR(20) PRIMARY KEY,
  sale_id       VARCHAR(20) NOT NULL,
  product_id    VARCHAR(20) NOT NULL,
  claim_date    DATE NOT NULL,
  repair_status VARCHAR(30) NOT NULL,
  CONSTRAINT chk_warranty_status CHECK (repair_status IN
    ('Pending', 'In Progress', 'Completed', 'Rejected')),
  CONSTRAINT fk_w_item FOREIGN KEY (sale_id, product_id)
    REFERENCES sale_items(sale_id, product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Annual Apple sales and earnings measures.
CREATE TABLE year_sales (
  year               INT PRIMARY KEY,
  ebitda             DECIMAL(18,2),
  revenue            DECIMAL(18,2),
  gross_profit       DECIMAL(18,2),
  operating_income   DECIMAL(18,2),
  net_income         DECIMAL(18,2),
  eps                DECIMAL(10,2),
  shares_outstanding BIGINT,
  year_close_price   DECIMAL(10,4),
  gross_margin       DECIMAL(6,2),
  pe_ratio           DECIMAL(8,2)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Annual Apple assets, liabilities, cash, and employee counts.
CREATE TABLE year_financials (
  year           INT PRIMARY KEY,
  total_assets   DECIMAL(18,2),
  cash_on_hand   DECIMAL(18,2),
  long_term_debt DECIMAL(18,2),
  total_liabilities DECIMAL(18,2),
  employees      INT,
  CONSTRAINT fk_yf_year FOREIGN KEY (year) REFERENCES year_sales(year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Optional precomputed store-level sales summary table.
CREATE TABLE store_sales (
  store_id     VARCHAR(20) NOT NULL,
  year         INT NOT NULL,
  total_sales  DECIMAL(18,2) NOT NULL DEFAULT 0,
  total_profit DECIMAL(18,2) NOT NULL DEFAULT 0,
  PRIMARY KEY (store_id, year),
  CONSTRAINT fk_ss_store FOREIGN KEY (store_id) REFERENCES stores(store_id),
  CONSTRAINT fk_ss_year  FOREIGN KEY (year)     REFERENCES year_sales(year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Tracks imported dataset row counts to avoid accidental reloads.
CREATE TABLE dataset_imports (
  dataset_name VARCHAR(50) PRIMARY KEY,
  row_count    BIGINT NOT NULL,
  imported_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Application views required by the project checkpoint.
CREATE VIEW vw_store_sales AS
SELECT st.store_id, st.store_name, st.city, st.country,
       COUNT(DISTINCT s.sale_id) AS total_sales,
       ROUND(SUM(p.price * si.quantity), 2) AS gross_income
FROM stores AS st
LEFT JOIN sales AS s ON s.store_id = st.store_id
LEFT JOIN sale_items AS si ON si.sale_id = s.sale_id
LEFT JOIN products AS p ON p.product_id = si.product_id
GROUP BY st.store_id, st.store_name, st.city, st.country;

CREATE VIEW vw_product_catalog AS
SELECT p.product_id, p.product_name, c.category_name,
       p.launch_date, p.price, p.is_active
FROM products AS p
JOIN categories AS c ON c.category_id = p.category_id;
