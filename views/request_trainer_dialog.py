import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
from models.user import User
from models.session_request import SessionRequest
from models.notification import Notification

class RequestTrainerDialog:
    def __init__(self, parent, member_id):
        self.parent = parent
        self.member_id = member_id
        self.result = None
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup trainer request dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Request Training Session")
        self.dialog.geometry("500x650")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main container
        main_frame = ctk.CTkScrollableFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Request Training Session",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Trainer selection
        trainer_label = ctk.CTkLabel(main_frame, text="Select Trainer")
        trainer_label.pack(anchor="w", pady=(0, 5))
        
        trainers = User.get_all_by_type('trainer')
        trainer_names = [f"{trainer.full_name} - {trainer.email}" for trainer in trainers]
        
        self.trainer_menu = ctk.CTkOptionMenu(
            main_frame,
            values=trainer_names if trainer_names else ["No trainers available"],
            width=400
        )
        self.trainer_menu.pack(pady=(0, 20))
        
        # Session type
        type_label = ctk.CTkLabel(main_frame, text="Session Type")
        type_label.pack(anchor="w", pady=(0, 5))
        
        self.type_menu = ctk.CTkOptionMenu(
            main_frame,
            values=[
                "Personal Training",
                "Strength Training",
                "Cardio Session",
                "Flexibility & Mobility",
                "Nutrition Consultation",
                "Fitness Assessment",
                "Weight Loss Program",
                "Muscle Building",
                "Sports-Specific Training"
            ],
            width=400
        )
        self.type_menu.pack(pady=(0, 20))
        
        # Preferred date
        date_label = ctk.CTkLabel(main_frame, text="Preferred Date")
        date_label.pack(anchor="w", pady=(0, 5))
        
        # Create a frame to hold the date entry
        date_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        date_frame.pack(fill="x", pady=(0, 20))
        
        # Date entry widget
        self.date_entry = DateEntry(
            date_frame,
            width=12,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            year=datetime.now().year,
            month=datetime.now().month,
            day=datetime.now().day,
            mindate=datetime.now().date(),
            maxdate=(datetime.now() + timedelta(days=90)).date()
        )
        self.date_entry.pack(side="left")
        
        # Preferred time
        time_label = ctk.CTkLabel(main_frame, text="Preferred Time")
        time_label.pack(anchor="w", pady=(0, 5))
        
        time_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        time_frame.pack(fill="x", pady=(0, 20))
        
        # Hour selection
        self.hour_menu = ctk.CTkOptionMenu(
            time_frame,
            values=[f"{i:02d}" for i in range(6, 22)],  # 6 AM to 9 PM
            width=80
        )
        self.hour_menu.pack(side="left", padx=(0, 10))
        
        colon_label = ctk.CTkLabel(time_frame, text=":")
        colon_label.pack(side="left")
        
        # Minute selection
        self.minute_menu = ctk.CTkOptionMenu(
            time_frame,
            values=["00", "15", "30", "45"],
            width=80
        )
        self.minute_menu.pack(side="left", padx=(10, 0))
        
        # Duration
        duration_label = ctk.CTkLabel(main_frame, text="Preferred Duration (minutes)")
        duration_label.pack(anchor="w", pady=(0, 5))
        
        self.duration_menu = ctk.CTkOptionMenu(
            main_frame,
            values=["30", "45", "60", "75", "90", "120"],
            width=400
        )
        self.duration_menu.set("60")
        self.duration_menu.pack(pady=(0, 20))
        
        # Message to trainer
        message_label = ctk.CTkLabel(main_frame, text="Message to Trainer")
        message_label.pack(anchor="w", pady=(0, 5))
        
        self.message_textbox = ctk.CTkTextbox(
            main_frame,
            height=100,
            width=400,
            placeholder_text="Tell the trainer about your fitness goals, experience level, or any specific requirements..."
        )
        self.message_textbox.pack(pady=(0, 20))
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(20, 0))
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=100,
            command=self.cancel
        )
        cancel_button.pack(side="right", padx=(10, 0))
        
        send_request_button = ctk.CTkButton(
            button_frame,
            text="Send Request",
            width=120,
            command=self.send_request
        )
        send_request_button.pack(side="right")
        
        # Set default values
        self.hour_menu.set("09")
        self.minute_menu.set("00")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def send_request(self):
        """Send training request to trainer"""
        # Validate trainer selection
        if self.trainer_menu.get() == "No trainers available":
            messagebox.showerror("Error", "No trainers available to request.")
            return
        
        # Extract trainer from selection
        trainer_selection = self.trainer_menu.get()
        trainer_email = trainer_selection.split(" - ")[1]
        
        # Find trainer by email
        trainers = User.get_all_by_type('trainer')
        selected_trainer = None
        for trainer in trainers:
            if trainer.email == trainer_email:
                selected_trainer = trainer
                break
        
        if not selected_trainer:
            messagebox.showerror("Error", "Selected trainer not found.")
            return
        
        # Build preferred datetime
        selected_date = self.date_entry.get()
        hour = int(self.hour_menu.get())
        minute = int(self.minute_menu.get())
        
        preferred_time = f"{hour:02d}:{minute:02d}"
        
        # Get message
        message = self.message_textbox.get("1.0", "end-1c").strip()
        if not message:
            message = "I would like to request a training session with you."
        
        # Create session request
        session_request = SessionRequest(
            requester_id=self.member_id,
            target_id=selected_trainer.id,
            request_type='client_to_trainer',
            session_type=self.type_menu.get(),
            preferred_date=selected_date.strftime('%Y-%m-%d'),
            preferred_time=preferred_time,
            duration=int(self.duration_menu.get()),
            message=message,
            status='pending'
        )
        
        try:
            session_request.save()
            
            # Create notification for trainer
            member = User.get_by_id(self.member_id)
            Notification.create_notification(
                selected_trainer.id,
                "New Training Request",
                f"{member.full_name} has requested a {self.type_menu.get()} session with you for {selected_date.strftime('%B %d, %Y')} at {preferred_time}. Check your requests to respond.",
                "info"
            )
            
            # Create confirmation notification for member
            Notification.create_notification(
                self.member_id,
                "Request Sent",
                f"Your training request has been sent to {selected_trainer.full_name}. You'll be notified when they respond.",
                "success"
            )
            
            self.result = True
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send request: {str(e)}")
    
    def cancel(self):
        """Cancel request"""
        self.result = False
        self.dialog.destroy()