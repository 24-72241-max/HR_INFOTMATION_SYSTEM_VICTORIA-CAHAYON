# applicant_portal.py
import tkinter as tk
from tkinter import filedialog, messagebox
from db_utils import get_connection
from applicant_detail import show_applicant_detail
from colors import MODERN_TEAL, FRESH_GREEN, TEXT_COLOR, VIBRANT_BLUE, TEAL_DARKEN
import os, uuid
from datetime import datetime
from shutil import copy2

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

def open_applicant_portal(parent_login=None):
    portal = tk.Toplevel()
    portal.title("Applicant Portal")
    portal.geometry("520x650")
    portal.resizable(False, False)
    portal.config(bg=MODERN_TEAL)

    try:
        portal.transient(portal.master)
    except Exception:
        pass

    # Header
    header = tk.Frame(portal, bg=MODERN_TEAL)
    header.pack(fill="x")
    back_btn = tk.Button(header, text="⬅ Back", bg=VIBRANT_BLUE, fg="white", font=("Arial", 10, "bold"), bd=0,
                         padx=10, pady=6, cursor="hand2")
    back_btn.pack(side="left", padx=8, pady=8)
    tk.Label(header, text="Applicant Portal", font=("Helvetica", 24, "bold"),
             bg=MODERN_TEAL, fg="white").pack(pady=10)

    def go_back():
        try:
            portal.destroy()
        finally:
            if parent_login is not None:
                try:
                    parent_login.deiconify()
                    parent_login.lift()
                    parent_login.focus_force()
                except Exception:
                    pass
    back_btn.config(command=go_back)

    # Tab buttons
    tab_frame = tk.Frame(portal, bg=MODERN_TEAL)
    tab_frame.pack(pady=(0,10))
    submit_tab_btn = tk.Button(tab_frame, text="Submit Application", bg=FRESH_GREEN, fg="white",
                               font=("Arial", 12, "bold"), bd=0, width=20)
    check_tab_btn = tk.Button(tab_frame, text="Check Status", bg=VIBRANT_BLUE, fg="white",
                              font=("Arial", 12, "bold"), bd=0, width=20)
    submit_tab_btn.pack(side="left", padx=5)
    check_tab_btn.pack(side="left", padx=5)

    # Frames
    submit_frame = tk.Frame(portal, bg="white", bd=2, relief="groove")
    check_frame = tk.Frame(portal, bg="white", bd=2, relief="groove")
    for f in [submit_frame, check_frame]:
        f.place(relx=0.5, rely=0.57, anchor="center", width=480, height=520)
    submit_frame.tkraise()

    # Tab switch functions
    def show_submit_frame():
        submit_frame.tkraise()
        submit_tab_btn.config(bg=FRESH_GREEN)
        check_tab_btn.config(bg=VIBRANT_BLUE)
    def show_check_frame():
        check_frame.tkraise()
        submit_tab_btn.config(bg=VIBRANT_BLUE)
        check_tab_btn.config(bg=FRESH_GREEN)

    submit_tab_btn.config(command=show_submit_frame)
    check_tab_btn.config(command=show_check_frame)

    # ---------------- Submit Application ----------------
    canvas = tk.Canvas(submit_frame, bg="white", highlightthickness=0)
    scrollbar = tk.Scrollbar(submit_frame, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas, bg="white")

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0,0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Form Fields
    fields = [
        ("Full Name *", "name"),
        ("Email *", "email"),
        ("Contact Number", "contact"),
        ("Position Applied For *", "position"),
        ("Birthday (YYYY-MM-DD)", "birthday"),
        ("Address", "address"),
        ("Sex", "sex"),
        ("Marital Status", "marital_status")
    ]
    entries = {}

    # Form layout
    form_frame = tk.Frame(scroll_frame, bg="white")
    form_frame.pack(fill="both", expand=True)
    form_frame.columnconfigure(1, weight=1)

    row = 0
    for label_text, key in fields:
        lbl = tk.Label(form_frame, text=label_text, bg="white", fg="black", font=("Arial", 11, "bold"))
        lbl.grid(row=row, column=0, sticky="e", padx=(12,8), pady=6)
        entry = tk.Entry(form_frame, font=("Arial", 12))
        entry.grid(row=row, column=1, sticky="we", padx=(0,12), pady=6)
        entries[key] = entry
        row += 1

    # Placeholder behavior
    placeholders = {label: label for label, _ in fields}
    for label_text, key in fields:
        e = entries[key]
        e.insert(0, placeholders[label_text])
        e.config(fg="grey")
        def make_handlers(widget, text):
            def on_focus_in(_):
                if widget.get() == text:
                    widget.delete(0, tk.END)
                    widget.config(fg="black")
            def on_focus_out(_):
                if widget.get().strip() == "":
                    widget.insert(0, text)
                    widget.config(fg="grey")
            return on_focus_in, on_focus_out
        i, o = make_handlers(e, placeholders[label_text])
        e.bind("<FocusIn>", i)
        e.bind("<FocusOut>", o)

    # ---------------- File Uploads ----------------
    file_fields = {
        "Resume": tk.StringVar(),
        "Cover Letter": tk.StringVar(),
        "Certifications": tk.StringVar(),
        "Profile Picture": tk.StringVar()  # New
    }

    def browse_file(var, title):
        try: portal.attributes("-topmost", True)
        except: pass
        portal.update_idletasks()
        file = filedialog.askopenfilename(
            parent=portal,
            title=title,
            initialdir=os.path.expanduser("~"),
            filetypes=[("Documents","*.pdf;*.doc;*.docx;*.txt"),("Images","*.png;*.jpg;*.jpeg"),("All","*.*")]
        )
        try: portal.attributes("-topmost", False)
        except: pass
        portal.lift()
        portal.focus_force()
        if file: var.set(file)

    for label, var in file_fields.items():
        row_frame = tk.Frame(scroll_frame, bg="white")
        row_frame.pack(fill="x", pady=6, padx=8)
        tk.Label(row_frame, text=f"{label} (optional)", bg="white", fg="black", font=("Arial", 11, "bold")).pack(side="left")
        tk.Button(
            row_frame,
            text="Choose File",
            bg=VIBRANT_BLUE,
            fg="white",
            font=("Arial", 10, "bold"),
            width=15,
            command=lambda v=var, l=label: browse_file(v, f"Select {l}")
        ).pack(side="left", padx=8)
        tk.Label(row_frame, textvariable=var, bg="white", fg="black", wraplength=300, justify="left").pack(side="left", padx=8)

    # Copy file to uploads folder
    def copy_file(src):
        if not src: return None
        ext = os.path.splitext(src)[1]
        dest_name = f"{uuid.uuid4().hex}{ext}"
        dest_path = os.path.join(UPLOAD_DIR, dest_name)
        try: copy2(src, dest_path)
        except: return None
        return dest_path

    # ---------------- Submit Button ----------------
    def submit_application():
        name = entries["name"].get().strip()
        email = entries["email"].get().strip()
        position = entries["position"].get().strip()
        if not name or not email or not position:
            messagebox.showerror("Error", "Full Name, Email, and Position are required.")
            return

        resume_path = copy_file(file_fields["Resume"].get())
        cover_path = copy_file(file_fields["Cover Letter"].get())
        cert_path = copy_file(file_fields["Certifications"].get())
        profile_pic_path = copy_file(file_fields["Profile Picture"].get())

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO applicants
                (name, email, contact, position, status, age, birthday, address, sex, marital_status,
                 application_date, resume_path, cover_letter_path, certifications_path, profile_picture)
                VALUES (%s,%s,%s,%s,'Application Received',NULL,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                name, email, entries["contact"].get().strip(), position,
                entries["birthday"].get().strip() or None,
                entries["address"].get().strip() or None,
                entries["sex"].get().strip() or None,
                entries["marital_status"].get().strip() or None,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                resume_path, cover_path, cert_path, profile_pic_path
            ))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Application submitted successfully!")
            for e in entries.values(): e.delete(0, tk.END)
            for v in file_fields.values(): v.set("")
        except Exception as e:
            messagebox.showerror("DB Error", str(e))

    submit_btn = tk.Button(scroll_frame, text="Submit Application", bg=FRESH_GREEN, fg="white",
                           width=25, height=2, font=("Arial", 12, "bold"), command=submit_application)
    submit_btn.pack(pady=20)

    # ---------------- Check Status ----------------
    tk.Label(check_frame, text="Check Application Status", bg="white",
             fg="black", font=("Arial",16,"bold")).pack(pady=15)

    cs_form = tk.Frame(check_frame, bg="white")
    cs_form.pack(fill="x", padx=12)
    cs_form.columnconfigure(1, weight=1)

    tk.Label(cs_form, text="Full Name:", bg="white", fg="black", font=("Arial",11)).grid(row=0, column=0, sticky="e", padx=(0,8), pady=6)
    login_name = tk.Entry(cs_form)
    login_name.grid(row=0, column=1, sticky="we", pady=6)

    tk.Label(cs_form, text="Email:", bg="white", fg="black", font=("Arial",11)).grid(row=1, column=0, sticky="e", padx=(0,8), pady=6)
    login_email = tk.Entry(cs_form)
    login_email.grid(row=1, column=1, sticky="we", pady=6)

    def check_status():
        name = login_name.get().strip()
        email = login_email.get().strip()
        if not name or not email:
            messagebox.showerror("Error", "Please enter Full Name and Email.")
            return
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, email, position, birthday, address, sex, marital_status, status, profile_picture
                FROM applicants
                WHERE name=%s AND email=%s
            """, (name, email))
            record = cursor.fetchone()
            conn.close()
            if record:
                show_applicant_detail(record)
            else:
                messagebox.showerror("Not Found", "Applicant not found.")
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
    tk.Button(check_frame, text="Check Status", bg=VIBRANT_BLUE, fg="white",
              width=25, height=2, font=("Arial", 12, "bold"), command=check_status).pack(pady=15)
