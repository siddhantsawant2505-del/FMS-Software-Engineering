import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from models.progress import Payment
from models.notification import Notification
import uuid

class PaymentDialog:
    def __init__(self, parent, session, member_id, trainer_id):
        self.parent = parent
        self.session = session
        self.member_id = member_id
        self.trainer_id = trainer_id
        self.result = None
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup payment processing dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Process Payment")
        self.dialog.geometry("500x600")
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
            text="Process Payment",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Session details
        session_frame = ctk.CTkFrame(main_frame)
        session_frame.pack(fill="x", pady=(0, 20))
        
        session_title = ctk.CTkLabel(
            session_frame,
            text="Session Details",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        session_title.pack(pady=(15, 10))
        
        session_info = f"Session Type: {self.session.session_type or 'Training Session'}\n"
        session_info += f"Date: {self.session.session_date or 'TBD'}\n"
        session_info += f"Duration: {self.session.duration or 60} minutes\n"
        session_info += f"Amount: ${self.session.price:.2f}" if self.session.price else "Amount: $0.00"
        
        session_details = ctk.CTkLabel(
            session_frame,
            text=session_info,
            justify="left"
        )
        session_details.pack(padx=20, pady=(0, 15))
        
        # Payment method
        payment_label = ctk.CTkLabel(main_frame, text="Payment Method")
        payment_label.pack(anchor="w", pady=(0, 5))
        
        self.payment_method = ctk.CTkOptionMenu(
            main_frame,
            values=["Credit Card", "Debit Card", "Cash", "Bank Transfer", "PayPal"],
            width=400
        )
        self.payment_method.pack(pady=(0, 15))
        
        # Credit card details (shown when credit/debit card selected)
        self.card_frame = ctk.CTkFrame(main_frame)
        self.card_frame.pack(fill="x", pady=(0, 15))
        
        card_title = ctk.CTkLabel(
            self.card_frame,
            text="Card Details",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        card_title.pack(pady=(15, 10))
        
        # Card number
        card_number_label = ctk.CTkLabel(self.card_frame, text="Card Number")
        card_number_label.pack(anchor="w", padx=20, pady=(0, 5))
        
        self.card_number_entry = ctk.CTkEntry(
            self.card_frame,
            placeholder_text="1234 5678 9012 3456",
            width=350
        )
        self.card_number_entry.pack(padx=20, pady=(0, 10))
        
        # Expiry and CVV
        card_details_frame = ctk.CTkFrame(self.card_frame, fg_color="transparent")
        card_details_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        expiry_label = ctk.CTkLabel(card_details_frame, text="Expiry (MM/YY)")
        expiry_label.pack(side="left")
        
        self.expiry_entry = ctk.CTkEntry(card_details_frame, placeholder_text="12/25", width=100)
        self.expiry_entry.pack(side="left", padx=(10, 30))
        
        cvv_label = ctk.CTkLabel(card_details_frame, text="CVV")
        cvv_label.pack(side="left")
        
        self.cvv_entry = ctk.CTkEntry(card_details_frame, placeholder_text="123", width=80)
        self.cvv_entry.pack(side="left", padx=(10, 0))
        
        # Cardholder name
        name_label = ctk.CTkLabel(self.card_frame, text="Cardholder Name")
        name_label.pack(anchor="w", padx=20, pady=(10, 5))
        
        self.cardholder_entry = ctk.CTkEntry(
            self.card_frame,
            placeholder_text="John Doe",
            width=350
        )
        self.cardholder_entry.pack(padx=20, pady=(0, 15))
        
        # Billing address
        billing_label = ctk.CTkLabel(main_frame, text="Billing Address")
        billing_label.pack(anchor="w", pady=(0, 5))
        
        self.billing_textbox = ctk.CTkTextbox(
            main_frame,
            height=80,
            width=400,
            placeholder_text="Enter billing address..."
        )
        self.billing_textbox.pack(pady=(0, 15))
        
        # Payment summary
        summary_frame = ctk.CTkFrame(main_frame)
        summary_frame.pack(fill="x", pady=(0, 20))
        
        summary_title = ctk.CTkLabel(
            summary_frame,
            text="Payment Summary",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        summary_title.pack(pady=(15, 10))
        
        amount = self.session.price or 0.00
        tax = amount * 0.08  # 8% tax
        total = amount + tax
        
        summary_text = f"Subtotal: ${amount:.2f}\n"
        summary_text += f"Tax (8%): ${tax:.2f}\n"
        summary_text += f"Total: ${total:.2f}"
        
        summary_details = ctk.CTkLabel(
            summary_frame,
            text=summary_text,
            justify="left",
            font=ctk.CTkFont(size=14)
        )
        summary_details.pack(padx=20, pady=(0, 15))
        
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
        
        process_button = ctk.CTkButton(
            button_frame,
            text="Process Payment",
            width=140,
            fg_color="green",
            hover_color="dark green",
            command=self.process_payment
        )
        process_button.pack(side="right")
        
        # Bind payment method change
        self.payment_method.configure(command=self.on_payment_method_change)
        self.on_payment_method_change("Credit Card")  # Default
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def on_payment_method_change(self, method):
        """Handle payment method change"""
        if method in ["Credit Card", "Debit Card"]:
            self.card_frame.pack(fill="x", pady=(0, 15), before=self.billing_textbox)
        else:
            self.card_frame.pack_forget()
    
    def process_payment(self):
        """Process the payment"""
        payment_method = self.payment_method.get().lower().replace(" ", "_")
        
        # Validate payment method specific fields
        if payment_method in ["credit_card", "debit_card"]:
            if not self.validate_card_details():
                return
        
        # Calculate total amount
        amount = self.session.price or 0.00
        tax = amount * 0.08
        total_amount = amount + tax
        
        # Create payment record
        payment = Payment(
            payer_id=self.member_id,
            payee_id=self.trainer_id,
            session_id=self.session.id,
            amount=total_amount,
            payment_method=payment_method,
            status='completed',  # In real app, this would be 'pending' until confirmed
            transaction_id=str(uuid.uuid4()),  # Generate unique transaction ID
            payment_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
        
        try:
            payment.save()
            
            # Create notifications
            from models.user import User
            member = User.get_by_id(self.member_id)
            trainer = User.get_by_id(self.trainer_id)
            
            # Notify member
            Notification.create_notification(
                self.member_id,
                "Payment Processed",
                f"Your payment of ${total_amount:.2f} for the session with {trainer.full_name if trainer else 'trainer'} has been processed successfully.",
                "success"
            )
            
            # Notify trainer
            Notification.create_notification(
                self.trainer_id,
                "Payment Received",
                f"Payment of ${total_amount:.2f} received from {member.full_name if member else 'client'} for your training session.",
                "success"
            )
            
            self.result = True
            messagebox.showinfo("Success", f"Payment of ${total_amount:.2f} processed successfully!")
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Payment processing failed: {str(e)}")
    
    def validate_card_details(self):
        """Validate credit card details"""
        card_number = self.card_number_entry.get().strip().replace(" ", "")
        expiry = self.expiry_entry.get().strip()
        cvv = self.cvv_entry.get().strip()
        cardholder = self.cardholder_entry.get().strip()
        
        if not card_number or len(card_number) < 13:
            messagebox.showerror("Error", "Please enter a valid card number")
            return False
        
        if not expiry or len(expiry) != 5 or "/" not in expiry:
            messagebox.showerror("Error", "Please enter expiry in MM/YY format")
            return False
        
        if not cvv or len(cvv) < 3:
            messagebox.showerror("Error", "Please enter a valid CVV")
            return False
        
        if not cardholder:
            messagebox.showerror("Error", "Please enter cardholder name")
            return False
        
        return True
    
    def cancel(self):
        """Cancel payment"""
        self.result = False
        self.dialog.destroy()