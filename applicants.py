import tkinter as tk
from tkinter import ttk, messagebox
from db_utils import get_connection
from datetime import datetime
import threading
import os
import webbrowser
from PIL import Image, ImageTk
from colors import MODERN_TEAL, DEEP_OCEAN, SOFT_CLOUD, FRESH_GREEN, VIBRANT_BLUE


class NotificationManager:
    def __init__(self, main_frame=None):
        self.main_frame = main_frame

    def add_notification(self, message):
        """
        Add a notification to the database and show popup/banner
        """
        try:
          
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO notifications (message) VALUES (%s)", (message,))
            conn.commit()
            conn.close()

           
            if self.main_frame:
                self._show_banner(message)
            else:
                self._show_popup(message)
        except Exception as e:
            messagebox.showerror("Notification Error", str(e))

    def _show_banner(self, message):
        banner = tk.Label(self.main_frame, text=message, bg=FRESH_GREEN, fg="white",
                          font=("Helvetica", 12, "bold"), padx=10, pady=6)
        banner.pack(side="top", fill="x")
        self.main_frame.after(3000, banner.destroy)

    def _show_popup(self, message):
        popup = tk.Toplevel()
        popup.title("Notification")
        popup.geometry("350x120")
        popup.config(bg=SOFT_CLOUD)
        popup.attributes("-topmost", True)
        tk.Label(popup, text=message, font=("Helvetica", 12, "bold"), bg=SOFT_CLOUD,
                 fg=DEEP_OCEAN, wraplength=320, justify="center").pack(pady=20)
        tk.Button(popup, text="OK", font=("Helvetica", 11, "bold"), bg=MODERN_TEAL,
                  fg="white", padx=12, pady=6, command=popup.destroy).pack(pady=10)
        popup.after(5000, popup.destroy)

    def view_notifications(self):
        popup = tk.Toplevel()
        popup.title("Notifications")
        popup.geometry("560x460")
        popup.config(bg=SOFT_CLOUD)

        header = tk.Frame(popup, bg=DEEP_OCEAN, bd=2, relief="raised")
        header.pack(fill="x")
        tk.Label(header, text="🔔 Notifications", font=("Segoe UI Semibold", 14),
                 bg=DEEP_OCEAN, fg="white").pack(side="left", padx=12, pady=8)

        btn_bar = tk.Frame(header, bg=DEEP_OCEAN)
        btn_bar.pack(side="right", padx=8)
        mark_btn = tk.Button(btn_bar, text="✅ Mark all as read", bg=FRESH_GREEN, fg="white", relief="raised", bd=2)
        mark_btn.pack(side="left", padx=6)
        close_btn = tk.Button(btn_bar, text="✖ Close", bg=VIBRANT_BLUE, fg="white", relief="raised", bd=2,
                              command=popup.destroy)
        close_btn.pack(side="left", padx=6)

        body = tk.Frame(popup, bg=SOFT_CLOUD, bd=2, relief="groove")
        body.pack(fill="both", expand=True, padx=8, pady=8)

        canvas = tk.Canvas(body, borderwidth=0, bg=SOFT_CLOUD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=canvas.yview)
        list_frame = tk.Frame(canvas, bg=SOFT_CLOUD)
        list_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def load_rows():
            for w in list_frame.winfo_children():
                w.destroy()
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT message, created_at, seen FROM notifications ORDER BY created_at DESC")
                rows = cursor.fetchall()
                conn.close()
                for msg, date, seen in rows:
                    bg_color = "#EFF7FF" if not seen else "white"
                    border_relief = "ridge" if not seen else "solid"
                    frame = tk.Frame(list_frame, bg=bg_color, bd=2, relief=border_relief)
                    frame.pack(fill="x", pady=6, padx=6)
                    top = tk.Frame(frame, bg=bg_color)
                    top.pack(fill="x", padx=8, pady=(6,0))
                    icon = "🟢" if not seen else "⚪"
                    tk.Label(top, text=f"{icon}", bg=bg_color, fg=DEEP_OCEAN, font=("Segoe UI", 12)).pack(side="left", padx=(2,6))
                    tk.Label(top, text=msg, font=("Helvetica", 12), bg=bg_color,
                             anchor="w", justify="left", wraplength=480).pack(side="left", fill="x", expand=True)
                    tk.Label(frame, text=date.strftime("%Y-%m-%d %H:%M:%S"), font=("Helvetica", 9),
                             bg=bg_color, fg="gray").pack(anchor="e", padx=10, pady=(4,6))
            except Exception as e:
                messagebox.showerror("DB Error", str(e))

        load_rows()

        def mark_all():
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("UPDATE notifications SET seen=1 WHERE seen=0")
                conn.commit()
                conn.close()
                load_rows()
            except Exception as e:
                messagebox.showerror("DB Error", str(e))

        mark_btn.config(command=mark_all)

        for btn, base in [(mark_btn, FRESH_GREEN), (close_btn, VIBRANT_BLUE)]:
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=MODERN_TEAL))
            btn.bind("<Leave>", lambda e, b=btn, clr=base: b.config(bg=clr))



