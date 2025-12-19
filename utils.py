import tkinter as tk
from constants import *

def show_applicant_detail(record, is_employee=False):
    dash = tk.Toplevel()
    dash.title(f"{record[1]}'s Details")
    dash.geometry("500x450")
    dash.configure(bg=SOFT_CLOUD)

    tk.Label(
        dash, text=f"{'Employee' if is_employee else 'Applicant'} - {record[1]}",
        font=("Helvetica", 20, "bold"), bg=SOFT_CLOUD, fg=DEEP_OCEAN
    ).pack(pady=10)

    card = tk.Frame(dash, bg=MODERN_TEAL)
    card.pack(padx=20, pady=20, fill="both", expand=True)

    fields = (
        ["ID", "Name", "Email", "Position", "Age", "Birthday", "Address", "Sex", "Marital Status", "Status"]
        if not is_employee else
        ["ID", "Applicant ID", "Employee ID", "Department", "Job Role", "Start Date", "Salary", "Created At"]
    )

    for f, v in zip(fields, record):
        tk.Label(card, text=f"{f}: {v}", font=("Helvetica", 12),
                 bg=MODERN_TEAL, fg=TEXT_COLOR, anchor="w").pack(fill="x", pady=3)
