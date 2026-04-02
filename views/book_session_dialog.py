import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
from models.user import User
from models.session import Session
from models.notification import Notification

class BookSessionDialog:
    def __init__(self, parent, member_id):
        self.parent = parent
        self.member_id = member_id
        self.result = None
        self.setup_dialog()
    
    def setup_dialog(self):
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Book Training Session")
        self.dialog.geometry("500x600")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.center_dialog()
        
        main_frame = ctk.CTkScrollableFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(main_frame, text="Book Training Session", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(0, 20))
        
        ctk.CTkLabel(main_frame, text="Select Trainer").pack(anchor="w", pady=(0, 5))
        trainers = User.get_all_by_type('trainer')
        trainer_names = [f"{trainer.full_name} (ID: {trainer.id})" for trainer in trainers]
        self.trainer_menu = ctk.CTkOptionMenu(main_frame, values=trainer_names if trainer_names else ["No trainers available"], width=400)
        self.trainer_menu.pack(pady=(0, 20))
        
        ctk.CTkLabel(main_frame, text="Session Type").pack(anchor="w", pady=(0, 5))
        self.type_menu = ctk.CTkOptionMenu(main_frame, values=[
            "Personal Training", "Strength Training", "Cardio Session",
            "Flexibility & Mobility", "Nutrition Consultation", "Fitness Assessment"
        ], width=400)
        self.type_menu.pack(pady=(0, 20))

        ctk.CTkLabel(main_frame, text="Session Date").pack(anchor="w", pady=(0,5))
        date_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        date_frame.pack(fill="x", pady=(0, 20))
        self.date_entry = DateEntry(date_frame, width=12,background='darkblue',foreground='white',borderwidth=2,year=datetime.now().year,month=datetime.now().month,day=datetime.now().day,mindate=datetime.now().date(),maxdate=(datetime.now() + timedelta(days=90)).date())
        self.date_entry.pack(side="left")

        ctk.CTkLabel(main_frame, text="Session Time").pack(anchor="w", pady=(0,5))
        time_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        time_frame.pack(fill="x", pady=(0,20))
        self.hour_menu = ctk.CTkOptionMenu(time_frame, values=[f"{i:02d}" for i in range(6,22)], width=80)
        self.hour_menu.pack(side="left", padx=(0,10))
        ctk.CTkLabel(time_frame, text=":").pack(side="left")
        self.minute_menu = ctk.CTkOptionMenu(time_frame, values=["00","15","30","45"], width=80)
        self.minute_menu.pack(side="left", padx=(10,0))

        ctk.CTkLabel(main_frame, text="Duration (minutes)").pack(anchor="w", pady=(0,5))
        self.duration_menu = ctk.CTkOptionMenu(main_frame, values=["30","45","60","75","90","120"], width=400)
        self.duration_menu.set("60")
        self.duration_menu.pack(pady=(0,20))

        ctk.CTkLabel(main_frame, text="Session Price ($)").pack(anchor="w", pady=(0,5))
        self.price_entry = ctk.CTkEntry(main_frame, width=400)
        self.price_entry.pack(pady=(0,20))
        self.price_entry.insert(0, "75.00")  # Simulate placeholder by inserting here

        ctk.CTkLabel(main_frame, text="Additional Notes (optional)").pack(anchor="w", pady=(0,5))
        self.notes_textbox = ctk.CTkTextbox(main_frame, height=80, width=400)
        self.notes_textbox.pack(pady=(0,20))
        # placeholder_text removed as not supported; consider other approaches if placeholder needed

        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(20,0))

        cancel_button = ctk.CTkButton(button_frame, text="Cancel", width=100, command=self.cancel)
        cancel_button.pack(side="right", padx=(10,0))

        self.book_button = ctk.CTkButton(button_frame, text="Book Session", width=120, command=self.book_session)
        self.book_button.pack(side="right")

        self.payment_button = ctk.CTkButton(button_frame, text="Book & Pay", width=120, fg_color="green", hover_color="dark green", command=self.book_and_pay)
        self.payment_button.pack(side="right", padx=(0,10))

        self.hour_menu.set("09")
        self.minute_menu.set("00")

    def center_dialog(self):
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")

    def book_session(self):
        if self.trainer_menu.get() == "No trainers available":
            messagebox.showerror("Error", "No trainers available to book with.")
            return

        trainer_selection = self.trainer_menu.get()
        try:
            trainer_id = int(trainer_selection.split("ID: ")[1].split(")")[0])
        except (IndexError, ValueError):
            messagebox.showerror("Error", "Please select a valid trainer.")
            return

        try:
            price = float(self.price_entry.get().strip())
            if price <= 0:
                raise ValueError("Price must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid price.")
            return

        # Use get_date() method to get a datetime.date object, not string
        selected_date = self.date_entry.get_date()
        hour = int(self.hour_menu.get())
        minute = int(self.minute_menu.get())

        session_datetime = datetime.combine(selected_date, datetime.min.time().replace(hour=hour, minute=minute))

        if session_datetime <= datetime.now():
            messagebox.showerror("Error", "Session date and time must be in the future.")
            return

        session = Session(
            member_id=self.member_id,
            trainer_id=trainer_id,
            session_date=session_datetime.strftime('%Y-%m-%d %H:%M:%S'),
            duration=int(self.duration_menu.get()),
            session_type=self.type_menu.get(),
            status='scheduled',
            price=price,
            notes=self.notes_textbox.get("1.0", "end-1c").strip()
        )

        try:
            session.save()
            member = User.get_by_id(self.member_id)
            trainer = User.get_by_id(trainer_id)

            Notification.create_notification(
                self.member_id,
                "Session Booked",
                f"Your {self.type_menu.get()} session with {trainer.full_name} has been scheduled for {session_datetime.strftime('%B %d, %Y at %I:%M %p')}.",
                "success"
            )

            Notification.create_notification(
                trainer_id,
                "New Session Request",
                f"{member.full_name} has booked a {self.type_menu.get()} session with you for {session_datetime.strftime('%B %d, %Y at %I:%M %p')}.",
                "info"
            )

            messagebox.showinfo("Success", "Booking request sent!")
            self.book_button.configure(state="disabled")
            self.payment_button.configure(state="disabled")

            self.result = True
            self.dialog.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to book session: {str(e)}")

    def book_and_pay(self):
        if self.book_session_internal():
            from views.payment_dialog import PaymentDialog
            payment_dialog = PaymentDialog(self.parent, self.created_session, self.member_id, self.trainer_id)
            if payment_dialog.result:
                messagebox.showinfo("Success", "Session booked and payment processed successfully!")
            self.book_button.configure(state="disabled")
            self.payment_button.configure(state="disabled")
            self.result = True
            self.dialog.destroy()

    def book_session_internal(self):
        if self.trainer_menu.get() == "No trainers available":
            messagebox.showerror("Error", "No trainers available to book with.")
            return False

        trainer_selection = self.trainer_menu.get()
        try:
            self.trainer_id = int(trainer_selection.split("ID: ")[1].split(")")[0])
        except (IndexError, ValueError):
            messagebox.showerror("Error", "Please select a valid trainer.")
            return False

        try:
            price = float(self.price_entry.get().strip())
            if price <= 0:
                raise ValueError("Price must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid price.")
            return False

        selected_date = self.date_entry.get_date()
        hour = int(self.hour_menu.get())
        minute = int(self.minute_menu.get())

        session_datetime = datetime.combine(selected_date, datetime.min.time().replace(hour=hour, minute=minute))

        if session_datetime <= datetime.now():
            messagebox.showerror("Error", "Session date and time must be in the future.")
            return False

        session = Session(
            member_id=self.member_id,
            trainer_id=self.trainer_id,
            session_date=session_datetime.strftime('%Y-%m-%d %H:%M:%S'),
            duration=int(self.duration_menu.get()),
            session_type=self.type_menu.get(),
            status='scheduled',
            price=price,
            notes=self.notes_textbox.get("1.0", "end-1c").strip()
        )

        try:
            session.save()
            self.created_session = session
            member = User.get_by_id(self.member_id)
            trainer = User.get_by_id(self.trainer_id)

            Notification.create_notification(
                self.member_id,
                "Session Booked",
                f"Your {self.type_menu.get()} session with {trainer.full_name} has been scheduled for {session_datetime.strftime('%B %d, %Y at %I:%M %p')}.",
                "success"
            )

            Notification.create_notification(
                self.trainer_id,
                "New Session Request",
                f"{member.full_name} has booked a {self.type_menu.get()} session with you for {session_datetime.strftime('%B %d, %Y at %I:%M %p')}.",
                "info"
            )

            return True

        except Exception as e:
            messagebox.showerror("Error", f"Failed to book session: {str(e)}")
            return False

    def cancel(self):
        self.result = False
        self.dialog.destroy()
