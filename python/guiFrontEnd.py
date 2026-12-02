"""Tkinter graphical interface for the Apple retail database."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from tkinter import filedialog, messagebox, ttk
from typing import Any, Callable

from dotenv import load_dotenv

from backEnd import (
    add_store,
    connect,
    delete_store,
    get_queries,
    get_store_sales_summary,
    run_read_only_query,
)


load_dotenv()


class RetailApp:
    def __init__(self, root: tk.Tk, role: str) -> None:
        if role not in {"user", "admin"}:
            raise ValueError(f"Unknown role: {role}")
        self.root = root
        self.is_admin = role == "admin"
        self.store_records: dict[str, tuple[Any, ...]] = {}
        self.background_results: Queue[
            tuple[Callable[[Any], None], Any, Exception | None, str]
        ] = Queue()
        self.background_tasks: Queue[
            tuple[Callable[[Any], Any], Callable[[Any], None], str]
        ] = Queue()
        Thread(target=self._background_worker, daemon=True).start()
        self.root.after(50, self._process_background_results)
        role_name = "Admin" if self.is_admin else "User"
        self.root.title(f"Apple Store Database Viewer - {role_name}")
        self.root.geometry("1260x800")
        self.root.minsize(1080, 700)
        self._configure_styles()

        try:
            self.root.tk.call("tk", "scaling", 1.0)
        except tk.TclError:
            pass

        logo_path = (
            Path(__file__).resolve().parent.parent
            / "Assets"
            / "Apple_logo_black.png"
        )
        self.apple_logo = tk.PhotoImage(file=str(logo_path)).subsample(2, 2)
        self.root.iconphoto(True, self.apple_logo)

        header = ttk.Frame(root, style="Header.TFrame", padding=(30, 16))
        header.pack(fill="x")
        ttk.Label(header, image=self.apple_logo, style="Header.TLabel").pack(
            side="left", padx=(0, 18)
        )
        heading = ttk.Frame(header, style="Header.TFrame")
        heading.pack(side="left", fill="y")
        ttk.Label(
            heading,
            text="Apple Store Database Viewer",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            heading,
            text="RETAIL PERFORMANCE  /  DATABASE REPORTS",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))
        role_style = "Role.Admin.TLabel" if self.is_admin else "Role.User.TLabel"
        ttk.Label(header, text=f"{role_name.upper()} MODE", style=role_style).pack(
            side="right", anchor="center"
        )

        content = ttk.Frame(root, padding=(24, 22, 24, 24))
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        left = ttk.Frame(content, style="Card.TFrame", padding=18)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        left.columnconfigure(0, weight=1)
        left.rowconfigure(2, weight=1)
        right = ttk.Frame(content, style="Card.TFrame", padding=18)
        right.grid(row=0, column=1, sticky="nsew")

        ttk.Label(left, text="Store performance", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            left,
            text="Sales volume and gross income by location",
            style="Muted.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(3, 14))
        self.store_columns = ("Store ID", "Store Location", "Total Sales", "Gross Income")
        store_table = ttk.Frame(left, style="CardInner.TFrame")
        store_table.grid(row=2, column=0, sticky="nsew")
        store_table.rowconfigure(0, weight=1)
        store_table.columnconfigure(0, weight=1)
        self.store_tree = ttk.Treeview(
            store_table,
            columns=self.store_columns,
            show="headings",
            height=16,
            style="App.Treeview",
        )
        for column in self.store_columns:
            self.store_tree.heading(column, text=column)
            self.store_tree.column(column, width=160, anchor="w")
        self.store_tree.column("Store ID", width=80)
        self.store_tree.column("Total Sales", width=110)
        self.store_tree.column("Gross Income", width=130)
        store_scroll = ttk.Scrollbar(
            store_table, orient="vertical", command=self.store_tree.yview
        )
        self.store_tree.configure(yscrollcommand=store_scroll.set)
        self.store_tree.grid(row=0, column=0, sticky="nsew")
        store_scroll.grid(row=0, column=1, sticky="ns")
        self.store_tree.bind("<<TreeviewSelect>>", self.on_store_selected)
        self.status_var = tk.StringVar(value="Loading stores...")
        ttk.Label(left, textvariable=self.status_var, style="Muted.TLabel").grid(
            row=3, column=0, sticky="w", pady=(10, 0)
        )

        self.report_var = tk.StringVar()
        reports = get_queries()
        report_labels = [f"{report.query_id}: {report.title}" for report in reports]
        self.reports = reports
        ttk.Label(right, text="Explore reports", style="Section.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            right,
            text="Select a saved report or edit SQL in Admin mode.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(3, 12))
        report_combo = ttk.Combobox(
            right,
            textvariable=self.report_var,
            values=report_labels,
            state="readonly",
        )
        report_combo.pack(fill="x", ipady=4)
        self.report_var.set(report_labels[0])
        report_combo.bind("<<ComboboxSelected>>", self.on_report_selected)

        self.selected_report = reports[0]
        if self.is_admin:
            ttk.Label(right, text="SQL query", style="MinorHeading.TLabel").pack(
                anchor="w", pady=(16, 6)
            )
            self.sql_text = tk.Text(right, height=8, wrap="none")
            self.sql_text.configure(
                background="#fbfbfd",
                foreground="#1d1d1f",
                insertbackground="#1d1d1f",
                highlightthickness=1,
                highlightbackground="#d2d2d7",
                highlightcolor="#0071e3",
                relief="flat",
                padx=10,
                pady=8,
                font=("TkFixedFont", 10),
            )
            self.sql_text.pack(fill="x")
            self.sql_text.insert("1.0", reports[0].sql)

        query_buttons = ttk.Frame(right, style="CardInner.TFrame")
        query_buttons.pack(fill="x", pady=8)
        self.run_query_button = ttk.Button(
            query_buttons,
            text="Run report",
            command=self.run_sql,
            style="Accent.TButton",
        )
        self.run_query_button.pack(side="left")
        if self.is_admin:
            ttk.Button(query_buttons, text="Save Query As", command=self.save_query).pack(
                side="right"
            )

        ttk.Label(right, text="Query results", style="MinorHeading.TLabel").pack(
            anchor="w", pady=(10, 6)
        )
        self.result_frame = ttk.Frame(right, style="CardInner.TFrame")
        self.result_frame.pack(fill="both", expand=True)

        self.record_fields = {}
        if self.is_admin:
            ttk.Separator(right).pack(fill="x", pady=(14, 12))
            record_label = ttk.Label(
                right, text="Store management", style="MinorHeading.TLabel"
            )
            record_label.pack(anchor="w", pady=(0, 8))
            for field in ("Store_ID", "Store_Name", "City", "Country"):
                row = ttk.Frame(right, style="CardInner.TFrame")
                row.pack(fill="x", pady=3)
                ttk.Label(row, text=f"{field.replace('_', ' ')}:", width=14).pack(
                    side="left"
                )
                entry = ttk.Entry(row)
                entry.pack(side="left", fill="x", expand=True, ipady=3)
                self.record_fields[field] = entry

            record_buttons = ttk.Frame(right, style="CardInner.TFrame")
            record_buttons.pack(fill="x", pady=(10, 0))
            self.add_button = ttk.Button(
                record_buttons,
                text="Add store",
                command=self.add_record,
                style="Accent.TButton",
            )
            self.add_button.pack(side="left")
            self.delete_button = ttk.Button(
                record_buttons, text="Delete store", command=self.delete_record
            )
            self.delete_button.pack(side="right")

        self.refresh_stores()

    def _configure_styles(self) -> None:
        palette = {
            "background": "#f5f5f7",
            "surface": "#ffffff",
            "text": "#1d1d1f",
            "muted": "#6e6e73",
            "accent": "#0071e3",
            "accent_hover": "#005bb5",
            "border": "#d2d2d7",
        }
        self.root.configure(background=palette["background"])
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TFrame", background=palette["background"])
        style.configure("Card.TFrame", background=palette["surface"])
        style.configure(
            "Card.TFrame",
            relief="solid",
            borderwidth=1,
        )
        style.configure("CardInner.TFrame", background=palette["surface"])
        style.configure("Header.TFrame", background=palette["surface"])
        style.configure(
            "Header.TLabel",
            background=palette["surface"],
            foreground=palette["text"],
        )
        style.configure(
            "Title.TLabel",
            background=palette["surface"],
            foreground=palette["text"],
            font=("Arial", 23, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=palette["surface"],
            foreground=palette["muted"],
            font=("Arial", 9, "bold"),
        )
        style.configure(
            "Section.TLabel",
            background=palette["surface"],
            foreground=palette["text"],
            font=("Arial", 16, "bold"),
        )
        style.configure(
            "MinorHeading.TLabel",
            background=palette["surface"],
            foreground=palette["text"],
            font=("Arial", 11, "bold"),
        )
        style.configure(
            "Muted.TLabel",
            background=palette["surface"],
            foreground=palette["muted"],
            font=("Arial", 10),
        )
        style.configure(
            "Role.User.TLabel",
            background="#e8f3ff",
            foreground=palette["accent"],
            padding=(12, 7),
            font=("Arial", 9, "bold"),
        )
        style.configure(
            "Role.Admin.TLabel",
            background="#1d1d1f",
            foreground=palette["surface"],
            padding=(12, 7),
            font=("Arial", 9, "bold"),
        )
        style.configure(
            "TCombobox",
            fieldbackground=palette["surface"],
            background=palette["surface"],
            padding=7,
        )
        style.configure(
            "App.Treeview",
            background=palette["surface"],
            fieldbackground=palette["surface"],
            foreground=palette["text"],
            rowheight=30,
            borderwidth=0,
            font=("Arial", 10),
        )
        style.configure(
            "App.Treeview.Heading",
            background="#f5f5f7",
            foreground=palette["text"],
            padding=(8, 9),
            font=("Arial", 9, "bold"),
        )
        style.map(
            "App.Treeview",
            background=[("selected", palette["accent"])],
            foreground=[("selected", palette["surface"])],
        )
        style.configure(
            "Accent.TButton",
            background=palette["accent"],
            foreground=palette["surface"],
            padding=(15, 8),
            font=("Arial", 10, "bold"),
            borderwidth=0,
        )
        style.map(
            "Accent.TButton",
            background=[
                ("active", palette["accent_hover"]),
                ("disabled", "#a9c8e8"),
            ],
            foreground=[("disabled", palette["surface"])],
        )

    def _run_background_task(
        self,
        operation: Callable[[Any], Any],
        on_success: Callable[[Any], None],
        error_title: str,
    ) -> None:
        self.background_tasks.put((operation, on_success, error_title))

    def _background_worker(self) -> None:
        connection = None
        while True:
            operation, on_success, error_title = self.background_tasks.get()
            try:
                if connection is None:
                    connection = connect()
                result = operation(connection)
            except Exception as error:
                if connection is not None:
                    try:
                        connection.close()
                    except Exception as close_error:
                        error = RuntimeError(
                            f"{error}; also failed to close the database connection: "
                            f"{close_error}"
                        )
                    connection = None
                self.background_results.put((on_success, None, error, error_title))
            else:
                self.background_results.put((on_success, result, None, error_title))

    def _process_background_results(self) -> None:
        while True:
            try:
                callback, result, error, error_title = self.background_results.get_nowait()
            except Empty:
                break
            if error is not None:
                self.status_var.set(f"{error_title} failed.")
                messagebox.showerror(error_title, str(error))
                if error_title == "Run Query":
                    self.run_query_button.configure(state="normal")
                elif error_title in {"Add Store Error", "Delete Store Error"}:
                    self.add_button.configure(state="normal")
                    self.delete_button.configure(state="normal")
            else:
                callback(result)
        self.root.after(50, self._process_background_results)

    def on_report_selected(self, _event: Any) -> None:
        label = self.report_var.get()
        query_id = label.split(":", 1)[0]
        selected = next((report for report in self.reports if report.query_id == query_id), None)
        if selected is None:
            return
        self.selected_report = selected
        if self.is_admin:
            self.sql_text.delete("1.0", "end")
            self.sql_text.insert("1.0", selected.sql)

    def refresh_stores(self) -> None:
        self.status_var.set("Loading store sales...")
        self._run_background_task(
            get_store_sales_summary,
            self._display_store_summary,
            "Load Stores",
        )

    def _display_store_summary(
        self,
        rows: tuple[tuple[str, ...], list[tuple[Any, ...]]],
    ) -> None:
        _, summary_rows = rows
        self.store_records = {
            str(row[0]): tuple(row[:4]) for row in summary_rows
        }
        for item in self.store_tree.get_children():
            self.store_tree.delete(item)
        self.store_tree.tag_configure("alternate", background="#f5f7fa")
        for index, row in enumerate(summary_rows):
            store_id, name, city, country, total_sales, gross_income = row
            self.store_tree.insert(
                "",
                "end",
                tags=("alternate",) if index % 2 else (),
                values=(
                    store_id,
                    f"{name} - {city}, {country}",
                    total_sales or 0,
                    gross_income or 0,
                ),
            )
        self.status_var.set(f"Loaded {len(summary_rows)} stores.")

    def on_store_selected(self, _event: Any) -> None:
        if not self.is_admin:
            return
        selection = self.store_tree.selection()
        if not selection:
            return
        values = self.store_tree.item(selection[0], "values")
        if not values:
            return
        store_id = str(values[0])
        record = self.store_records.get(store_id)
        if record:
            for field, value in zip(self.record_fields, record):
                self.record_fields[field].delete(0, "end")
                self.record_fields[field].insert(0, str(value))

    def run_sql(self) -> None:
        sql = (
            self.sql_text.get("1.0", "end").strip()
            if self.is_admin
            else self.selected_report.sql
        )
        self.run_query_button.configure(state="disabled")
        self.status_var.set("Running query...")
        self._run_background_task(
            lambda connection: run_read_only_query(connection, sql),
            self._display_query_results,
            "Run Query",
        )

    def _display_query_results(
        self,
        result: tuple[tuple[str, ...], list[tuple[Any, ...]], bool],
    ) -> None:
        columns, rows, has_more = result
        self.show_results(columns, rows)
        self.status_var.set(
            f"Showing the first {len(rows)} rows; more results are available."
            if has_more
            else f"Query returned {len(rows)} rows."
        )
        self.run_query_button.configure(state="normal")

    def show_results(self, columns: tuple[str, ...], rows: list[tuple[Any, ...]]) -> None:
        for child in self.result_frame.winfo_children():
            child.destroy()
        tree = ttk.Treeview(
            self.result_frame,
            columns=tuple(columns),
            show="headings",
            height=6,
            style="App.Treeview",
        )
        self.result_frame.rowconfigure(0, weight=1)
        self.result_frame.columnconfigure(0, weight=1)
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=120, anchor="w")
        tree.tag_configure("alternate", background="#f5f7fa")
        for index, row in enumerate(rows):
            tree.insert(
                "",
                "end",
                values=[str(value) for value in row],
                tags=("alternate",) if index % 2 else (),
            )
        vertical_scroll = ttk.Scrollbar(
            self.result_frame, orient="vertical", command=tree.yview
        )
        horizontal_scroll = ttk.Scrollbar(
            self.result_frame, orient="horizontal", command=tree.xview
        )
        tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set,
        )
        tree.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")

    def save_query(self) -> None:
        if not self.is_admin:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".sql",
            filetypes=[("SQL files", "*.sql"), ("Text files", "*.txt")],
        )
        if path:
            with open(path, "w", encoding="utf-8") as destination:
                destination.write(self.sql_text.get("1.0", "end").strip())

    def add_record(self) -> None:
        if not self.is_admin:
            return
        values = [entry.get().strip() for entry in self.record_fields.values()]
        if not all(values):
            messagebox.showerror("Input Error", "All store fields are required.")
            return
        self.add_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")

        def add_store_record(connection: Any) -> None:
            add_store(connection, *values)

        self._run_background_task(
            add_store_record,
            self._store_added,
            "Add Store Error",
        )

    def _store_added(self, _result: Any) -> None:
        self.add_button.configure(state="normal")
        self.delete_button.configure(state="normal")
        messagebox.showinfo("Success", "Store record added.")
        self.refresh_stores()

    def delete_record(self) -> None:
        if not self.is_admin:
            return
        store_id = self.record_fields["Store_ID"].get().strip()
        if not store_id:
            messagebox.showerror("Input Error", "Select or enter a store ID.")
            return
        if not messagebox.askyesno("Delete Store", f"Delete store {store_id}?"):
            return
        self.add_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")

        def delete_store_record(connection: Any) -> None:
            delete_store(connection, store_id)

        self._run_background_task(
            delete_store_record,
            self._store_deleted,
            "Delete Store Error",
        )

    def _store_deleted(self, _result: Any) -> None:
        self.add_button.configure(state="normal")
        self.delete_button.configure(state="normal")
        messagebox.showinfo("Success", "Store record deleted.")
        self.refresh_stores()


def choose_role(root: tk.Tk) -> str | None:
    """Show a modal role picker before exposing the database interface."""
    selected_role = tk.StringVar(master=root, value="")
    dialog = tk.Toplevel(root)
    dialog.title("Choose Access")
    dialog.geometry("420x180")
    dialog.resizable(False, False)
    dialog.configure(background="#f5f5f7")

    logo_path = (
        Path(__file__).resolve().parent.parent
        / "Assets"
        / "Apple_logo_black.png"
    )
    role_logo = tk.PhotoImage(file=str(logo_path)).subsample(3, 3)
    brand = ttk.Frame(dialog, padding=(22, 18, 22, 10))
    brand.pack(fill="x")
    ttk.Label(brand, image=role_logo).pack(side="left", padx=(0, 14))
    brand_text = ttk.Frame(brand)
    brand_text.pack(side="left", fill="y")
    ttk.Label(
        brand_text,
        text="Apple Store Viewer",
        font=("Arial", 15, "bold"),
    ).pack(anchor="w")
    ttk.Label(
        brand_text,
        text="Choose a role to continue",
        foreground="#6e6e73",
    ).pack(anchor="w", pady=(3, 0))
    buttons = ttk.Frame(dialog, padding=(22, 4, 22, 18))
    buttons.pack(fill="x")

    def select_role(role: str) -> None:
        selected_role.set(role)
        dialog.destroy()

    for role in ("user", "admin"):
        ttk.Button(
            buttons,
            text=role.title(),
            command=lambda selected=role: select_role(selected),
        ).pack(side="left", expand=True, fill="x", padx=6)

    dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() - dialog.winfo_width()) // 2
    y = (dialog.winfo_screenheight() - dialog.winfo_height()) // 2
    dialog.geometry(f"+{x}+{y}")
    dialog.grab_set()
    dialog.lift()
    dialog.focus_force()
    root.wait_window(dialog)
    return selected_role.get() or None


def main() -> int:
    root = tk.Tk()
    root.withdraw()
    role = choose_role(root)
    if role is None:
        root.destroy()
        return 0
    root.deiconify()
    RetailApp(root, role)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
