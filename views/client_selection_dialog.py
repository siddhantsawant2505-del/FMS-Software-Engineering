import customtkinter as ctk
from tkinter import messagebox

class ClientSelectionDialog:
    def __init__(self, parent, clients):
        self.parent = parent
        self.clients = clients
        self.selected_client = None
        self.result = False
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup client selection dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Select Client")
        self.dialog.geometry("400x500")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main container
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Select Client",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # Clients list
        clients_frame = ctk.CTkScrollableFrame(main_frame)
        clients_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        self.selected_var = ctk.StringVar()
        
        for client in self.clients:
            client_frame = ctk.CTkFrame(clients_frame)
            client_frame.pack(fill="x", pady=5, padx=10)
            
            radio_button = ctk.CTkRadioButton(
                client_frame,
                text=f"{client.full_name} ({client.email})",
                variable=self.selected_var,
                value=str(client.id)
            )
            radio_button.pack(anchor="w", padx=15, pady=10)
        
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
        
        select_button = ctk.CTkButton(
            button_frame,
            text="Select",
            width=100,
            command=self.select_client
        )
        select_button.pack(side="right")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def select_client(self):
        """Select client"""
        selected_id = self.selected_var.get()
        if not selected_id:
            messagebox.showerror("Error", "Please select a client")
            return
        
        # Find selected client
        for client in self.clients:
            if str(client.id) == selected_id:
                self.selected_client = client
                break
        
        self.result = True
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel selection"""
        self.result = False
        self.dialog.destroy()