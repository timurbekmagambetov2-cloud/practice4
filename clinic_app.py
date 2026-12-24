import os
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, date, time


class Appointment:
    def __init__(self, patient: str, doctor: str, specialty: str, slot_dt: datetime, time_zone: str = "Asia/Almaty"):
        self.patient = patient
        self.doctor = doctor
        self.specialty = specialty
        self.slot_dt = slot_dt
        self.time_zone = time_zone

    def __str__(self):
        return f"{self.slot_dt.strftime('%Y-%m-%d %H:%M')} [TZ: {self.time_zone}] | {self.doctor} [{self.specialty}] -> {self.patient}"


class ScheduleService:
    HOLIDAYS = {date(2026, 1, 1), date(2026, 3, 8), date(2026, 12, 16)}

    def __init__(self):
        self.appointments = []
        self.doctors = [
            {"name": "Др. Асанов", "specialty": "Терапевт"},
            {"name": "Др. Нұрланова", "specialty": "Кардиолог"},
            {"name": "Др. Сәтбаев", "specialty": "Хирург"},
        ]

    def has_duplicate(self, doctor: str, slot_dt: datetime) -> bool:
        for app in self.appointments:
            if app.doctor == doctor and app.slot_dt == slot_dt:
                return True
        return False

    def is_available(self, doctor: str, slot_dt: datetime) -> bool:
        if slot_dt.weekday() >= 5:  # Демалыс күндері (Сб, Вс) және мереке күндері тексеріледі
            return False
        if slot_dt.date() in self.HOLIDAYS:  # Мереке күндері
            return False
        if self.has_duplicate(doctor, slot_dt):
            return False
        return True

    def find_free_slots(self, doctor: str, target_date: date, hours=(9, 10, 11, 14, 15)):
        free = []
        for h in hours:
            dt = datetime.combine(target_date, time(hour=h, minute=0))
            if self.is_available(doctor, dt):
                free.append(dt.strftime("%H:%M"))
        return free

    def book(self, patient: str, doctor: str, specialty: str, slot_dt: datetime, time_zone: str = "Asia/Almaty"):
        if slot_dt.weekday() >= 5:
            return False, f"Демалыс күні қабылдау жоқ: {slot_dt.strftime('%Y-%m-%d')}"
        if slot_dt.date() in self.HOLIDAYS:
            return False, f"Мереке күні қабылдау жоқ: {slot_dt.strftime('%Y-%m-%d')}"
        if self.has_duplicate(doctor, slot_dt):
            return False, f"{doctor} дәрігерінде бұл уақыт бос емес: {slot_dt.strftime('%Y-%m-%d %H:%M')}"
        for app in self.appointments:
            if app.patient == patient and app.slot_dt == slot_dt:
                return False, f"Қате: {patient} бұл уақытқа басқа дәрігерге жазылып қойған"
        item = Appointment(patient, doctor, specialty, slot_dt, time_zone)
        self.appointments.append(item)
        return True, f"Жазылды: {item}"

    def cancel(self, index: int):
        if 0 <= index < len(self.appointments):
            removed = self.appointments.pop(index)
            return True, f"Болдырылмады: {removed}"
        return False, "Жазба таңдалмады."


class DoctorController:
    def __init__(self, service: ScheduleService):
        self.service = service

    def list_doctors(self):
        return self.service.doctors

    def filter_by_specialty(self, specialty: str):
        if specialty == "Барлығы":
            return self.service.doctors
        return [d for d in self.service.doctors if d["specialty"] == specialty]


class ClinicApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Клиника — қабылдау кестесі (5-нұсқа)")
        self.root.geometry("630x575")
        self.root.resizable(False, False)

        self.service = ScheduleService()
        self.controller = DoctorController(self.service)
        self.logo_img = None

        header = tk.Frame(root)
        header.pack(pady=8)

        if os.path.exists("clinic-logo.png"):
            try:
                self.logo_img = tk.PhotoImage(file="clinic-logo.png")
                tk.Label(header, image=self.logo_img).pack(side=tk.LEFT, padx=8)
            except Exception:
                pass

        tk.Label(header, text="Клиника — қабылдау кестесі", font=("Arial", 14, "bold")).pack(side=tk.LEFT)

        form = tk.Frame(root)
        form.pack(pady=5, padx=15, fill=tk.X)

        tk.Label(form, text="Мамандық:").grid(row=0, column=0, sticky="w", pady=4)
        self.spec_var = tk.StringVar(value="Барлығы")
        self.spec_cb = ttk.Combobox(
            form,
            textvariable=self.spec_var,
            values=["Барлығы", "Терапевт", "Кардиолог", "Хирург"],
            state="readonly",
            width=18,
        )
        self.spec_cb.grid(row=0, column=1, padx=6, pady=4, sticky="w")
        self.spec_cb.bind("<<ComboboxSelected>>", self.update_doctors)

        tk.Label(form, text="Дәрігер:").grid(row=0, column=2, sticky="w", padx=(12, 0))
        self.doc_var = tk.StringVar()
        self.doc_cb = ttk.Combobox(form, textvariable=self.doc_var, state="readonly", width=24)
        self.doc_cb.grid(row=0, column=3, padx=6, pady=4, sticky="w")

        tk.Label(form, text="Пациент:").grid(row=1, column=0, sticky="w", pady=4)
        self.patient_entry = tk.Entry(form, width=21)
        self.patient_entry.insert(0, "Айдана")
        self.patient_entry.grid(row=1, column=1, padx=6, pady=4, sticky="w")

        tk.Label(form, text="Күні (YYYY-MM-DD):").grid(row=1, column=2, sticky="w", padx=(12, 0))
        self.date_entry = tk.Entry(form, width=27)
        self.date_entry.insert(0, "2026-12-25")
        self.date_entry.grid(row=1, column=3, padx=6, pady=4, sticky="w")

        tk.Label(form, text="Уақыты (HH:MM):").grid(row=2, column=0, sticky="w", pady=4)
        self.time_entry = tk.Entry(form, width=21)
        self.time_entry.insert(0, "10:00")
        self.time_entry.grid(row=2, column=1, padx=6, pady=4, sticky="w")

        tk.Label(form, text="Уақыт белдеуі:").grid(row=2, column=2, sticky="w", padx=(12, 0))
        self.tz_entry = tk.Entry(form, width=27)
        self.tz_entry.insert(0, "Asia/Almaty")
        self.tz_entry.grid(row=2, column=3, padx=6, pady=4, sticky="w")

        btns = tk.Frame(root)
        btns.pack(pady=8)
        tk.Button(btns, text="Бос уақытты көрсету", bg="#d1ecf1", width=20, command=self.show_free_slots).grid(row=0, column=0, padx=5)
        tk.Button(btns, text="Жазылу (+)", bg="#d4edda", width=16, command=self.book_slot).grid(row=0, column=1, padx=5)
        tk.Button(btns, text="Болдырмау (-)", bg="#f8d7da", width=16, command=self.cancel_slot).grid(row=0, column=2, padx=5)

        tk.Label(root, text="Қабылдау жазбалары:", font=("Arial", 10, "bold")).pack(anchor="w", padx=18, pady=(6, 2))
        self.listbox = tk.Listbox(root, width=84, height=8, font=("Arial", 9))
        self.listbox.pack(padx=15, pady=4)

        tk.Label(root, text="Мамандардың бос уақыттары:", font=("Arial", 10, "bold")).pack(anchor="w", padx=18, pady=(4, 2))
        self.status_label = tk.Label(
            root,
            text="Дайын.",
            fg="#0c5460",
            font=("Arial", 9),
            justify="left",
            anchor="w",
        )
        self.status_label.pack(fill=tk.X, padx=18, pady=(0, 6))

        self.update_doctors()

    def update_doctors(self, _event=None):
        docs = self.controller.filter_by_specialty(self.spec_var.get())
        names = [f"{d['name']} ({d['specialty']})" for d in docs]
        self.doc_cb["values"] = names
        if names:
            self.doc_cb.current(0)

    def get_selected_doctor(self):
        doc_text = self.doc_var.get()
        if not doc_text:
            return None, None
        doc_name = doc_text.split(" (")[0]
        specialty = doc_text.split(" (")[1].replace(")", "")
        return doc_name, specialty

    def parse_datetime(self):
        try:
            d = datetime.strptime(self.date_entry.get().strip(), "%Y-%m-%d").date()
            t = datetime.strptime(self.time_entry.get().strip(), "%H:%M").time()
            return datetime.combine(d, t)
        except ValueError:
            messagebox.showerror("Қате", "Күн мен уақыт пішімін тексеріңіз: YYYY-MM-DD және HH:MM")
            return None

    def show_free_slots(self):
        try:
            d = datetime.strptime(self.date_entry.get().strip(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Қате", "Күнді YYYY-MM-DD пішімінде енгізіңіз.")
            return

        if self.spec_var.get() == "Барлығы":
            doctors = self.controller.list_doctors()
        else:
            doc_name, specialty = self.get_selected_doctor()
            if not doc_name:
                messagebox.showwarning("Ескерту", "Дәрігерді таңдаңыз.")
                return
            doctors = [{"name": doc_name, "specialty": specialty}]

        lines = []
        for idx, doc in enumerate(doctors, start=1):
            free = self.service.find_free_slots(doc["name"], d)
            slots_str = ", ".join(free) if free else "бос уақыт жоқ"
            lines.append(f"{idx}. {doc['name']} ({doc['specialty']}) [{d}]: {slots_str}")

        summary = "\n".join(lines)
        self.status_label.config(text=summary, fg="#0c5460")
        messagebox.showinfo("Бос уақыт", summary)

    def book_slot(self):
        slot_dt = self.parse_datetime()
        if slot_dt is None:
            return
        patient = self.patient_entry.get().strip()
        if not patient:
            messagebox.showwarning("Ескерту", "Пациент атын енгізіңіз.")
            return
        doc_name, specialty = self.get_selected_doctor()
        if not doc_name:
            messagebox.showwarning("Ескерту", "Дәрігерді таңдаңыз.")
            return
        tz = self.tz_entry.get().strip() or "Asia/Almaty"

        ok, msg = self.service.book(patient, doc_name, specialty, slot_dt, tz)
        if ok:
            self.refresh_list()
            self.status_label.config(text=msg, fg="green")
        else:
            self.status_label.config(text=msg, fg="red")
            messagebox.showwarning("Шектеу", msg)

    def cancel_slot(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showwarning("Ескерту", "Болдырмау үшін жазбаны таңдаңыз.")
            return
        ok, msg = self.service.cancel(sel[0])
        self.refresh_list()
        self.status_label.config(text=msg, fg="#856404" if ok else "red")

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for app in self.service.appointments:
            self.listbox.insert(tk.END, str(app))


if __name__ == "__main__":
    root = tk.Tk()
    ClinicApp(root)
    root.mainloop()