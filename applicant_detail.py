# applicant_detail.py
import tkinter as tk
from colors import MODERN_TEAL, DEEP_OCEAN, SOFT_CLOUD, TEXT_COLOR
import os, webbrowser, platform, subprocess

def open_file(path):
    if not path: return
    try:
        if platform.system() == "Windows":
            os.startfile(path)
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except:
        try: webbrowser.open(path)
        except: pass

def show_applicant_detail(record, is_employee=False):
    dash = tk.Toplevel()
    name = record[1] if len(record) > 1 else "Detail"
    dash.title(f"{name}'s Details")
    dash.geometry("560x520")
    dash.configure(bg=SOFT_CLOUD)

    tk.Label(dash, text=f"{'Employee' if is_employee else 'Applicant'} - {name}",
             bg=SOFT_CLOUD, font=("Helvetica", 20, "bold"), fg=DEEP_OCEAN).pack(pady=10)

    card = tk.Frame(dash, bg=MODERN_TEAL)
    card.pack(padx=16, pady=12, fill="both", expand=True)

    if is_employee:
        fields = ["ID", "Applicant ID", "Employee ID", "Department", "Job Role", "Start Date", "Salary", "Created At"]
    else:
        if len(record) >= 14:
            fields = [
                ("ID", record[0]),
                ("Name", record[1]),
                ("Email", record[2]),
                ("Position", record[3]),
                ("Birthday", record[4]),
                ("Address", record[5]),
                ("Sex", record[6]),
                ("Marital Status", record[7]),
                ("Status", record[8]),
                ("Application Date", record[9])
            ]
            for label, value in fields:
                tk.Label(card, text=f"{label}: {value}", bg=MODERN_TEAL, font=("Helvetica", 12), anchor="w", fg=TEXT_COLOR).pack(fill="x", pady=4)

            # Files
            resume, cover, certs = record[10], record[11], record[12]
            tk.Label(card, text="Attachments:", bg=MODERN_TEAL, font=("Helvetica", 14, "bold"), fg=TEXT_COLOR).pack(anchor="w", pady=(8,4))
            files_frame = tk.Frame(card, bg=MODERN_TEAL)
            files_frame.pack(fill="x", pady=4)
            def add_file_row(parent, label_text, path):
                row = tk.Frame(parent, bg=MODERN_TEAL); row.pack(fill="x", pady=2)
                tk.Label(row, text=label_text, bg=MODERN_TEAL, fg=TEXT_COLOR).pack(side="left")
                if path: tk.Button(row, text="Open", command=lambda p=path: open_file(p)).pack(side="right")
                else: tk.Label(row, text="No file", bg=MODERN_TEAL, fg=TEXT_COLOR).pack(side="right")
            add_file_row(files_frame, "Resume", resume)
            add_file_row(files_frame, "Cover Letter", cover)
            add_file_row(files_frame, "Certifications", certs)
            return
        else:
            fields = ["ID", "Name", "Email", "Position", "Birthday", "Address", "Sex", "Marital Status", "Status"]

    for f, v in zip(fields, record):
        tk.Label(card, text=f"{f}: {v}", bg=MODERN_TEAL, font=("Helvetica", 12), anchor="w", fg=TEXT_COLOR).pack(fill="x", pady=3)
