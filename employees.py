# employees.py
import tkinter as tk
from tkinter import ttk, messagebox
from db_utils import get_connection
from applicant_detail import show_applicant_detail
from colors import SOFT_CLOUD, DEEP_OCEAN, MODERN_TEAL, TEXT_COLOR, FRESH_GREEN, VIBRANT_BLUE
from datetime import datetime
import threading

def show_employees(main_frame):
    """Displays employees with Edit, Remove, Promote, History, Attendance, and Right-side Details Panel"""

    for widget in main_frame.winfo_children():
        widget.destroy()

    # ---------------- Title ----------------
    tk.Label(main_frame, text="Employees", font=("Helvetica", 24, "bold"),
             bg=SOFT_CLOUD, fg=DEEP_OCEAN).pack(anchor="nw", pady=8)

    # ---------------- Search & Filter ----------------
    control_frame = tk.Frame(main_frame, bg=SOFT_CLOUD)
    control_frame.pack(fill="x", pady=5)

    tk.Label(control_frame, text="Search:", bg=SOFT_CLOUD).pack(side="left", padx=6)
    search_entry = tk.Entry(control_frame, width=30)
    search_entry.pack(side="left", padx=4)

    tk.Label(control_frame, text="Department:", bg=SOFT_CLOUD).pack(side="left", padx=6)
    dept_var = tk.StringVar(value="All")
    dept_cb = ttk.Combobox(control_frame, textvariable=dept_var, width=20, state="readonly")
    dept_cb.pack(side="left", padx=4)

    tk.Button(control_frame, text="Apply", bg=MODERN_TEAL, fg=TEXT_COLOR,
              command=lambda: load_data()).pack(side="left", padx=6)

    # ---------------- Content Frame ----------------
    content_frame = tk.Frame(main_frame, bg=SOFT_CLOUD)
    content_frame.pack(fill="both", expand=True, pady=6)

    # ----- Left Table -----
    table_frame = tk.Frame(content_frame, bg=SOFT_CLOUD)
    table_frame.pack(side="left", fill="both", expand=True, padx=(0,10))

    columns = ("ID", "Applicant ID", "Employee ID", "Department", "Job Role", "Start Date", "Salary", "Created At")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
    vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    vsb.pack(side="right", fill="y")
    hsb.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True)

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", background=SOFT_CLOUD, foreground=DEEP_OCEAN,
                    rowheight=28, font=("Helvetica", 12))
    style.configure("Treeview.Heading", font=("Helvetica", 13, "bold"))

    col_widths = [40, 80, 100, 120, 120, 100, 100, 140]
    for col, w in zip(columns, col_widths):
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="center", stretch=False)

    # ----- Right Details Panel -----
    detail_panel = tk.Frame(content_frame, bg="white", relief="groove", bd=2)
    detail_panel.pack(side="right", fill="y", padx=(0,5), pady=5)
    tk.Label(detail_panel, text="Employee Details", font=("Helvetica", 16, "bold"), bg="white", fg=DEEP_OCEAN).pack(pady=10)

    info_fields = ["Employee ID", "Applicant ID", "Department", "Job Role", "Start Date", "Salary", "Created At"]
    detail_labels = {}
    for f in info_fields:
        frame = tk.Frame(detail_panel, bg="white")
        frame.pack(fill="x", pady=5, padx=10)
        tk.Label(frame, text=f"{f}:", font=("Helvetica", 12, "bold"), bg="white", fg=DEEP_OCEAN).pack(side="left")
        val_label = tk.Label(frame, text="", font=("Helvetica", 12), bg="white", fg=MODERN_TEAL)
        val_label.pack(side="left", padx=5)
        detail_labels[f] = val_label

    mapping = {
        "Employee ID": 2,
        "Applicant ID": 1,
        "Department": 3,
        "Job Role": 4,
        "Start Date": 5,
        "Salary": 6,
        "Created At": 7
    }

    # ---------------- Load Departments ----------------
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT department FROM employees WHERE department IS NOT NULL AND department <> ''")
        depts = [row[0] for row in cursor.fetchall()]
        conn.close()
        dept_cb['values'] = ["All"] + sorted(depts)
        dept_cb.set("All")
    except Exception as e:
        messagebox.showerror("DB Error", str(e))

    # ---------------- Load Data ----------------
    def load_data():
        def task():
            try:
                q_search = search_entry.get().strip().lower()
                dept_filter = dept_var.get()
                sql = "SELECT id, applicant_id, employee_id, department, job_role, start_date, salary, created_at FROM employees"
                params = []
                if dept_filter != "All":
                    sql += " WHERE department=%s"
                    params.append(dept_filter)
                sql += " ORDER BY employee_id ASC"

                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(sql, tuple(params))
                rows = cursor.fetchall()
                conn.close()

                if q_search:
                    rows = [r for r in rows if q_search in " ".join([str(x).lower() for x in r])]

                def update_tree():
                    tree.delete(*tree.get_children())
                    for r in rows:
                        row_vals = list(r)
                        row_vals[6] = f"{float(str(r[6]).replace(',', '')):,.2f}"  # Format salary
                        tree.insert("", "end", values=row_vals)
                    clear_details()
                main_frame.after(0, update_tree)
            except Exception as e:
                main_frame.after(0, lambda: messagebox.showerror("DB Error", str(e)))

        threading.Thread(target=task, daemon=True).start()

    load_data()

    # ---------------- Details Handling ----------------
    def show_details(event=None):
        selected = tree.focus()
        if selected:
            values = tree.item(selected, "values")
            for key, idx in mapping.items():
                if key == "Salary":
                    val = str(values[idx]).replace(",", "")
                    detail_labels[key].config(text=f"{float(val):,.2f}")
                else:
                    detail_labels[key].config(text=values[idx])
        else:
            clear_details()

    def clear_details():
        for lbl in detail_labels.values():
            lbl.config(text="")

    tree.bind("<<TreeviewSelect>>", show_details)

    # ---------------- HR-STYLE POPUP HELPER ----------------
    def hr_popup(parent, title, width=400, height=400, header_color=MODERN_TEAL):
        win = tk.Toplevel(parent)
        win.title(title)
        win.geometry(f"{width}x{height}")
        win.resizable(False, False)
        win.transient(parent)
        win.grab_set()
        win.configure(bg="#E6E6E6")

        header = tk.Frame(win, bg=header_color, height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=title, font=("Helvetica", 14, "bold"), fg="white", bg=header_color).pack(side="left", padx=10)
        tk.Button(header, text="✕", bg=header_color, fg="white", borderwidth=0,
                  font=("Helvetica", 12, "bold"), command=win.destroy).pack(side="right", padx=10)

        card = tk.Frame(win, bg="white", bd=2, relief="groove")
        card.pack(fill="both", expand=True, padx=16, pady=16)

        return win, card

    # ---------------- BUTTON ACTIONS ----------------
    def edit_employee():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Employee", "Please select an employee to edit.")
            return
        values = tree.item(selected, "values")
        win, card = hr_popup(main_frame, f"Edit Employee - {values[2]}", 420, 450)

        entries = {}

        def field(label_text, value):
            row = tk.Frame(card, bg="white")
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label_text, bg="white", font=("Helvetica", 11, "bold"), width=18, anchor="w").pack(side="left")
            e = tk.Entry(row, font=("Helvetica", 11))
            e.insert(0, value)
            e.pack(side="left", fill="x", expand=True)
            return e

        entries["department"] = field("Department", values[3])
        entries["job_role"] = field("Job Role", values[4])
        entries["start_date"] = field("Start Date", values[5])
        entries["salary"] = field("Salary", values[6].replace(",", ""))

        def save_callback():
            def task():
                department = entries["department"].get()
                job_role = entries["job_role"].get()
                start_date = entries["start_date"].get()
                salary_val = entries["salary"].get()
                try:
                    salary_val = float(salary_val)
                except:
                    main_frame.after(0, lambda: messagebox.showerror("Error", "Salary must be a number."))
                    return
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("""UPDATE employees
                                      SET department=%s, job_role=%s, start_date=%s, salary=%s
                                      WHERE employee_id=%s""",
                                   (department, job_role, start_date, salary_val, values[2]))
                    cursor.execute("""INSERT INTO employee_history
                                      (employee_id, department, job_role, salary, change_type, changed_at)
                                      VALUES (%s,%s,%s,%s,%s,%s)""",
                                   (values[2], department, job_role, salary_val, "Edit", datetime.now()))
                    conn.commit()
                    conn.close()
                    main_frame.after(0, lambda: [win.destroy(), load_data(), messagebox.showinfo("Success", f"Employee {values[2]} updated!")])
                except Exception as e:
                    main_frame.after(0, lambda: messagebox.showerror("DB Error", str(e)))
            threading.Thread(target=task, daemon=True).start()

        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Cancel", width=12, command=win.destroy, bg="#AAA", fg="white").pack(side="left", padx=6)
        tk.Button(btn_frame, text="Save Changes", width=14, command=save_callback, bg=VIBRANT_BLUE, fg="white").pack(side="left", padx=6)

    def delete_employee():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Employee", "Please select an employee to remove.")
            return
        values = tree.item(selected, "values")
        win, card = hr_popup(main_frame, "Confirm Removal", 360, 220, header_color="red")
        tk.Label(card, text=f"Are you sure you want to remove {values[2]}?", font=("Helvetica", 13, "bold"), bg="white").pack(pady=12)
        tk.Label(card, text="This action cannot be undone.", bg="white", fg="gray").pack()

        def confirm_callback():
            def task():
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM employees WHERE employee_id=%s", (values[2],))
                    conn.commit()
                    conn.close()
                    main_frame.after(0, lambda: [load_data(), clear_details(), messagebox.showinfo("Deleted", f"{values[2]} removed."), win.destroy()])
                except Exception as e:
                    main_frame.after(0, lambda: messagebox.showerror("DB Error", str(e)))
            threading.Thread(target=task, daemon=True).start()

        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Cancel", width=12, command=win.destroy, bg="#AAA", fg="white").pack(side="left", padx=8)
        tk.Button(btn_frame, text="Delete", width=12, command=confirm_callback, bg="red", fg="white").pack(side="left", padx=8)

    def promote_employee():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Employee", "Please select an employee to promote.")
            return
        values = tree.item(selected, "values")
        win, card = hr_popup(main_frame, f"Promote {values[2]}", 400, 350, header_color=FRESH_GREEN)
        entries = {}

        def field(label_text, value):
            row = tk.Frame(card, bg="white")
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label_text, bg="white", font=("Helvetica", 11, "bold"), width=18, anchor="w").pack(side="left")
            e = tk.Entry(row, font=("Helvetica", 11))
            e.insert(0, value)
            e.pack(side="left", fill="x", expand=True)
            return e

        entries["department"] = field("Department", values[3])
        entries["job_role"] = field("Job Role", values[4])
        entries["salary"] = field("Salary", values[6].replace(",", ""))

        def confirm_callback():
            def task():
                try:
                    department = entries["department"].get()
                    job_role = entries["job_role"].get()
                    salary_val = float(entries["salary"].get())
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("""UPDATE employees
                                      SET department=%s, job_role=%s, salary=%s
                                      WHERE employee_id=%s""",
                                   (department, job_role, salary_val, values[2]))
                    cursor.execute("""INSERT INTO employee_history
                                      (employee_id, department, job_role, salary, change_type, changed_at)
                                      VALUES (%s,%s,%s,%s,%s,%s)""",
                                   (values[2], department, job_role, salary_val, "Promotion", datetime.now()))
                    conn.commit()
                    conn.close()
                    main_frame.after(0, lambda: [win.destroy(), load_data(), messagebox.showinfo("Success", f"{values[2]} promoted!")])
                except Exception as e:
                    main_frame.after(0, lambda: messagebox.showerror("DB Error", str(e)))
            threading.Thread(target=task, daemon=True).start()

        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Cancel", width=12, command=win.destroy, bg="#AAA", fg="white").pack(side="left", padx=6)
        tk.Button(btn_frame, text="Confirm Promotion", width=16, command=confirm_callback, bg=FRESH_GREEN, fg="white").pack(side="left", padx=6)

    def view_history():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Employee", "Please select an employee to view history.")
            return
        values = tree.item(selected, "values")
        show_applicant_detail(values, is_employee=True)

    # ---------------- Button Panel ----------------
    button_frame = tk.Frame(main_frame, bg=SOFT_CLOUD)
    button_frame.pack(pady=10)
    tk.Button(button_frame, text="Edit", width=15, height=2, bg=VIBRANT_BLUE, fg=TEXT_COLOR, command=edit_employee).pack(side="left", padx=5)
    tk.Button(button_frame, text="Delete", width=15, height=2, bg="red", fg=TEXT_COLOR, command=delete_employee).pack(side="left", padx=5)
    tk.Button(button_frame, text="Promote", width=15, height=2, bg=FRESH_GREEN, fg=TEXT_COLOR, command=promote_employee).pack(side="left", padx=5)
    tk.Button(button_frame, text="History", width=20, height=2, bg=MODERN_TEAL, fg=TEXT_COLOR, command=view_history).pack(side="left", padx=5)
