# HR Information System (HRIS)

## 📌 Project Overview
The **HR Information System (HRIS)** is a Python-based desktop application designed to manage core human resource operations. It provides an intuitive graphical user interface for handling employee records, applicants, reports, and dashboards, with data stored and retrieved from a database.

This project is suitable for **academic requirements**, **small organizations**, or as a **foundation for a larger HR system**.

---

## 🚀 Features
- 🔐 **User Authentication** (Login system)
- 👥 **Employee Management** (Add, view, update employee records)
- 🧑‍💼 **Applicant Management** and applicant details view
- 📊 **Dashboard** with summaries and visual insights
- 📈 **Reports Module** for HR analytics
- 🎨 **Consistent UI Theme** using centralized color configuration
- 🗂 **File Upload Support** (e.g., applicant documents)

---

## 🛠 Technologies Used
- **Python 3**
- **Tkinter** – GUI framework
- **MySQL** – Database backend
- **Pillow (PIL)** – Image handling
- **Matplotlib** – Charts and reports
- **Threading** – Background task handling

---

## 📁 Project Structure
```
hr_is/
│── main.py
│── login.py
│── dashboard.py
│── employees.py
│── applicants.py
│── applicant_detail.py
│── applicant_portal.py
│── reports.py
│── database.py
│── db_utils.py
│── config.py
│── constants.py
│── utils.py
│── colors.py
│── uploads/
│── __pycache__/
```

---

## ⚙️ Installation & Setup

### 1️⃣ Prerequisites
- Python **3.9+**
- MySQL Server (XAMPP / WAMP)

### 2️⃣ Install Dependencies
```bash
pip install pillow matplotlib mysql-connector-python
```

### 3️⃣ Database Configuration
Update your database credentials in `database.py` or `config.py`:
```python
HOST = "localhost"
USER = "root"
PASSWORD = ""
DATABASE = "hr_is"
```

---

## ▶️ Running the Application
```bash
python main.py
```

---

## 👨‍💻 Author
**Kc Holgado**  
Bachelor of Science in Information Technology

---

## 📄 License
For educational purposes only.
