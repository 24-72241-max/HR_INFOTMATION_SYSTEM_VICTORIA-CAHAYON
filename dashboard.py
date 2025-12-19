# dashboard.py
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from db_utils import get_connection
from applicant_detail import show_applicant_detail
from employees import show_employees
from applicants import ApplicantManager
import reports
from colors import (
    MODERN_TEAL, DEEP_OCEAN, SOFT_CLOUD, TEXT_COLOR,
    FRESH_GREEN, VIBRANT_BLUE, TEAL_DARKEN,
    PRIMARY_BLUE, MIDNIGHT_BLUE, ACCENT_YELLOW, LIGHT_GRAY
)
from tkcalendar import Calendar  # pip install tkcalendar
from applicants import NotificationManager  # your notification handler

# ---------------- ROLE-BASED ACCESS ----------------
def check_access(user_role, page):
    permissions = {
        'admin': ['dashboard','applicants','employees','reports']
    }
    return page in permissions.get(user_role, [])

# ---------------- MAIN DASHBOARD ----------------
def hris_dashboard(current_user_role="admin"):
    root = tk.Tk()
    root.title("HR Information System")
    root.geometry("1450x900")
    try: root.state("zoomed")
    except: pass
    root.config(bg=LIGHT_GRAY)
    root.minsize(1100,700)

    # ---------- HEADER ----------
    header = tk.Frame(root, bg=MIDNIGHT_BLUE, height=70, bd=2, relief="raised")
    header.pack(fill="x")
    tk.Label(header, text="🏢 HR INFORMATION SYSTEM", font=("Segoe UI Black",26), fg="white", bg=MIDNIGHT_BLUE).pack(side="left", padx=30, pady=8)
    tk.Button(header, text="🔓 Logout", bg=ACCENT_YELLOW, fg="black", font=("Segoe UI Semibold",12),
              relief="raised", bd=1, padx=16, pady=6, cursor="hand2", command=lambda: (root.destroy(), __import__('login').login_window())).pack(side="right", padx=30)

    # ---------- NOTIFICATION BELL ----------
    notification_manager = NotificationManager(root)

    def show_notifications_popup():
        notification_manager.view_notifications()

    notif_btn = tk.Button(header, text="🔔", font=("Segoe UI Semibold",16),
                          bg=MIDNIGHT_BLUE, fg="white", bd=0, cursor="hand2",
                          command=show_notifications_popup)
    notif_btn.pack(side="right", padx=(0,10))

    # ---------- SIDEBAR ----------
    sidebar = tk.Frame(root, bg=PRIMARY_BLUE, width=260, bd=2, relief="ridge")
    sidebar.pack(side="left", fill="y")
    tk.Label(sidebar, text="📍 NAVIGATION", fg="white", bg=PRIMARY_BLUE, font=("Segoe UI Semibold",18), anchor="w").pack(fill="x", padx=25, pady=(30,15))

    main_frame = tk.Frame(root, bg=LIGHT_GRAY, bd=1, relief="groove")
    main_frame.pack(fill="both", expand=True)

    # ---------- helpers ----------
    def clear_main():
        for w in main_frame.winfo_children():
            w.destroy()

    def get_status_count(status):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM applicants WHERE status=%s", (status,))
            val = cur.fetchone()[0]
            conn.close()
            return val
        except: return 0

    # ---------- DASHBOARD ----------
    def show_dashboard():
        clear_main()
        tk.Label(main_frame, text="📊 HR DASHBOARD OVERVIEW", font=("Segoe UI Black",26), fg=MIDNIGHT_BLUE, bg=LIGHT_GRAY).pack(anchor="w", pady=10, padx=12)
        
        # ----- Applicant Status KPIs -----
        card_area = tk.Frame(main_frame, bg=LIGHT_GRAY)
        card_area.pack(fill="x", pady=12, padx=12)
        kpi_colors = {"Application Received":"#5C6BC0","For Screening":"#FFA726","For Interview":"#29B6F6","Hired":"#43A047"}
        for status, color in kpi_colors.items():
            card = tk.Frame(card_area, bg=color, width=260, height=140, highlightbackground="#333", highlightthickness=1, bd=2, relief="raised")
            card.pack(side="left", padx=16)
            card.pack_propagate(False)
            tk.Label(card, text=status, fg="white", bg=color, font=("Segoe UI Semibold",16)).pack(pady=(14,4))
            tk.Label(card, text=str(get_status_count(status)), fg="white", bg=color, font=("Segoe UI Black",38)).pack()
            card.bind("<Enter>", lambda e,c=card: c.config(bg=TEAL_DARKEN))
            card.bind("<Leave>", lambda e,c=card,clr=color: c.config(bg=clr))
            card.bind("<Button-1>", lambda e,s=status: show_applicants(s))

        # ----- Additional HR Metrics KPIs -----
        tk.Label(main_frame, text="📊 Key HR Metrics", font=("Segoe UI Black",22), fg=MIDNIGHT_BLUE, bg=LIGHT_GRAY).pack(anchor="w", padx=12, pady=(10,6))
        kpi_frame = tk.Frame(main_frame, bg=LIGHT_GRAY)
        kpi_frame.pack(fill="x", pady=12, padx=12)

        kpis = [
            ("Total Employees", "#43A047"),
            ("New Hires This Month", "#29B6F6"),

        ]

        def get_kpi_value(kpi):
            try:
                conn = get_connection()
                cur = conn.cursor()
                if kpi == "Total Employees":
                    cur.execute("SELECT COUNT(*) FROM employees")
                elif kpi == "New Hires This Month":
                    cur.execute("SELECT COUNT(*) FROM employees WHERE MONTH(start_date)=MONTH(CURDATE()) AND YEAR(start_date)=YEAR(CURDATE())")
         
                val = cur.fetchone()[0] or 0
                conn.close()
                return int(val) if isinstance(val, (int,float)) else val
            except:
                return 0

        for kpi, color in kpis:
            card = tk.Frame(kpi_frame, bg=color, width=200, height=120, bd=2, relief="raised")
            card.pack(side="left", padx=8)
            card.pack_propagate(False)
            tk.Label(card, text=kpi, fg="white", bg=color, font=("Segoe UI Semibold",12)).pack(pady=(14,4))
            tk.Label(card, text=str(get_kpi_value(kpi)), fg="white", bg=color, font=("Segoe UI Black",28)).pack()

    # ---------- APPLICANTS ----------
    def show_applicants(status=None):
        clear_main()
        tk.Label(main_frame, text="📋 APPLICANTS", font=("Segoe UI Black",22), fg=MIDNIGHT_BLUE, bg=LIGHT_GRAY).pack(anchor="w", pady=10, padx=12)
        table_frame = tk.Frame(main_frame, bg=LIGHT_GRAY)
        table_frame.pack(fill="both", expand=True, padx=12, pady=8)
        canvas = tk.Canvas(table_frame, bg=LIGHT_GRAY)
        scrollbar = tk.Scrollbar(table_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=LIGHT_GRAY)
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        ApplicantManager(scrollable_frame, filter_status=status)

    # ---------- EMPLOYEES ----------
    def show_employees_page():
        clear_main()
        tk.Label(main_frame, text="👥 EMPLOYEES", font=("Segoe UI Black",22), fg=MIDNIGHT_BLUE, bg=LIGHT_GRAY).pack(anchor="w", pady=10, padx=12)
        frame = tk.Frame(main_frame, bg=LIGHT_GRAY)
        frame.pack(fill="both", expand=True, padx=12, pady=8)
        canvas = tk.Canvas(frame, bg=LIGHT_GRAY)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=LIGHT_GRAY)
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        show_employees(scrollable_frame)

    # ---------- REPORTS (2 per row layout) ----------
    def embed_chart(parent, fig):
        for w in parent.winfo_children(): w.destroy()
        canvas_fig = FigureCanvasTkAgg(fig, master=parent)
        canvas_fig.draw()
        widget = canvas_fig.get_tk_widget()
        widget.pack(fill="both", expand=True, padx=6, pady=6)
        return widget

    def show_reports():
        clear_main()
        tk.Label(main_frame, text="📈 HR ANALYTICS & INSIGHTS", font=("Segoe UI Black",26), fg=MIDNIGHT_BLUE, bg=LIGHT_GRAY).pack(anchor="w", pady=10, padx=12)

        outer = tk.Frame(main_frame, bg=LIGHT_GRAY)
        outer.pack(fill="both", expand=True, padx=8, pady=8)
        canvas = tk.Canvas(outer, bg=LIGHT_GRAY)
        vsb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=LIGHT_GRAY)
        canvas.create_window((0,0), window=inner, anchor="nw")
        def _on_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.bind("<Configure>", _on_configure)

        chart_funcs = [
            ("Total Applicants Per Stage", reports.stage_chart),
            ("Monthly Applicant Trend", reports.monthly_trend),
            ("Hiring Rate (%)", reports.hiring_rate_chart),
            ("Employees per Department", reports.dept_distribution_chart),
            ("Top Positions Applied", reports.top_positions_chart)
        ]

        row_frame = None
        for i, (title, func) in enumerate(chart_funcs):
            if i % 2 == 0:
                row_frame = tk.Frame(inner, bg=LIGHT_GRAY)
                row_frame.pack(fill="both", expand=True)
            card = tk.Frame(row_frame, bg="white", bd=2, relief="ridge", width=700, height=350)
            card.pack(side="left", expand=True, fill="both", padx=8, pady=8)
            card.pack_propagate(False)
            tk.Label(card, text=title, font=("Segoe UI Semibold",14), bg="white", fg=MIDNIGHT_BLUE).pack(anchor="w", padx=10, pady=6)
            body = tk.Frame(card, bg="white")
            body.pack(fill="both", expand=True)
            try: fig = func()
            except Exception as e: fig = reports.empty_figure(f"Failed: {e}")
            embed_chart(body, fig)

        inner.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

    # ---------- CALENDAR ----------
    def show_calendar_view():
        clear_main()
        tk.Label(main_frame, text="📆 HR Calendar", font=("Segoe UI Black",22), fg=MIDNIGHT_BLUE, bg=LIGHT_GRAY).pack(anchor="w", pady=10, padx=12)
        
        cal_frame = tk.Frame(main_frame, bg=LIGHT_GRAY)
        cal_frame.pack(fill="both", expand=True, padx=12, pady=8)
        
        cal = Calendar(cal_frame, selectmode='day', font=("Segoe UI",12), background="white", foreground=MIDNIGHT_BLUE)
        cal.pack(fill="both", expand=True, padx=12, pady=12)
        
        events_frame = tk.Frame(cal_frame, bg="white", bd=2, relief="ridge")
        events_frame.place(relx=0.7, rely=0.05, relwidth=0.28, relheight=0.9)
        tk.Label(events_frame, text="FOR INTERVIEW", bg="white", fg=DEEP_OCEAN, font=("Segoe UI Semibold",14)).pack(pady=6)
        
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""SELECT applicants.name, interviews.interview_date
                           FROM interviews
                           JOIN applicants ON applicants.id = interviews.applicant_id
                           WHERE interview_date >= CURDATE()
                           ORDER BY interview_date ASC LIMIT 10""")
            interviews = cur.fetchall()
            conn.close()
            for name, date in interviews:
                tk.Label(events_frame, text=f"{date} - {name}", bg="white", fg=MODERN_TEAL, font=("Segoe UI",11), anchor="w").pack(fill="x", padx=6, pady=2)
        except:
            tk.Label(events_frame, text="No upcoming events", bg="white", fg="red").pack(pady=6)

            

    # ---------- SIDEBAR ----------
    pages = [("🏠 Dashboard","dashboard"), ("📋 Applicants","applicants"), ("👥 Employees","employees")]
    if check_access(current_user_role,"reports"): pages.append(("📊 Reports","reports"))
    pages.append(("📅 Calendar","calendar"))

    for label, page in pages:
        btn = tk.Button(sidebar, text=label, anchor="w", bg=PRIMARY_BLUE, fg="white", font=("Segoe UI Semibold",14), relief="raised", bd=1, padx=20, cursor="hand2",
                        command=lambda p=page: {
                            "dashboard":show_dashboard,
                            "applicants":show_applicants,
                            "employees":show_employees_page,
                            "reports":show_reports,
                            "calendar":show_calendar_view
                        }[p]())
        btn.pack(fill="x", pady=6)
        btn.bind("<Enter>", lambda e,b=btn: b.config(bg=DEEP_OCEAN))
        btn.bind("<Leave>", lambda e,b=btn: b.config(bg=PRIMARY_BLUE))

    # ---------- DEFAULT ----------
    show_dashboard()
    root.mainloop()


if __name__ == "__main__":
    hris_dashboard("admin")
