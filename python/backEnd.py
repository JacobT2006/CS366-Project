"""Database operations used by the terminal interface."""

from __future__ import annotations

import os
from typing import Any

from query_catalog import QueryDefinition, load_queries


def connect(
    *, host: str | None = None, port: int | None = None,
    database: str | None = None, user: str | None = None,
    password: str | None = None,
) -> Any:
    """Open a MariaDB connection using explicit settings or environment values."""
    try:
        import mariadb
    except ImportError as error:
        raise RuntimeError(
            "MariaDB Connector/Python is missing. Run: python3 -m pip install -r requirements.txt"
        ) from error

    connection_options: dict[str, Any] = {
        "user": user if user is not None else os.environ.get("DATABASE_USERNAME", ""),
        "database": database if database is not None else os.environ.get("DATABASE_NAME", ""),
        "connect_timeout": 10,
    }
    selected_password = password if password is not None else os.environ.get("DATABASE_PASSWORD")
    if selected_password:
        connection_options["password"] = selected_password
    connection_options["host"] = host or os.environ.get("DATABASE_HOST", "140.146.23.39")
    connection_options["port"] = port if port is not None else int(os.environ.get("DATABASE_PORT", "3306"))
    return mariadb.connect(**connection_options)


def _call(
    connection: Any,
    procedure: str,
    parameters: tuple[Any, ...],
) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Call a stored procedure and return its final result set."""
    cursor = connection.cursor()
    try:
        placeholders = ", ".join("?" for _ in parameters)
        cursor.execute(f"CALL {procedure}({placeholders})", parameters)
        columns: tuple[str, ...] = ()
        rows: list[tuple[Any, ...]] = []
        while True:
            if cursor.description:
                columns = tuple(item[0] for item in cursor.description)
                rows = list(cursor.fetchall())
            if not cursor.nextset():
                break
        connection.commit()
        return columns, rows
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def search_products(
    connection: Any,
    search: str | None,
    category_id: str | None,
    active: bool | None,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Search products using optional name, category, and status filters."""
    return _call(
        connection,
        "sp_search_products",
        (search or None, category_id or None, None if active is None else int(active)),
    )


