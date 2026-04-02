import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
from models.user import User
from models.session_request import SessionRequest
from models.notification import Notification

class OfferTrainingDialog:
    def __init__(self, parent, trainer_id, client_id=None):
        self.parent = parent
        self.trainer_id = trainer_id
        self.client_id = client_id
        self.result = None
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup training offer dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Offer Training Session")
        self.dialog.geometry("500x700")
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
            text="Offer Training Session",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Client selection (if not pre-selected)
        client_label = ctk.CTkLabel(main_frame, text="Select Client")
        client_label.pack(anchor="w", pady=(0, 5))
        
        members = User.get_all_by_type('member')
        member_names = [f"{member.full_name} - {member.email}" for member in members]
        
        self.client_menu = ctk.CTkOptionMenu(
            main_frame,
            values=member_names if member_names else ["No members available"],
            width=400
        )
        self.client_menu.pack(pady=(0, 20))
        
        # Pre-select client if provided
        if self.client_id:
            selected_client = User.get_by_id(self.client_id)
            if selected_client:
                client_text = f"{selected_client.full_name} - {selected_client.email}"
                self.client_menu.set(client_text)
        
        # Session type
        type_label = ctk.CTkLabel(main_frame, text="Training Type Offered")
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
                "Sports-Specific Training",
                "Rehabilitation Training",
                "Group Training"
            ],
            width=400
        )
        self.type_menu.pack(pady=(0, 20))
        
        # Suggested date
        date_label = ctk.CTkLabel(main_frame, text="Suggested Date")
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
        
        # Suggested time
        time_label = ctk.CTkLabel(main_frame, text="Suggested Time")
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
        duration_label = ctk.CTkLabel(main_frame, text="Session Duration (minutes)")
        duration_label.pack(anchor="w", pady=(0, 5))
        
        self.duration_menu = ctk.CTkOptionMenu(
            main_frame,
            values=["30", "45", "60", "75", "90", "120"],
            width=400
        )
        self.duration_menu.set("60")
        self.duration_menu.pack(pady=(0, 20))
        
        # Offer message
        message_label = ctk.CTkLabel(main_frame, text="Your Training Offer Message")
        message_label.pack(anchor="w", pady=(0, 5))
        
        self.message_textbox = ctk.CTkTextbox(
            main_frame,
            height=120,
            width=400,
            placeholder_text="Introduce yourself and explain what you can offer this client. Mention your specializations, experience, and how you can help them achieve their fitness goals..."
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
        
        send_offer_button = ctk.CTkButton(
            button_frame,
            text="Send Offer",
            width=120,
            command=self.send_offer
        )
        send_offer_button.pack(side="right")
        
        # Set default values
        self.hour_menu.set("09")
        self.minute_menu.set("00")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def send_offer(self):
        """Send training offer to client"""
        # Validate client selection
        if self.client_menu.get() == "No members available":
            messagebox.showerror("Error", "No members available to offer training.")
            return
        
        # Extract client from selection
        client_selection = self.client_menu.get()
        client_email = client_selection.split(" - ")[1]
        
        # Find client by email
        members = User.get_all_by_type('member')
        selected_client = None
        for member in members:
            if member.email == client_email:
                selected_client = member
                break
        
        if not selected_client:
            messagebox.showerror("Error", "Selected client not found.")
            return
        
        # Build suggested datetime
        selected_date = self.date_entry.get()
        hour = int(self.hour_menu.get())
        minute = int(self.minute_menu.get())
        
        suggested_time = f"{hour:02d}:{minute:02d}"
        
        # Get message
        message = self.message_textbox.get("1.0", "end-1c").strip()
        if not message:
            message = "I would like to offer you a training session. I believe I can help you achieve your fitness goals."
        
        # Create session request
        session_request = SessionRequest(
            requester_id=self.trainer_id,
            target_id=selected_client.id,
            request_type='trainer_to_client',
            session_type=self.type_menu.get(),
            preferred_date=selected_date.strftime('%Y-%m-%d'),
            preferred_time=suggested_time,
            duration=int(self.duration_menu.get()),
            message=message,
            status='pending'
        )
        
        try:
            session_request.save()
            
            # Create notification for client
            trainer = User.get_by_id(self.trainer_id)
            Notification.create_notification(
                selected_client.id,
                "Training Offer Received",
                f"Trainer {trainer.full_name} has offered you a {self.type_menu.get()} session for {selected_date.strftime('%B %d, %Y')} at {suggested_time}. Check your requests to respond.",
                "info"
            )
            
            # Create confirmation notification for trainer
            Notification.create_notification(
                self.trainer_id,
                "Offer Sent",
                f"Your training offer has been sent to {selected_client.full_name}. You'll be notified when they respond.",
                "success"
            )
            
            self.result = True
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send offer: {str(e)}")
    
    def cancel(self):
        """Cancel offer"""
        self.result = False
        self.dialog.destroy()