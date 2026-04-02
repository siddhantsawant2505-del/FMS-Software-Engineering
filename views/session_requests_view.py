import customtkinter as ctk
from tkinter import messagebox
from models.session_request import SessionRequest
from models.user import User
from models.session import Session
from models.notification import Notification
from datetime import datetime

class SessionRequestsView:
    def __init__(self, parent, user_id, user_type):
        self.parent = parent
        self.user_id = user_id
        self.user_type = user_type
        
        self.setup_ui()
        self.load_requests()
    
    def setup_ui(self):
        """Setup session requests interface"""
        # Clear parent
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        # Title
        title_label = ctk.CTkLabel(
            self.parent,
            text="Session Requests",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # Tabs for different request types
        self.tab_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        self.tab_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        self.tab_buttons = {}
        
        # Received requests tab
        self.received_button = ctk.CTkButton(
            self.tab_frame,
            text="Received Requests",
            width=150,
            command=lambda: self.switch_tab("received")
        )
        self.received_button.pack(side="left", padx=(0, 10))
        self.tab_buttons["received"] = self.received_button
        
        # Sent requests tab
        self.sent_button = ctk.CTkButton(
            self.tab_frame,
            text="Sent Requests",
            width=150,
            fg_color="gray",
            command=lambda: self.switch_tab("sent")
        )
        self.sent_button.pack(side="left")
        self.tab_buttons["sent"] = self.sent_button
        
        # Current tab
        self.current_tab = "received"
        
        # Requests container
        self.requests_frame = ctk.CTkScrollableFrame(self.parent)
        self.requests_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    
    def switch_tab(self, tab_name):
        """Switch between tabs"""
        # Update button colors
        for name, button in self.tab_buttons.items():
            if name == tab_name:
                button.configure(fg_color=["#3B82F6", "#1E40AF"])
            else:
                button.configure(fg_color="gray")
        
        self.current_tab = tab_name
        self.load_requests()
    
    def load_requests(self):
        """Load and display session requests"""
        # Clear current requests
        for widget in self.requests_frame.winfo_children():
            widget.destroy()
        
        if self.current_tab == "received":
            # Show requests where user is the target
            requests = SessionRequest.get_pending_requests_for_target(self.user_id)
            if not requests:
                no_requests_label = ctk.CTkLabel(
                    self.requests_frame,
                    text="No pending requests received.",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_requests_label.pack(pady=50)
                return
        else:
            # Show requests where user is the requester
            requests = SessionRequest.get_requests_for_user(self.user_id)
            requests = [r for r in requests if r.requester_id == self.user_id]
            if not requests:
                no_requests_label = ctk.CTkLabel(
                    self.requests_frame,
                    text="No requests sent yet.",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_requests_label.pack(pady=50)
                return
        
        # Display requests
        for request in requests:
            self.create_request_card(request)
    
    def create_request_card(self, request):
        """Create a request card widget"""
        card = ctk.CTkFrame(self.requests_frame)
        card.pack(fill="x", pady=10, padx=10)
        
        # Request header
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=15)
        
        # Get user info
        if self.current_tab == "received":
            other_user = User.get_by_id(request.requester_id)
            if request.request_type == 'client_to_trainer':
                header_text = f"Training Request from {other_user.full_name}"
            else:
                header_text = f"Training Offer from {other_user.full_name}"
        else:
            other_user = User.get_by_id(request.target_id)
            if request.request_type == 'client_to_trainer':
                header_text = f"Request sent to {other_user.full_name}"
            else:
                header_text = f"Offer sent to {other_user.full_name}"
        
        # Status color
        status_colors = {
            'pending': 'orange',
            'accepted': 'green',
            'declined': 'red',
            'cancelled': 'gray'
        }
        
        # Header with status
        title_label = ctk.CTkLabel(
            header_frame,
            text=header_text,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(side="left")
        
        status_label = ctk.CTkLabel(
            header_frame,
            text=f"● {request.status.title()}",
            text_color=status_colors.get(request.status, 'gray'),
            font=ctk.CTkFont(size=12, weight="bold")
        )
        status_label.pack(side="right")
        
        # Request details
        details_frame = ctk.CTkFrame(card, fg_color="transparent")
        details_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Session info
        session_info = f"Session Type: {request.session_type}"
        if request.preferred_date and request.preferred_time:
            session_info += f"\nPreferred Date & Time: {request.preferred_date} at {request.preferred_time}"
        if request.duration:
            session_info += f"\nDuration: {request.duration} minutes"
        
        info_label = ctk.CTkLabel(
            details_frame,
            text=session_info,
            justify="left"
        )
        info_label.pack(anchor="w")
        
        # Message
        if request.message:
            message_frame = ctk.CTkFrame(card)
            message_frame.pack(fill="x", padx=20, pady=(0, 15))
            
            message_title = ctk.CTkLabel(
                message_frame,
                text="Message:",
                font=ctk.CTkFont(size=12, weight="bold")
            )
            message_title.pack(anchor="w", padx=15, pady=(10, 5))
            
            message_label = ctk.CTkLabel(
                message_frame,
                text=request.message,
                wraplength=500,
                justify="left"
            )
            message_label.pack(anchor="w", padx=15, pady=(0, 10))
        
        # Action buttons (only for received pending requests)
        if self.current_tab == "received" and request.status == 'pending':
            button_frame = ctk.CTkFrame(card, fg_color="transparent")
            button_frame.pack(fill="x", padx=20, pady=(0, 15))
            
            decline_button = ctk.CTkButton(
                button_frame,
                text="Decline",
                width=100,
                fg_color="red",
                hover_color="dark red",
                command=lambda r=request: self.decline_request(r)
            )
            decline_button.pack(side="right", padx=(10, 0))
            
            accept_button = ctk.CTkButton(
                button_frame,
                text="Accept",
                width=100,
                fg_color="green",
                hover_color="dark green",
                command=lambda r=request: self.accept_request(r)
            )
            accept_button.pack(side="right")
        
        # Created date
        date_label = ctk.CTkLabel(
            card,
            text=f"Created: {request.created_at[:16] if request.created_at else 'Unknown'}",
            text_color="gray",
            font=ctk.CTkFont(size=10)
        )
        date_label.pack(anchor="e", padx=20, pady=(0, 10))
    
    def accept_request(self, request):
        """Accept a session request"""
        # Show response dialog
        response_dialog = ResponseDialog(self.parent, "Accept Request", "Accept this session request?")
        
        if response_dialog.result:
            try:
                request.accept(response_dialog.message)
                
                # Create actual session if it's a training request
                if request.request_type == 'client_to_trainer':
                    # Create session
                    session_datetime = f"{request.preferred_date} {request.preferred_time}:00"
                    
                    session = Session(
                        member_id=request.requester_id,
                        trainer_id=request.target_id,
                        session_date=session_datetime,
                        duration=request.duration,
                        session_type=request.session_type,
                        status='scheduled',
                        price=75.00,  # Default price, could be customized
                        notes=f"Session created from request. Original message: {request.message}"
                    )
                    session.save()
                
                messagebox.showinfo("Success", "Request accepted successfully!")
                self.load_requests()  # Refresh the view
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to accept request: {str(e)}")
    
    def decline_request(self, request):
        """Decline a session request"""
        # Show response dialog
        response_dialog = ResponseDialog(self.parent, "Decline Request", "Decline this session request?")
        
        if response_dialog.result:
            try:
                request.decline(response_dialog.message)
                messagebox.showinfo("Success", "Request declined.")
                self.load_requests()  # Refresh the view
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to decline request: {str(e)}")


class ResponseDialog:
    def __init__(self, parent, title, message):
        self.parent = parent
        self.result = False
        self.message = ""
        
        self.setup_dialog(title, message)
    
    def setup_dialog(self, title, message):
        """Setup response dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title(title)
        self.dialog.geometry("400x300")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main frame
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Message
        message_label = ctk.CTkLabel(
            main_frame,
            text=message,
            font=ctk.CTkFont(size=14)
        )
        message_label.pack(pady=(20, 15))
        
        # Response message
        response_label = ctk.CTkLabel(main_frame, text="Optional message:")
        response_label.pack(anchor="w", padx=20, pady=(10, 5))
        
        self.response_textbox = ctk.CTkTextbox(main_frame, height=80)
        self.response_textbox.pack(fill="x", padx=20, pady=(0, 20))
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=100,
            command=self.cancel
        )
        cancel_button.pack(side="right", padx=(10, 0))
        
        confirm_button = ctk.CTkButton(
            button_frame,
            text="Confirm",
            width=100,
            command=self.confirm
        )
        confirm_button.pack(side="right")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def confirm(self):
        """Confirm action"""
        self.message = self.response_textbox.get("1.0", "end-1c").strip()
        self.result = True
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel action"""
        self.result = False
        self.dialog.destroy()