def add_product(
    connection: Any,
    product_id: str,
    name: str,
    category_id: str,
    launch_date: str,
    price: str,
) -> None:
    """Insert a new active product."""
    cursor = connection.cursor()
    try:
        cursor.execute(
            """INSERT INTO products
               (product_id, product_name, category_id, launch_date, price, is_active)
               VALUES (?, ?, ?, ?, ?, TRUE)""",
            (product_id, name, category_id, launch_date, price),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def record_sale(
    connection: Any,
    sale_id: str,
    sale_date: str,
    store_id: str,
    product_id: str,
    quantity: int,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Record a sale through the database validation procedure."""
    return _call(
        connection,
        "sp_record_sale",
        (sale_id, sale_date, store_id, product_id, quantity),
    )


def update_product_price(
    connection: Any,
    product_id: str,
    new_price: str,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Change a product's price."""
    return _call(connection, "sp_update_product_price", (product_id, new_price))


def set_product_active(
    connection: Any,
    product_id: str,
    active: bool,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Activate or deactivate a product."""
    return _call(connection, "sp_set_product_active", (product_id, int(active)))


def update_warranty_status(
    connection: Any,
    claim_id: str,
    status: str,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Change a warranty claim's status."""
    return _call(connection, "sp_update_warranty_status", (claim_id, status))


def store_sales_summary(
    connection: Any,
    store_id: str | None,
    year: int | None,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Return sales totals for an optional store and year."""
    return _call(connection, "sp_store_sales_summary", (store_id or None, year))


def run_query(
    connection: Any,
    query: QueryDefinition,
    row_limit: int = 25,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]], bool]:
    """Run a report and return up to row_limit rows plus a more-results flag."""
    cursor = connection.cursor()
    try:
        cursor.execute(query.sql)
        columns = tuple(item[0] for item in (cursor.description or ()))
        rows = list(cursor.fetchmany(row_limit + 1))
        has_more = len(rows) > row_limit
        return columns, rows[:row_limit], has_more
    finally:
        cursor.close()


def get_categories(connection: Any) -> list[tuple[str, str]]:
    """Return category IDs and names for menu choices."""
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT category_id, category_name FROM categories ORDER BY category_id")
        return list(cursor.fetchall())
    finally:
        cursor.close()


def get_stores(connection: Any) -> list[tuple[str, str]]:
    """Return store IDs and names for menu choices."""
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT store_id, store_name FROM stores ORDER BY store_id")
        return list(cursor.fetchall())
    finally:
        cursor.close()


def get_store_records(connection: Any) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Return store records for the graphical store browser."""
    cursor = connection.cursor()
    try:
        cursor.execute(
            """SELECT st.store_id, st.store_name, st.city, st.country
               FROM stores AS st
               ORDER BY st.store_id"""
        )
        columns = tuple(item[0] for item in (cursor.description or ()))
        return columns, list(cursor.fetchall())
    finally:
        cursor.close()


def get_store_sales_summary(connection: Any) -> tuple[tuple[str, ...], list[tuple[Any, ...]]]:
    """Return store details with the mockup-style sales and income summary."""
    cursor = connection.cursor()
    try:
        cursor.execute(
            """SELECT st.store_id, st.store_name, st.city, st.country,
                      COUNT(DISTINCT s.sale_id) AS total_sales,
                      ROUND(SUM(p.price * si.quantity), 2) AS gross_income
               FROM stores AS st
               LEFT JOIN sales AS s ON s.store_id = st.store_id
               LEFT JOIN sale_items AS si ON si.sale_id = s.sale_id
               LEFT JOIN products AS p ON p.product_id = si.product_id
               GROUP BY st.store_id, st.store_name, st.city, st.country
               ORDER BY st.store_id"""
        )
        columns = tuple(item[0] for item in (cursor.description or ()))
        return columns, list(cursor.fetchall())
    finally:
        cursor.close()


def add_store(
    connection: Any,
    store_id: str,
    store_name: str,
    city: str,
    country: str,
) -> None:
    """Insert a store record."""
    cursor = connection.cursor()
    try:
        cursor.execute(
            """INSERT INTO stores (store_id, store_name, city, country)
               VALUES (?, ?, ?, ?)""",
            (store_id, store_name, city, country),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def delete_store(connection: Any, store_id: str) -> None:
    """Delete a store only when it has no referenced sales or summaries."""
    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM sales WHERE store_id = ?",
            (store_id,),
        )
        sales_count = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM store_sales WHERE store_id = ?",
            (store_id,),
        )
        summary_count = cursor.fetchone()[0]

        if sales_count or summary_count:
            reasons = []
            if sales_count:
                reasons.append(f"{sales_count} sale(s)")
            if summary_count:
                reasons.append(f"{summary_count} store summary row(s)")
            raise ValueError(
                f"Cannot delete store {store_id}: it is referenced by "
                + " and ".join(reasons)
                + "."
            )

        cursor.execute("DELETE FROM stores WHERE store_id = ?", (store_id,))
        if cursor.rowcount == 0:
            raise ValueError("Store does not exist.")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def run_read_only_query(
    connection: Any,
    sql: str,
    row_limit: int = 100,
) -> tuple[tuple[str, ...], list[tuple[Any, ...]], bool]:
    """Run a read-only query, returning up to row_limit rows and a truncation flag."""
    if row_limit < 1:
        raise ValueError("row_limit must be at least 1.")
    stripped = sql.strip().rstrip(";").strip()
    first_word = stripped.split(None, 1)[0].upper() if stripped else ""
    if first_word not in {"SELECT", "WITH", "SHOW", "DESCRIBE", "DESC", "EXPLAIN"}:
        raise ValueError("Only read-only SQL statements are allowed.")
    cursor = connection.cursor()
    try:
        cursor.execute(stripped)
        columns = tuple(item[0] for item in (cursor.description or ()))
        rows = list(cursor.fetchmany(row_limit + 1))
        has_more = len(rows) > row_limit
        return columns, rows[:row_limit], has_more
    finally:
        cursor.close()


def get_queries() -> tuple[QueryDefinition, ...]:
    """Load the documented report catalog from sql/queries.sql."""
    return load_queries()
