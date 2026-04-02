import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from models.equipment import Equipment

class EquipmentManagementDialog:
    def __init__(self, parent):
        self.parent = parent
        self.result = None
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup equipment management dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Equipment Management")
        self.dialog.geometry("800x600")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main container
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title and add equipment button
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=20)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Equipment Management",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(side="left")
        
        add_equipment_button = ctk.CTkButton(
            header_frame,
            text="+ Add Equipment",
            command=self.add_equipment
        )
        add_equipment_button.pack(side="right")
        
        # Equipment list
        self.equipment_frame = ctk.CTkScrollableFrame(main_frame)
        self.equipment_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load equipment
        self.load_equipment()
        
        # Close button
        close_button = ctk.CTkButton(
            main_frame,
            text="Close",
            command=self.close_dialog
        )
        close_button.pack(pady=20)
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def load_equipment(self):
        """Load and display equipment"""
        # Clear current display
        for widget in self.equipment_frame.winfo_children():
            widget.destroy()
        
        equipment_list = Equipment.get_all()
        
        if equipment_list:
            for equipment in equipment_list:
                self.create_equipment_card(equipment)
        else:
            no_equipment_label = ctk.CTkLabel(
                self.equipment_frame,
                text="No equipment registered yet.",
                font=ctk.CTkFont(size=16),
                text_color="gray"
            )
            no_equipment_label.pack(pady=50)
    
    def create_equipment_card(self, equipment):
        """Create equipment card widget"""
        card = ctk.CTkFrame(self.equipment_frame)
        card.pack(fill="x", pady=5, padx=10)
        
        # Equipment header
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=15)
        
        equipment_name = ctk.CTkLabel(
            header_frame,
            text=equipment.name,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        equipment_name.pack(side="left")
        
        # Status indicator
        status_colors = {
            'available': 'green',
            'in_use': 'orange',
            'maintenance': 'red',
            'out_of_order': 'red'
        }
        
        status_label = ctk.CTkLabel(
            header_frame,
            text=f"● {equipment.status.replace('_', ' ').title()}",
            text_color=status_colors.get(equipment.status, 'gray')
        )
        status_label.pack(side="right")
        
        # Equipment details
        details_frame = ctk.CTkFrame(card, fg_color="transparent")
        details_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        details_text = f"Category: {equipment.category or 'Not specified'}\n"
        details_text += f"Quantity: {equipment.quantity}\n"
        if equipment.description:
            details_text += f"Description: {equipment.description}\n"
        if equipment.maintenance_date:
            details_text += f"Last Maintenance: {equipment.maintenance_date}"
        
        details_label = ctk.CTkLabel(
            details_frame,
            text=details_text,
            justify="left"
        )
        details_label.pack(anchor="w")
        
        # Action buttons
        button_frame = ctk.CTkFrame(card, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        edit_button = ctk.CTkButton(
            button_frame,
            text="Edit",
            width=80,
            command=lambda e=equipment: self.edit_equipment(e)
        )
        edit_button.pack(side="right", padx=(5, 0))
        
        maintenance_button = ctk.CTkButton(
            button_frame,
            text="Maintenance",
            width=100,
            fg_color="orange",
            command=lambda e=equipment: self.schedule_maintenance(e)
        )
        maintenance_button.pack(side="right", padx=(5, 0))
    
    def add_equipment(self):
        """Add new equipment"""
        dialog = EquipmentEntryDialog(self.dialog)
        if dialog.result:
            self.load_equipment()
    
    def edit_equipment(self, equipment):
        """Edit equipment"""
        dialog = EquipmentEntryDialog(self.dialog, equipment)
        if dialog.result:
            self.load_equipment()
    
    def schedule_maintenance(self, equipment):
        """Schedule maintenance for equipment"""
        if messagebox.askyesno("Schedule Maintenance", f"Schedule maintenance for {equipment.name}?"):
            equipment.status = 'maintenance'
            equipment.maintenance_date = datetime.now().strftime('%Y-%m-%d')
            equipment.save()
            messagebox.showinfo("Success", "Equipment scheduled for maintenance!")
            self.load_equipment()
    
    def close_dialog(self):
        """Close dialog"""
        self.result = True
        self.dialog.destroy()


class EquipmentEntryDialog:
    def __init__(self, parent, equipment=None):
        self.parent = parent
        self.equipment = equipment
        self.result = False
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup equipment entry dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Add Equipment" if not self.equipment else "Edit Equipment")
        self.dialog.geometry("500x600")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main container
        main_frame = ctk.CTkScrollableFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Equipment name
        name_label = ctk.CTkLabel(main_frame, text="Equipment Name")
        name_label.pack(anchor="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(main_frame, width=400)
        if self.equipment:
            self.name_entry.insert(0, self.equipment.name)
        self.name_entry.pack(pady=(0, 15))
        
        # Category
        category_label = ctk.CTkLabel(main_frame, text="Category")
        category_label.pack(anchor="w", pady=(0, 5))
        
        self.category_menu = ctk.CTkOptionMenu(
            main_frame,
            values=[
                "Cardio", "Strength", "Free Weights", "Functional Training",
                "Flexibility", "Recovery", "Other"
            ],
            width=400
        )
        if self.equipment and self.equipment.category:
            self.category_menu.set(self.equipment.category)
        self.category_menu.pack(pady=(0, 15))
        
        # Description
        desc_label = ctk.CTkLabel(main_frame, text="Description")
        desc_label.pack(anchor="w", pady=(0, 5))
        
        self.desc_textbox = ctk.CTkTextbox(main_frame, height=80, width=400)
        if self.equipment and self.equipment.description:
            self.desc_textbox.insert("1.0", self.equipment.description)
        self.desc_textbox.pack(pady=(0, 15))
        
        # Quantity
        quantity_label = ctk.CTkLabel(main_frame, text="Quantity")
        quantity_label.pack(anchor="w", pady=(0, 5))
        
        self.quantity_entry = ctk.CTkEntry(main_frame, width=400)
        if self.equipment:
            self.quantity_entry.insert(0, str(self.equipment.quantity))
        else:
            self.quantity_entry.insert(0, "1")
        self.quantity_entry.pack(pady=(0, 15))
        
        # Status
        status_label = ctk.CTkLabel(main_frame, text="Status")
        status_label.pack(anchor="w", pady=(0, 5))
        
        self.status_menu = ctk.CTkOptionMenu(
            main_frame,
            values=["Available", "In Use", "Maintenance", "Out of Order"],
            width=400
        )
        if self.equipment:
            self.status_menu.set(self.equipment.status.replace('_', ' ').title())
        self.status_menu.pack(pady=(0, 15))
        
        # Cost
        cost_label = ctk.CTkLabel(main_frame, text="Cost ($)")
        cost_label.pack(anchor="w", pady=(0, 5))
        
        self.cost_entry = ctk.CTkEntry(main_frame, width=400)
        if self.equipment and self.equipment.cost:
            self.cost_entry.insert(0, str(self.equipment.cost))
        self.cost_entry.pack(pady=(0, 15))
        
        # Purchase date
        purchase_label = ctk.CTkLabel(main_frame, text="Purchase Date")
        purchase_label.pack(anchor="w", pady=(0, 5))
        
        from tkcalendar import DateEntry
        self.purchase_date_entry = DateEntry(
            main_frame,
            width=12,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            year=datetime.now().year,
            month=datetime.now().month,
            day=datetime.now().day,
            maxdate=datetime.now().date()
        )
        self.purchase_date_entry.pack(anchor="w", pady=(0, 20))
        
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
        
        save_button = ctk.CTkButton(
            button_frame,
            text="Save Equipment",
            width=120,
            command=self.save_equipment
        )
        save_button.pack(side="right")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def save_equipment(self):
        """Save equipment"""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter equipment name")
            return
        
        try:
            quantity = int(self.quantity_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity")
            return
        
        cost = None
        cost_text = self.cost_entry.get().strip()
        if cost_text:
            try:
                cost = float(cost_text)
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid cost")
                return
        
        if not self.equipment:
            self.equipment = Equipment()
        
        self.equipment.name = name
        self.equipment.category = self.category_menu.get()
        self.equipment.description = self.desc_textbox.get("1.0", "end-1c").strip()
        self.equipment.quantity = quantity
        self.equipment.status = self.status_menu.get().lower().replace(' ', '_')
        self.equipment.cost = cost
        self.equipment.purchase_date = self.purchase_date_entry.get().strftime('%Y-%m-%d')
        
        try:
            self.equipment.save()
            self.result = True
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save equipment: {str(e)}")
    
    def cancel(self):
        """Cancel equipment entry"""
        self.result = False
        self.dialog.destroy()