import customtkinter as ctk
from tkinter import messagebox, filedialog
from tkcalendar import DateEntry
from datetime import datetime
from models.progress import ProgressRecord
import json

class ProgressTrackingDialog:
    def __init__(self, parent, member_id):
        self.parent = parent
        self.member_id = member_id
        self.result = None
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup progress tracking dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Record Progress")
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
            text="Record Your Progress",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Date selection
        date_label = ctk.CTkLabel(main_frame, text="Record Date")
        date_label.pack(anchor="w", pady=(0, 5))
        
        self.date_entry = DateEntry(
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
        self.date_entry.pack(anchor="w", pady=(0, 15))
        
        # Weight
        weight_label = ctk.CTkLabel(main_frame, text="Weight (lbs)")
        weight_label.pack(anchor="w", pady=(0, 5))
        
        self.weight_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Enter your weight",
            width=400
        )
        self.weight_entry.pack(pady=(0, 15))
        
        # Body fat percentage
        body_fat_label = ctk.CTkLabel(main_frame, text="Body Fat Percentage (%)")
        body_fat_label.pack(anchor="w", pady=(0, 5))
        
        self.body_fat_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Enter body fat percentage (optional)",
            width=400
        )
        self.body_fat_entry.pack(pady=(0, 15))
        
        # Muscle mass
        muscle_mass_label = ctk.CTkLabel(main_frame, text="Muscle Mass (lbs)")
        muscle_mass_label.pack(anchor="w", pady=(0, 5))
        
        self.muscle_mass_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Enter muscle mass (optional)",
            width=400
        )
        self.muscle_mass_entry.pack(pady=(0, 15))
        
        # Measurements section
        measurements_label = ctk.CTkLabel(
            main_frame,
            text="Body Measurements (inches)",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        measurements_label.pack(anchor="w", pady=(20, 10))
        
        # Measurements frame
        measurements_frame = ctk.CTkFrame(main_frame)
        measurements_frame.pack(fill="x", pady=(0, 15))
        
        self.measurement_entries = {}
        measurements = [
            ("Chest", "chest"),
            ("Waist", "waist"),
            ("Hips", "hips"),
            ("Biceps", "biceps"),
            ("Thighs", "thighs")
        ]
        
        for i, (label_text, field_name) in enumerate(measurements):
            row = i // 2
            col = i % 2
            
            measurement_frame = ctk.CTkFrame(measurements_frame, fg_color="transparent")
            measurement_frame.grid(row=row, column=col, padx=10, pady=5, sticky="ew")
            
            label = ctk.CTkLabel(measurement_frame, text=label_text, width=80)
            label.pack(side="left", padx=(10, 5))
            
            entry = ctk.CTkEntry(measurement_frame, width=100)
            entry.pack(side="left", padx=(0, 10))
            
            self.measurement_entries[field_name] = entry
        
        measurements_frame.grid_columnconfigure(0, weight=1)
        measurements_frame.grid_columnconfigure(1, weight=1)
        
        # Notes
        notes_label = ctk.CTkLabel(main_frame, text="Progress Notes")
        notes_label.pack(anchor="w", pady=(20, 5))
        
        self.notes_textbox = ctk.CTkTextbox(
            main_frame,
            height=100,
            width=400,
            placeholder_text="Record your thoughts, achievements, challenges, etc."
        )
        self.notes_textbox.pack(pady=(0, 15))
        
        # Photo upload (placeholder)
        photo_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        photo_frame.pack(fill="x", pady=(0, 20))
        
        photo_label = ctk.CTkLabel(photo_frame, text="Progress Photo (optional)")
        photo_label.pack(side="left")
        
        self.photo_button = ctk.CTkButton(
            photo_frame,
            text="Choose Photo",
            width=120,
            command=self.choose_photo
        )
        self.photo_button.pack(side="right")
        
        self.photo_path = None
        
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
            text="Save Progress",
            width=120,
            command=self.save_progress
        )
        save_button.pack(side="right")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def choose_photo(self):
        """Choose progress photo"""
        file_path = filedialog.askopenfilename(
            title="Select Progress Photo",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")]
        )
        if file_path:
            self.photo_path = file_path
            self.photo_button.configure(text="Photo Selected")
    
    def save_progress(self):
        """Save progress record"""
        # Validate weight (required)
        weight_text = self.weight_entry.get().strip()
        if not weight_text:
            messagebox.showerror("Error", "Weight is required")
            return
        
        try:
            weight = float(weight_text)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid weight")
            return
        
        # Get optional values
        body_fat = None
        body_fat_text = self.body_fat_entry.get().strip()
        if body_fat_text:
            try:
                body_fat = float(body_fat_text)
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid body fat percentage")
                return
        
        muscle_mass = None
        muscle_mass_text = self.muscle_mass_entry.get().strip()
        if muscle_mass_text:
            try:
                muscle_mass = float(muscle_mass_text)
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid muscle mass")
                return
        
        # Get measurements
        measurements = {}
        for field_name, entry in self.measurement_entries.items():
            value_text = entry.get().strip()
            if value_text:
                try:
                    measurements[field_name] = float(value_text)
                except ValueError:
                    messagebox.showerror("Error", f"Please enter a valid {field_name} measurement")
                    return
        
        # Get notes
        notes = self.notes_textbox.get("1.0", "end-1c").strip()
        
        # Create progress record
        progress_record = ProgressRecord(
            member_id=self.member_id,
            record_date=self.date_entry.get().strftime('%Y-%m-%d'),
            weight=weight,
            body_fat=body_fat,
            muscle_mass=muscle_mass,
            measurements=json.dumps(measurements) if measurements else None,
            notes=notes,
            photo_path=self.photo_path
        )
        
        try:
            progress_record.save()
            self.result = True
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save progress: {str(e)}")
    
    def cancel(self):
        """Cancel progress recording"""
        self.result = False
        self.dialog.destroy()