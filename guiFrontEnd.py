"""Tkinter graphical interface for the Apple retail database."""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

from dotenv import load_dotenv

from backEnd import (
    add_store,
    connect,
    delete_store,
    get_queries,
    get_store_records,
    get_store_sales_summary,
    run_query,
    run_read_only_query,
)


load_dotenv()


class RetailApp:
    def __init__(self, root: tk.Tk, connection: Any) -> None:
        self.root = root
        self.connection = connection
        self.root.title("Apple Store Database Viewer")
        self.root.geometry("1180x720")
        self.root.minsize(980, 620)

        try:
            self.root.tk.call("tk", "scaling", 1.0)
        except tk.TclError:
            pass

        header = ttk.Frame(root, padding=(24, 16))
        header.pack(fill="x")
        ttk.Label(
            header,
            text="Apple Store Database Viewer",
            font=("Arial", 26, "bold"),
        ).pack(side="left")

        content = ttk.Frame(root, padding=(24, 8, 24, 24))
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        left = ttk.Frame(content)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        right = ttk.Frame(content)
        right.grid(row=0, column=1, sticky="nsew")

        self.store_columns = ("Store ID", "Store Location", "Total Sales", "Gross Income")
        self.store_tree = ttk.Treeview(
            left, columns=self.store_columns, show="headings", height=16
        )
        for column in self.store_columns:
            self.store_tree.heading(column, text=column)
            self.store_tree.column(column, width=160, anchor="w")
        self.store_tree.column("Store ID", width=80)
        self.store_tree.column("Total Sales", width=110)
        self.store_tree.column("Gross Income", width=130)
        self.store_tree.pack(fill="both", expand=True)
        self.store_tree.bind("<<TreeviewSelect>>", self.on_store_selected)

        self.report_var = tk.StringVar()
        reports = get_queries()
        report_labels = [f"{report.query_id}: {report.title}" for report in reports]
        self.reports = reports
        report_combo = ttk.Combobox(
            right,
            textvariable=self.report_var,
            values=report_labels,
            state="readonly",
        )
        report_combo.pack(fill="x")
        self.report_var.set(report_labels[0])
        report_combo.bind("<<ComboboxSelected>>", self.on_report_selected)

        ttk.Label(right, text="SQL Query", font=("Arial", 11, "bold")).pack(
            anchor="w", pady=(12, 4)
        )
        self.sql_text = tk.Text(right, height=12, wrap="none")
        self.sql_text.pack(fill="x")
        self.sql_text.insert("1.0", reports[0].sql)

        query_buttons = ttk.Frame(right)
        query_buttons.pack(fill="x", pady=8)
        ttk.Button(query_buttons, text="Run Query", command=self.run_sql).pack(side="left")
        ttk.Button(query_buttons, text="Save Query As", command=self.save_query).pack(
            side="right"
        )

        ttk.Label(right, text="Query Results", font=("Arial", 11, "bold")).pack(
            anchor="w", pady=(8, 4)
        )
        self.result_frame = ttk.Frame(right)
        self.result_frame.pack(fill="both", expand=True)

        record_label = ttk.Label(right, text="Stores", font=("Arial", 14, "bold"))
        record_label.pack(anchor="w", pady=(10, 4))
        self.record_fields = {}
        for field in ("Store_ID", "Store_Name", "City", "Country"):
            row = ttk.Frame(right)
            row.pack(fill="x", pady=1)
            ttk.Label(row, text=f"{field}:", width=14).pack(side="left")
            entry = ttk.Entry(row)
            entry.pack(side="left", fill="x", expand=True)
            self.record_fields[field] = entry

        record_buttons = ttk.Frame(right)
        record_buttons.pack(fill="x", pady=8)
        ttk.Button(record_buttons, text="Add Record", command=self.add_record).pack(side="left")
        ttk.Button(record_buttons, text="Delete Record", command=self.delete_record).pack(
            side="right"
        )

        self.refresh_stores()

    def on_report_selected(self, _event: Any) -> None:
        label = self.report_var.get()
        query_id = label.split(":", 1)[0]
        selected = next((report for report in self.reports if report.query_id == query_id), None)
        if selected is None:
            return
        self.sql_text.delete("1.0", "end")
        self.sql_text.insert("1.0", selected.sql)

    def refresh_stores(self) -> None:
        for item in self.store_tree.get_children():
            self.store_tree.delete(item)
        _, rows = get_store_sales_summary(self.connection)
        for row in rows:
            store_id, name, total_sales, gross_income = row
            location = name
            _, store_rows = get_store_records(self.connection)
            store_location = next(
                (f"{name} - {city}, {country}" for sid, name, city, country in store_rows if sid == store_id),
                name,
            )
            self.store_tree.insert(
                "",
                "end",
                values=(store_id, store_location, total_sales or 0, gross_income or 0),
            )

    def on_store_selected(self, _event: Any) -> None:
        selection = self.store_tree.selection()
        if not selection:
            return
        values = self.store_tree.item(selection[0], "values")
        if not values:
            return
        store_id = str(values[0])
        _, rows = get_store_records(self.connection)
        record = next((row for row in rows if row[0] == store_id), None)
        if record:
            for field, value in zip(self.record_fields, record):
                self.record_fields[field].delete(0, "end")
                self.record_fields[field].insert(0, str(value))

    def run_sql(self) -> None:
        sql = self.sql_text.get("1.0", "end").strip()
        try:
            columns, rows = run_read_only_query(self.connection, sql)
        except Exception as error:
            messagebox.showerror("Query Error", str(error))
            return
        self.show_results(columns, rows)

    def show_results(self, columns: tuple[str, ...], rows: list[tuple[Any, ...]]) -> None:
        for child in self.result_frame.winfo_children():
            child.destroy()
        tree = ttk.Treeview(
            self.result_frame,
            columns=tuple(columns),
            show="headings",
            height=6,
        )
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=120, anchor="w")
        for row in rows[:100]:
            tree.insert("", "end", values=[str(value) for value in row])
        tree.pack(fill="both", expand=True)

    def save_query(self) -> None:
        path = filedialog.asksaveasfilename(
            defaultextension=".sql",
            filetypes=[("SQL files", "*.sql"), ("Text files", "*.txt")],
        )
        if path:
            with open(path, "w", encoding="utf-8") as destination:
                destination.write(self.sql_text.get("1.0", "end").strip())

    def add_record(self) -> None:
        values = [entry.get().strip() for entry in self.record_fields.values()]
        if not all(values):
            messagebox.showerror("Input Error", "All store fields are required.")
            return
        try:
            add_store(self.connection, *values)
        except Exception as error:
            messagebox.showerror("Add Store Error", str(error))
            return
        messagebox.showinfo("Success", "Store record added.")
        self.refresh_stores()

    def delete_record(self) -> None:
        store_id = self.record_fields["Store_ID"].get().strip()
        if not store_id:
            messagebox.showerror("Input Error", "Select or enter a store ID.")
            return
        if not messagebox.askyesno("Delete Store", f"Delete store {store_id}?"):
            return
        try:
            delete_store(self.connection, store_id)
        except Exception as error:
            messagebox.showerror("Delete Store Error", str(error))
            return
        messagebox.showinfo("Success", "Store record deleted.")
        self.refresh_stores()


def main() -> int:
    try:
        import mariadb
    except ImportError:
        print("MariaDB Connector/Python is missing. Run: python3 -m pip install -r requirements.txt")
        return 1

    try:
        connection = connect(
            host=os.getenv("DATABASE_HOST", "140.146.23.39"),
            port=int(os.getenv("DATABASE_PORT", "3306")),
            database=os.getenv("DATABASE_NAME", ""),
            user=os.getenv("DATABASE_USERNAME", ""),
        )
    except mariadb.Error as error:
        messagebox = None
        print(f"Could not connect to MariaDB: {error}")
        return 1

    root = tk.Tk()
    app = RetailApp(root, connection)
    try:
        root.mainloop()
    finally:
        connection.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
