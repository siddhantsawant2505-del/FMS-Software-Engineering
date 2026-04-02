import customtkinter as ctk
from tkinter import messagebox
from models.equipment import MembershipPlan

class MembershipPlanDialog:
    def __init__(self, parent, plan=None):
        self.parent = parent
        self.plan = plan
        self.result = False
        self.features = []
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup membership plan dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Create Membership Plan" if not self.plan else "Edit Membership Plan")
        self.dialog.geometry("600x700")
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
            text="Create Membership Plan" if not self.plan else "Edit Membership Plan",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Plan name
        name_label = ctk.CTkLabel(main_frame, text="Plan Name")
        name_label.pack(anchor="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(main_frame, width=500)
        if self.plan:
            self.name_entry.insert(0, self.plan.name)
        self.name_entry.pack(pady=(0, 15))
        
        # Description
        desc_label = ctk.CTkLabel(main_frame, text="Description")
        desc_label.pack(anchor="w", pady=(0, 5))
        
        self.desc_textbox = ctk.CTkTextbox(main_frame, height=80, width=500)
        if self.plan and self.plan.description:
            self.desc_textbox.insert("1.0", self.plan.description)
        self.desc_textbox.pack(pady=(0, 15))
        
        # Price and duration
        price_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        price_frame.pack(fill="x", pady=(0, 15))
        
        price_label = ctk.CTkLabel(price_frame, text="Price ($)")
        price_label.pack(side="left")
        
        self.price_entry = ctk.CTkEntry(price_frame, width=150)
        if self.plan:
            self.price_entry.insert(0, str(self.plan.price))
        self.price_entry.pack(side="left", padx=(10, 30))
        
        duration_label = ctk.CTkLabel(price_frame, text="Duration (months)")
        duration_label.pack(side="left")
        
        self.duration_entry = ctk.CTkEntry(price_frame, width=150)
        if self.plan:
            self.duration_entry.insert(0, str(self.plan.duration_months))
        self.duration_entry.pack(side="left", padx=(10, 0))
        
        # Features section
        features_label = ctk.CTkLabel(
            main_frame,
            text="Plan Features",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        features_label.pack(anchor="w", pady=(20, 10))
        
        # Features list frame
        self.features_frame = ctk.CTkScrollableFrame(main_frame, height=200)
        self.features_frame.pack(fill="x", pady=(0, 15))
        
        # Add feature button
        add_feature_button = ctk.CTkButton(
            main_frame,
            text="+ Add Feature",
            command=self.add_feature
        )
        add_feature_button.pack(pady=10)
        
        # Initialize features if editing
        if self.plan and self.plan.features:
            self.features = self.plan.features.copy()
            self.refresh_features_display()
        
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
            text="Save Plan",
            width=120,
            command=self.save_plan
        )
        save_button.pack(side="right")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def add_feature(self):
        """Add feature to plan"""
        feature_dialog = FeatureEntryDialog(self.dialog)
        if feature_dialog.result:
            self.features.append(feature_dialog.feature)
            self.refresh_features_display()
    
    def refresh_features_display(self):
        """Refresh features display"""
        # Clear current display
        for widget in self.features_frame.winfo_children():
            widget.destroy()
        
        # Display features
        for i, feature in enumerate(self.features):
            feature_frame = ctk.CTkFrame(self.features_frame)
            feature_frame.pack(fill="x", pady=2, padx=5)
            
            feature_label = ctk.CTkLabel(
                feature_frame,
                text=feature,
                font=ctk.CTkFont(size=12)
            )
            feature_label.pack(side="left", padx=10, pady=5)
            
            remove_button = ctk.CTkButton(
                feature_frame,
                text="Remove",
                width=60,
                height=25,
                fg_color="red",
                command=lambda idx=i: self.remove_feature(idx)
            )
            remove_button.pack(side="right", padx=10, pady=5)
    
    def remove_feature(self, index):
        """Remove feature from plan"""
        if 0 <= index < len(self.features):
            self.features.pop(index)
            self.refresh_features_display()
    
    def save_plan(self):
        """Save membership plan"""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a plan name")
            return
        
        description = self.desc_textbox.get("1.0", "end-1c").strip()
        
        try:
            price = float(self.price_entry.get().strip())
            duration_months = int(self.duration_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid price and duration")
            return
        
        if not self.plan:
            self.plan = MembershipPlan()
        
        self.plan.name = name
        self.plan.description = description
        self.plan.price = price
        self.plan.duration_months = duration_months
        self.plan.features = self.features
        
        try:
            self.plan.save()
            self.result = True
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save plan: {str(e)}")
    
    def cancel(self):
        """Cancel plan creation"""
        self.result = False
        self.dialog.destroy()


class FeatureEntryDialog:
    def __init__(self, parent):
        self.parent = parent
        self.result = False
        self.feature = ""
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup feature entry dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Add Feature")
        self.dialog.geometry("400x200")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main container
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Feature entry
        feature_label = ctk.CTkLabel(main_frame, text="Feature Description")
        feature_label.pack(anchor="w", padx=20, pady=(20, 5))
        
        self.feature_entry = ctk.CTkEntry(main_frame, width=300)
        self.feature_entry.pack(padx=20, pady=(0, 20))
        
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
        
        add_button = ctk.CTkButton(
            button_frame,
            text="Add Feature",
            width=100,
            command=self.add_feature
        )
        add_button.pack(side="right")
        
        # Focus on entry
        self.feature_entry.focus()
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def add_feature(self):
        """Add feature"""
        feature = self.feature_entry.get().strip()
        if not feature:
            messagebox.showerror("Error", "Please enter a feature description")
            return
        
        self.feature = feature
        self.result = True
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel feature entry"""
        self.result = False
        self.dialog.destroy()