class StatusUpdater:
    STEP_ORDER = ["For Screening", "For Interview", "Recommended for Hiring", "Hired"]

    def __init__(self, main_frame, applicant_id, new_status, manager: "ApplicantManager"):
        self.main_frame = main_frame
        self.applicant_id = applicant_id
        self.new_status = new_status
        self.manager = manager
        self.entries = {}

    def open_modal(self):
        if not self._validate_step_order():
            return
        self.popup = tk.Toplevel()
        self.popup.title(f"{self.new_status} Info")
        self.popup.geometry("420x380")
        self.popup.config(bg=SOFT_CLOUD)
        self.popup.grab_set()

        frame = tk.Frame(self.popup, bg="white", bd=3, relief="ridge")
        frame.pack(padx=20, pady=20, fill="both", expand=True)

        tk.Label(frame, text=f"{self.new_status} Details", font=("Helvetica", 16, "bold"),
                 bg="white", fg=DEEP_OCEAN).pack(pady=(10, 15))

        self._create_inputs(frame)
        self._create_buttons(frame)

    def _validate_step_order(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT status FROM applicants WHERE id=%s", (self.applicant_id,))
            row = cursor.fetchone()
            conn.close()
            current_status = row[0] if row else None
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return False
        if self.new_status in self.STEP_ORDER:
            idx_new = self.STEP_ORDER.index(self.new_status)
            if idx_new > 0:
                prev_status = self.STEP_ORDER[idx_new-1]
                if current_status != prev_status:
                    messagebox.showerror("Error", f"Cannot move to '{self.new_status}' before '{prev_status}'")
                    return False
        return True

    def _create_inputs(self, frame):
        def create_input(label_text, key):
            row = tk.Frame(frame, bg="white")
            row.pack(fill="x", padx=12, pady=6)
            lbl = tk.Label(row, text=label_text, font=("Helvetica", 12, "bold"), bg="white", fg=DEEP_OCEAN, width=18, anchor="e")
            lbl.pack(side="left")
            ent_wrap = tk.Frame(row, bg="#eaeaea", bd=1, relief="sunken")
            ent_wrap.pack(side="left", fill="x", expand=True)
            ent = tk.Entry(ent_wrap, font=("Helvetica", 12), bd=0, relief="flat")
            ent.pack(fill="x", ipady=6, padx=8)
            self.entries[key] = ent

        if self.new_status == "For Screening":
            create_input("Evaluator", "evaluator")
            create_input("Screening Notes", "screening_notes")
        elif self.new_status == "For Interview":
            create_input("Interviewer", "interviewer")
            create_input("Interview Date (YYYY-MM-DD)", "interview_date")
            create_input("Notes", "notes")
        elif self.new_status == "Recommended for Hiring":
            create_input("Job Offer Salary", "job_offer_salary")
            create_input("Job Offer Date (YYYY-MM-DD)", "job_offer_date")
        elif self.new_status == "Hired":
            tk.Label(frame, text="Ready to hire this applicant?", font=("Helvetica", 12, "bold"),
                     bg="white", fg=MODERN_TEAL).pack(pady=20)

    def _create_buttons(self, frame):
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(pady=15)

        confirm_btn = tk.Button(btn_frame, text="✅ Confirm", font=("Helvetica", 12, "bold"),
                                bg=FRESH_GREEN, fg="white", padx=15, pady=6, relief="raised", bd=2,
                                cursor="hand2", command=self._confirm_and_save)
        confirm_btn.pack(side="left", padx=10)
        cancel_btn = tk.Button(btn_frame, text="✖ Cancel", font=("Helvetica", 12, "bold"),
                               bg=VIBRANT_BLUE, fg="white", padx=15, pady=6, relief="raised", bd=2,
                               cursor="hand2", command=self.popup.destroy)
        cancel_btn.pack(side="left", padx=10)

        for b, base in [(confirm_btn, FRESH_GREEN), (cancel_btn, VIBRANT_BLUE)]:
            b.bind("<Enter>", lambda e, btn=b: btn.config(bg=DEEP_OCEAN))
            b.bind("<Leave>", lambda e, btn=b, clr=base: btn.config(bg=clr))

    def _confirm_and_save(self):
        for k, entry in self.entries.items():
            if not entry.get().strip():
                messagebox.showerror("Error", f"{k.replace('_',' ').title()} is required!")
                return
        threading.Thread(target=self._save_to_db, daemon=True).start()

    def _save_to_db(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if self.new_status == "For Screening":
                cursor.execute("""INSERT INTO screenings (applicant_id, evaluator, screening_notes, created_at)
                                  VALUES (%s,%s,%s,%s)""",
                               (self.applicant_id, self.entries["evaluator"].get().strip(),
                                self.entries["screening_notes"].get().strip(), now))
            elif self.new_status == "For Interview":
                cursor.execute("""INSERT INTO interviews (applicant_id, interviewer, interview_date, notes, created_at)
                                  VALUES (%s,%s,%s,%s,%s)""",
                               (self.applicant_id, self.entries["interviewer"].get().strip(),
                                self.entries["interview_date"].get().strip(),
                                self.entries["notes"].get().strip(), now))
            elif self.new_status == "Recommended for Hiring":
                cursor.execute("""INSERT INTO hiring (applicant_id, job_offer_salary, job_offer_date, contract_status, created_at)
                                  VALUES (%s,%s,%s,'Recommended',%s)""",
                               (self.applicant_id, self.entries["job_offer_salary"].get().strip(),
                                self.entries["job_offer_date"].get().strip(), now))
            elif self.new_status == "Hired":
               
                cursor.execute("UPDATE applicants SET status='Hired' WHERE id=%s", (self.applicant_id,))
                cursor.execute("SELECT employee_id FROM employees ORDER BY id DESC")
                all_emp_ids = cursor.fetchall()
                next_emp_id = "EMP001"
                for emp in all_emp_ids:
                    eid = emp[0]
                    if eid and eid.startswith("EMP") and eid[3:].isdigit():
                        num = int(eid[3:])
                        if num >= int(next_emp_id[3:]):
                            next_emp_id = f"EMP{num+1:03d}"
                cursor.execute("SELECT id, name, position FROM applicants WHERE id=%s", (self.applicant_id,))
                row = cursor.fetchone()
                if row:
                    app_id, name, position = row
                    start_date = now
                    cursor.execute("SELECT job_offer_salary FROM hiring WHERE applicant_id=%s ORDER BY created_at DESC LIMIT 1", (self.applicant_id,))
                    hrow = cursor.fetchone()
                    salary = hrow[0] if hrow else None
                    cursor.execute("""INSERT INTO employees (applicant_id, employee_id, department, job_role, start_date, salary, created_at)
                                      VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                                   (app_id, next_emp_id, position, position, start_date, salary, now))
            cursor.execute("UPDATE applicants SET status=%s WHERE id=%s", (self.new_status, self.applicant_id))
            conn.commit()
            conn.close()

            self.main_frame.after(0, self.manager.load_data)
            self.manager.notification_manager.add_notification(f"Applicant {self.applicant_id} moved to {self.new_status}")
            self.popup.destroy()
        except Exception as e:
            self.main_frame.after(0, lambda: messagebox.showerror("DB Error", str(e)))

class ApplicantManager:
    def __init__(self, main_frame, filter_status=None):
        self.main_frame = main_frame
        self.notification_manager = NotificationManager(main_frame)
        self.tree = None
        self.text_fields = {}
        self.file_buttons = {}
        self.position_var = tk.StringVar(value="All")
        self.search_var = tk.StringVar()
        self.filter_status = filter_status  # <-- added filter_status
        self.load_ui()

    def load_ui(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        
        tk.Label(self.main_frame, text="Applicants", font=("Helvetica", 26, "bold"),
                 bg=SOFT_CLOUD, fg=DEEP_OCEAN).pack(anchor="nw", pady=10)

    
        control_frame = tk.Frame(self.main_frame, bg=SOFT_CLOUD, bd=2, relief="groove")
        control_frame.pack(fill="x", pady=8)
        tk.Label(control_frame, text="Position:", bg=SOFT_CLOUD, font=("Helvetica", 12)).pack(side="left", padx=6)
        position_cb = ttk.Combobox(control_frame, textvariable=self.position_var, width=22,
                                   state="readonly", font=("Helvetica", 11))
        position_cb.pack(side="left", padx=4)
        tk.Label(control_frame, text="Search:", bg=SOFT_CLOUD, font=("Helvetica", 12)).pack(side="left", padx=6)
        search_entry = tk.Entry(control_frame, textvariable=self.search_var, width=35, font=("Helvetica", 11))
        search_entry.pack(side="left", padx=4)
        tk.Button(control_frame, text="Apply", font=("Helvetica", 11, "bold"), bg=MODERN_TEAL,
                  fg="white", padx=10, pady=4, command=self.load_data).pack(side="left", padx=6)


        content_frame = tk.Frame(self.main_frame, bg=SOFT_CLOUD)
        content_frame.pack(fill="both", expand=True, pady=8, padx=12)

        table_frame = tk.Frame(content_frame, bg=SOFT_CLOUD)
        table_frame.pack(side="top", fill="both", expand=True)

        columns = ("ID", "Name", "Email", "Position", "Birthday", "Address", "Sex", "Marital Status", "Status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16, selectmode="extended")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)


        style = ttk.Style()
        try:
            style.theme_use("clam")
        except:
            pass
        style.configure("Treeview", background="white", foreground=DEEP_OCEAN, rowheight=30,
                        font=("Helvetica", 12), fieldbackground="white")
        style.configure("Treeview.Heading", font=("Helvetica", 13, "bold"), background=MODERN_TEAL,
                        foreground="white", relief="flat")
        style.map("Treeview", background=[("selected", MODERN_TEAL)], foreground=[("selected", "white")])

        col_widths = [60, 160, 200, 140, 120, 220, 70, 130, 120]
        for col, w in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center", stretch=False)

        
        detail_panel = tk.Frame(content_frame, bg="white", relief="ridge", bd=2)
        detail_panel.pack(side="bottom", fill="x", padx=5, pady=5)
        tk.Label(detail_panel, text="Applicant Details", font=("Helvetica", 18, "bold"),
                 bg="white", fg=DEEP_OCEAN).pack(pady=12)
        details_container = tk.Frame(detail_panel, bg="white")
        details_container.pack(fill="x", padx=15, pady=10)

        
        self.profile_label = tk.Label(details_container, bg="white")
        self.profile_label.grid(row=0, column=0, rowspan=10, padx=6, pady=6)

        
        file_frame = tk.Frame(details_container, bg="white")
        file_frame.grid(row=0, column=1, sticky="w", padx=10, pady=6)
        for i, fname in enumerate(["Resume", "Cover Letter", "Certifications"]):
            btn = tk.Button(file_frame, text=f"📄 {fname}", font=("Helvetica", 11, "bold"),
                            bg=MODERN_TEAL, fg="white", relief="raised", bd=2, cursor="hand2", state="disabled")
            btn.grid(row=0, column=i, padx=6, pady=4, sticky="ew")
            self.file_buttons[fname] = btn
        for i in range(3):
            file_frame.grid_columnconfigure(i, weight=1)

        
        info_fields = ["ID","Name","Email","Position","Birthday","Address","Sex","Marital Status","Status"]
        for i, f in enumerate(info_fields):
            tk.Label(details_container, text=f"{f}:", font=("Helvetica", 12, "bold"),
                     bg="white", fg=DEEP_OCEAN, width=15, anchor="w").grid(row=i+1, column=1, sticky="w", padx=(0,6), pady=2)
            val_label = tk.Label(details_container, text="", font=("Helvetica", 12), bg="white", fg=MODERN_TEAL, anchor="w")
            val_label.grid(row=i+1, column=2, sticky="w", padx=(0,6), pady=2)
            self.text_fields[f] = val_label
        details_container.grid_columnconfigure(2, weight=1)
        

            
        button_frame = tk.Frame(self.main_frame, bg=SOFT_CLOUD)
        button_frame.pack(fill="x", pady=10)
        btn_style = {"font": ("Helvetica", 11, "bold"), "padx":12, "pady":6}

        statuses = [
            ("🧪 Move to Screening", "For Screening", DEEP_OCEAN),
            ("🎤 Move to Interview", "For Interview", DEEP_OCEAN),
            ("✅ Recommend for Hiring", "Recommended for Hiring", DEEP_OCEAN),
            ("📄 Hire", "Hired", FRESH_GREEN),
            ("❌ Reject", "Rejected", VIBRANT_BLUE)
          ]
        for text, status, color in statuses:
            b = tk.Button(button_frame, text=text, width=20, bg=color, fg="white",
                      relief="raised", bd=2, cursor="hand2", command=lambda s=status: self.bulk_update_status(s),
                      **btn_style)
            b.pack(side="left", padx=4)
            b.bind("<Enter>", lambda e, btn=b: btn.config(bg=MODERN_TEAL))
            b.bind("<Leave>", lambda e, btn=b, clr=color: btn.config(bg=clr))

        notif_btn = tk.Button(button_frame, text="🔔 View Notifications", bg=VIBRANT_BLUE, fg="white",
                          relief="raised", bd=2, cursor="hand2", command=self.notification_manager.view_notifications,
                          **btn_style)
        notif_btn.pack(side="right", padx=6)
        notif_btn.bind("<Enter>", lambda e: notif_btn.config(bg=MODERN_TEAL))
        notif_btn.bind("<Leave>", lambda e: notif_btn.config(bg=VIBRANT_BLUE))
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT position FROM applicants WHERE position IS NOT NULL AND position <> ''")
            positions = [row[0] for row in cursor.fetchall()]
            conn.close()
            position_cb['values'] = ["All"] + sorted(positions)
            position_cb.set("All")
        except Exception as e:
            messagebox.showerror("DB Error", str(e))

        
        self.tree.bind("<<TreeviewSelect>>", self.show_details)
        self.tree.bind("<Double-1>", self.on_double_click)

        self.load_data()

    def load_data(self):
        def task():
            try:
                q_search = self.search_var.get().strip().lower()
                pos_filter = self.position_var.get()
                sql = """SELECT id, name, email, position, birthday, address, sex, marital_status, status,
                         profile_picture, resume_path, cover_letter_path, certifications_path
                         FROM applicants"""
                params = []
                where_clauses = []

                
                if pos_filter and pos_filter != "All":
                    where_clauses.append("position=%s")
                    params.append(pos_filter)

                
                if self.filter_status:
                    where_clauses.append("status=%s")
                    params.append(self.filter_status)

                if where_clauses:
                    sql += " WHERE " + " AND ".join(where_clauses)

                sql += " ORDER BY name COLLATE utf8mb4_general_ci"

                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(sql, tuple(params))
                rows = cursor.fetchall()
                conn.close()

                
                if q_search:
                    rows = [r for r in rows if q_search in (str(r[1]).lower() + " " + str(r[2]).lower() + " " + str(r[3]).lower())]

                def update_tree():
                    self.tree.delete(*self.tree.get_children())
                    for r in rows:
                        self.tree.insert("", "end", values=r[:9])
                self.main_frame.after(0, update_tree)
            except Exception as e:
                self.main_frame.after(0, lambda: messagebox.showerror("DB Error", str(e)))

        threading.Thread(target=task, daemon=True).start()

    


    def show_details(self, event=None):
        selected = self.tree.focus()
        if not selected:
            return

        values = self.tree.item(selected, "values")
        applicant_id = values[0]

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, email, position, birthday, address, sex, marital_status, status,
                    profile_picture, resume_path, cover_letter_path, certifications_path
                FROM applicants WHERE id=%s
            """, (applicant_id,))
            row = cursor.fetchone()
            conn.close()

            if not row:
                return

            fields = ["ID","Name","Email","Position","Birthday","Address","Sex","Marital Status","Status"]
            for i, key in enumerate(fields):
                self.text_fields[key].config(text=row[i] if row[i] else "")

            profile_path = row[9]

            if profile_path:
                profile_path = os.path.abspath(profile_path)

            if profile_path and os.path.exists(profile_path):
                try:
                    img = Image.open(profile_path).convert("RGB")
                    img = img.resize((120, 120))
                    img_obj = ImageTk.PhotoImage(img)
                    self.profile_label.config(image=img_obj, text="")
                    self.profile_label.image = img_obj  # IMPORTANT: keep reference
                except Exception:
                    self.profile_label.config(image="", text="Invalid Image", font=("Helvetica", 12, "bold"))
            else:
                self.profile_label.config(image="", text="No Profile Image", font=("Helvetica", 12, "bold"))

            # ---------------- FILE BUTTONS ----------------
            file_map = {
                "Resume": row[10],
                "Cover Letter": row[11],
                "Certifications": row[12]
            }

            for fname, path in file_map.items():
                btn = self.file_buttons[fname]

                if path:
                    path = os.path.abspath(path)

                if path and os.path.exists(path):
                    btn.config(
                        state="normal",
                        command=lambda p=path: webbrowser.open(f"file:///{p}")
                    )
                else:
                    btn.config(state="disabled", command=None)

        except Exception as e:
            messagebox.showerror("DB Error", str(e))


    def on_double_click(self, event):
        selected = self.tree.focus()
        if selected:
            applicant_id = self.tree.item(selected, "values")[0]
            StatusUpdater(self.main_frame, applicant_id, None, self).open_modal()

    def bulk_update_status(self, new_status):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Select", "Please select one or more applicants.")
            return
        for item in selected_items:
            applicant_id = self.tree.item(item, "values")[0]
            StatusUpdater(self.main_frame, applicant_id, new_status, self).open_modal()
