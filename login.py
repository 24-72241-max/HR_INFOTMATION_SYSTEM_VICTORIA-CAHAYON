# login.py
import tkinter as tk
from tkinter import messagebox
from config import HR_USERNAME, HR_PASSWORD
from applicant_portal import open_applicant_portal
from colors import MODERN_TEAL, VIBRANT_BLUE, FRESH_GREEN, TEAL_DARKEN, TEXT_COLOR

def login_window():
    login = tk.Tk()
    login.title("HRIS Login")
    login.geometry("500x550")
    login.resizable(False, False)
    login.config(bg=MODERN_TEAL)

    # ----- Shadow for Card -----
    shadow = tk.Frame(login, bg="#a0a0a0")
    shadow.place(relx=0.5, rely=0.5, anchor="center", width=400, height=430)

    # ----- Gradient-like Card Frame -----
    card_shadow = tk.Frame(login, bg="#5b5b5b")
    card_shadow.place(relx=0.5, rely=0.5, anchor="center", width=388, height=428)
    card = tk.Frame(login, bg=VIBRANT_BLUE, bd=2, relief="raised", highlightthickness=0)
    card.place(relx=0.5, rely=0.5, anchor="center", width=380, height=420)

    # ----- Inner white panel for inputs -----
    inner_card = tk.Frame(card, bg="white", bd=0)
    inner_card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=400)

    # ----- Header -----
    logo = tk.Label(inner_card, text="HRIS", font=("Segoe UI Black", 30), bg="white", fg=VIBRANT_BLUE)
    logo.pack(pady=(26, 2))
    subtitle = tk.Label(inner_card, text="Human Resource Information System", font=("Segoe UI", 10), bg="white", fg="#666")
    subtitle.pack(pady=(0, 14))

    # ----- Aligned form (traditional labels) -----
    form_outer = tk.Frame(inner_card, bg="white")
    form_outer.pack(fill="x", padx=24)

    # 3D look: inset container with border and subtle shadow
    form = tk.Frame(form_outer, bg="#fafafa", bd=2, relief="groove", highlightthickness=0)
    form.pack(fill="x")

    def create_labeled_input(parent, label_text, is_password=False):
        row = tk.Frame(parent, bg="#fafafa")
        row.pack(fill="x", padx=12, pady=10)
        lbl = tk.Label(row, text=label_text, bg="#fafafa", fg="#333", font=("Segoe UI Semibold", 10))
        lbl.pack(anchor="w", pady=(0,4))
        ent_wrap = tk.Frame(row, bg="#eaeaea", bd=1, relief="sunken")  # 3D sunken border
        ent_wrap.pack(fill="x")
        ent = tk.Entry(ent_wrap, font=("Segoe UI", 12), relief="flat", bd=0)
        ent.pack(fill="x", ipady=8, padx=8)
        if is_password:
            ent.config(show="*")
        return ent

    username_entry = create_labeled_input(form, "Username")
    password_entry = create_labeled_input(form, "Password", is_password=True)

    # ----- Show/Hide Password Toggle -----
    def toggle_password():
        if password_entry.cget('show') == '*':
            password_entry.config(show='')
            show_btn.config(text="Hide Password")
        else:
            password_entry.config(show='*')
            show_btn.config(text="Show Password")

    # Actions area aligned with form
    actions = tk.Frame(inner_card, bg="white")
    actions.pack(fill="x", padx=24, pady=(6,0))
    show_btn = tk.Button(actions, text="Show Password", font=("Segoe UI", 9), bg="white", fg=VIBRANT_BLUE,
                         bd=0, command=toggle_password, activebackground="white", activeforeground=TEAL_DARKEN, cursor="hand2")
    show_btn.pack(anchor="w", pady=(0,6))

    # ----- Authenticate Function -----
    def authenticate(event=None):
        user = username_entry.get()
        pw = password_entry.get()
        if user == HR_USERNAME and pw == HR_PASSWORD:
            login.destroy()
            from dashboard import hris_dashboard
            hris_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid HR credentials.")

    # ----- Rounded Buttons with Hover & Scale Animation -----
    def create_button(parent, text, bg_color, fg_color, command=None):
        btn = tk.Button(parent, text=text, bg=bg_color, fg=fg_color,
                        font=("Segoe UI Semibold", 12), bd=0, relief="flat",
                        activebackground=TEAL_DARKEN, cursor="hand2", height=2)
        btn.pack(side="left", expand=True, fill="x", padx=6)
        # Hover effect
        def on_enter(e): e.widget.config(bg=TEAL_DARKEN)
        def on_leave(e): e.widget.config(bg=bg_color)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        if command: btn.config(command=command)
        return btn

    # Button bar aligned and full-width with 3D buttons
    btn_bar_outer = tk.Frame(inner_card, bg="white")
    btn_bar_outer.pack(fill="x", padx=24, pady=(12, 10))
    btn_bar = tk.Frame(btn_bar_outer, bg="#f2f2f2", bd=2, relief="ridge")
    btn_bar.pack(fill="x")
    create_button(btn_bar, "Login", VIBRANT_BLUE, "white", command=authenticate)
    create_button(btn_bar, "Applicant Portal", FRESH_GREEN, "white", command=lambda: open_applicant_portal(login))

    # Bind Enter/Return to authenticate
    login.bind("<Return>", authenticate)
    username_entry.bind("<Return>", authenticate)
    password_entry.bind("<Return>", authenticate)

    # ----- Fade-in Animation for the Card -----
    alpha = 0.0
    def fade_in():
        nonlocal alpha
        alpha += 0.05
        if alpha > 1.0:
            alpha = 1.0
        login.attributes("-alpha", alpha)
        if alpha < 1.0:
            login.after(30, fade_in)

    login.attributes("-alpha", 0.0)
    fade_in()  # start fade-in

    login.mainloop()
