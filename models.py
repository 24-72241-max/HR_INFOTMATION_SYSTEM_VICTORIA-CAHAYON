class Person:
    def __init__(self, name, email):
        self.name = name
        self.email = email

    def show_info(self):
        return f"Name: {self.name}, Email: {self.email}"


class Applicant(Person):
    def __init__(self, name, email, position_applied, status="Pending"):
        super().__init__(name, email)
        self.position_applied = position_applied
        self.status = status

    def update_status(self, new_status):
        self.status = new_status

    def show_info(self):
        return (
            f"{super().show_info()}, "
            f"Position: {self.position_applied}, Status: {self.status}"
        )


class Employee(Person):
    def __init__(self, name, email, employee_id, role):
        super().__init__(name, email)
        self.employee_id = employee_id
        self.role = role

    def show_info(self):
        return (
            f"ID: {self.employee_id}, "
            f"{super().show_info()}, Role: {self.role}"
        )


class HRManager(Employee):
    def __init__(self, name, email, employee_id):
        super().__init__(name, email, employee_id, role="HR Manager")

    def approve_applicant(self, applicant: Applicant):
        applicant.update_status("Approved")
