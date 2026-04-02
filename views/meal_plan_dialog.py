import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
from models.progress import MealPlan
import json

class MealPlanDialog:
    def __init__(self, parent, member_id, trainer_id=None):
        self.parent = parent
        self.member_id = member_id
        self.trainer_id = trainer_id
        self.result = None
        self.meals = []
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup meal plan creation dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Create Meal Plan")
        self.dialog.geometry("700x800")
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
            text="Create Meal Plan",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Plan name
        name_label = ctk.CTkLabel(main_frame, text="Plan Name")
        name_label.pack(anchor="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Enter meal plan name",
            width=500
        )
        self.name_entry.pack(pady=(0, 15))
        
        # Description
        desc_label = ctk.CTkLabel(main_frame, text="Description")
        desc_label.pack(anchor="w", pady=(0, 5))
        
        self.desc_textbox = ctk.CTkTextbox(
            main_frame,
            height=80,
            width=500
        )
        self.desc_textbox.pack(pady=(0, 15))
        
        # Date range
        date_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        date_frame.pack(fill="x", pady=(0, 15))
        
        start_label = ctk.CTkLabel(date_frame, text="Start Date")
        start_label.pack(side="left", padx=(0, 10))
        
        self.start_date_entry = DateEntry(
            date_frame,
            width=12,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            year=datetime.now().year,
            month=datetime.now().month,
            day=datetime.now().day,
            mindate=datetime.now().date()
        )
        self.start_date_entry.pack(side="left", padx=(0, 30))
        
        end_label = ctk.CTkLabel(date_frame, text="End Date")
        end_label.pack(side="left", padx=(0, 10))
        
        self.end_date_entry = DateEntry(
            date_frame,
            width=12,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            year=datetime.now().year,
            month=datetime.now().month,
            day=(datetime.now() + timedelta(days=30)).day,
            mindate=datetime.now().date()
        )
        self.end_date_entry.pack(side="left")
        
        # Nutrition targets
        nutrition_label = ctk.CTkLabel(
            main_frame,
            text="Daily Nutrition Targets",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        nutrition_label.pack(anchor="w", pady=(20, 10))
        
        nutrition_frame = ctk.CTkFrame(main_frame)
        nutrition_frame.pack(fill="x", pady=(0, 15))
        
        # Nutrition entries
        self.nutrition_entries = {}
        nutrition_targets = [
            ("Calories", "calories", "2000"),
            ("Protein (g)", "protein", "150"),
            ("Carbs (g)", "carbs", "200"),
            ("Fat (g)", "fat", "70")
        ]
        
        for i, (label_text, field_name, default_value) in enumerate(nutrition_targets):
            row = i // 2
            col = i % 2
            
            target_frame = ctk.CTkFrame(nutrition_frame, fg_color="transparent")
            target_frame.grid(row=row, column=col, padx=10, pady=5, sticky="ew")
            
            label = ctk.CTkLabel(target_frame, text=label_text, width=100)
            label.pack(side="left", padx=(10, 5))
            
            entry = ctk.CTkEntry(target_frame, width=100)
            entry.insert(0, default_value)
            entry.pack(side="left", padx=(0, 10))
            
            self.nutrition_entries[field_name] = entry
        
        nutrition_frame.grid_columnconfigure(0, weight=1)
        nutrition_frame.grid_columnconfigure(1, weight=1)
        
        # Meals section
        meals_label = ctk.CTkLabel(
            main_frame,
            text="Meals",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        meals_label.pack(anchor="w", pady=(20, 10))
        
        # Meals list frame
        self.meals_frame = ctk.CTkScrollableFrame(main_frame, height=200)
        self.meals_frame.pack(fill="x", pady=(0, 15))
        
        # Add meal button
        add_meal_button = ctk.CTkButton(
            main_frame,
            text="+ Add Meal",
            command=self.add_meal
        )
        add_meal_button.pack(pady=10)
        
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
            text="Save Meal Plan",
            width=120,
            command=self.save_meal_plan
        )
        save_button.pack(side="right")
        
        # Add default meals
        self.add_default_meals()
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def add_default_meals(self):
        """Add default meal structure"""
        default_meals = [
            {"name": "Breakfast", "time": "08:00", "foods": [], "calories": 0},
            {"name": "Lunch", "time": "12:00", "foods": [], "calories": 0},
            {"name": "Dinner", "time": "18:00", "foods": [], "calories": 0},
            {"name": "Snack", "time": "15:00", "foods": [], "calories": 0}
        ]
        
        for meal in default_meals:
            self.meals.append(meal)
        
        self.refresh_meals_display()
    
    def add_meal(self):
        """Add a new meal"""
        meal_dialog = MealEntryDialog(self.dialog)
        if meal_dialog.result:
            self.meals.append(meal_dialog.meal_data)
            self.refresh_meals_display()
    
    def refresh_meals_display(self):
        """Refresh the meals display"""
        # Clear current display
        for widget in self.meals_frame.winfo_children():
            widget.destroy()
        
        # Display meals
        for i, meal in enumerate(self.meals):
            meal_card = ctk.CTkFrame(self.meals_frame)
            meal_card.pack(fill="x", pady=5, padx=10)
            
            # Meal header
            header_frame = ctk.CTkFrame(meal_card, fg_color="transparent")
            header_frame.pack(fill="x", padx=15, pady=10)
            
            meal_name = ctk.CTkLabel(
                header_frame,
                text=f"{meal['name']} - {meal['time']}",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            meal_name.pack(side="left")
            
            calories_label = ctk.CTkLabel(
                header_frame,
                text=f"{meal['calories']} cal",
                text_color="gray"
            )
            calories_label.pack(side="right", padx=(0, 10))
            
            edit_button = ctk.CTkButton(
                header_frame,
                text="Edit",
                width=60,
                height=25,
                command=lambda idx=i: self.edit_meal(idx)
            )
            edit_button.pack(side="right", padx=(0, 5))
            
            remove_button = ctk.CTkButton(
                header_frame,
                text="Remove",
                width=60,
                height=25,
                fg_color="red",
                command=lambda idx=i: self.remove_meal(idx)
            )
            remove_button.pack(side="right", padx=(0, 5))
            
            # Foods list
            if meal['foods']:
                foods_text = ", ".join([f"{food['name']} ({food['quantity']})" for food in meal['foods']])
                foods_label = ctk.CTkLabel(
                    meal_card,
                    text=foods_text,
                    wraplength=400,
                    justify="left"
                )
                foods_label.pack(anchor="w", padx=15, pady=(0, 10))
    
    def edit_meal(self, index):
        """Edit a meal"""
        if 0 <= index < len(self.meals):
            meal_dialog = MealEntryDialog(self.dialog, self.meals[index])
            if meal_dialog.result:
                self.meals[index] = meal_dialog.meal_data
                self.refresh_meals_display()
    
    def remove_meal(self, index):
        """Remove a meal"""
        if 0 <= index < len(self.meals):
            self.meals.pop(index)
            self.refresh_meals_display()
    
    def save_meal_plan(self):
        """Save the meal plan"""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a meal plan name")
            return
        
        description = self.desc_textbox.get("1.0", "end-1c").strip()
        
        # Get nutrition targets
        try:
            calories_target = int(self.nutrition_entries['calories'].get())
            protein_target = int(self.nutrition_entries['protein'].get())
            carbs_target = int(self.nutrition_entries['carbs'].get())
            fat_target = int(self.nutrition_entries['fat'].get())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid nutrition targets")
            return
        
        # Create meal plan
        meal_plan = MealPlan(
            member_id=self.member_id,
            trainer_id=self.trainer_id,
            name=name,
            description=description,
            meals=self.meals,
            calories_target=calories_target,
            protein_target=protein_target,
            carbs_target=carbs_target,
            fat_target=fat_target,
            start_date=self.start_date_entry.get().strftime('%Y-%m-%d'),
            end_date=self.end_date_entry.get().strftime('%Y-%m-%d')
        )
        
        try:
            meal_plan.save()
            self.result = True
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save meal plan: {str(e)}")
    
    def cancel(self):
        """Cancel meal plan creation"""
        self.result = False
        self.dialog.destroy()


class MealEntryDialog:
    def __init__(self, parent, meal_data=None):
        self.parent = parent
        self.meal_data = meal_data or {"name": "", "time": "12:00", "foods": [], "calories": 0}
        self.result = False
        self.foods = self.meal_data['foods'].copy()
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup meal entry dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Add/Edit Meal")
        self.dialog.geometry("500x600")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main container
        main_frame = ctk.CTkScrollableFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Meal name
        name_label = ctk.CTkLabel(main_frame, text="Meal Name")
        name_label.pack(anchor="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(main_frame, width=400)
        self.name_entry.insert(0, self.meal_data['name'])
        self.name_entry.pack(pady=(0, 15))
        
        # Meal time
        time_label = ctk.CTkLabel(main_frame, text="Meal Time")
        time_label.pack(anchor="w", pady=(0, 5))
        
        self.time_entry = ctk.CTkEntry(main_frame, width=400, placeholder_text="HH:MM")
        self.time_entry.insert(0, self.meal_data['time'])
        self.time_entry.pack(pady=(0, 15))
        
        # Foods section
        foods_label = ctk.CTkLabel(main_frame, text="Foods")
        foods_label.pack(anchor="w", pady=(0, 5))
        
        self.foods_frame = ctk.CTkScrollableFrame(main_frame, height=200)
        self.foods_frame.pack(fill="x", pady=(0, 15))
        
        # Add food button
        add_food_button = ctk.CTkButton(
            main_frame,
            text="+ Add Food",
            command=self.add_food
        )
        add_food_button.pack(pady=10)
        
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
            text="Save Meal",
            width=100,
            command=self.save_meal
        )
        save_button.pack(side="right")
        
        self.refresh_foods_display()
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def add_food(self):
        """Add food to meal"""
        food_dialog = FoodEntryDialog(self.dialog)
        if food_dialog.result:
            self.foods.append(food_dialog.food_data)
            self.refresh_foods_display()
    
    def refresh_foods_display(self):
        """Refresh foods display"""
        # Clear current display
        for widget in self.foods_frame.winfo_children():
            widget.destroy()
        
        total_calories = 0
        
        # Display foods
        for i, food in enumerate(self.foods):
            food_frame = ctk.CTkFrame(self.foods_frame)
            food_frame.pack(fill="x", pady=2, padx=5)
            
            food_label = ctk.CTkLabel(
                food_frame,
                text=f"{food['name']} - {food['quantity']} ({food['calories']} cal)",
                font=ctk.CTkFont(size=12)
            )
            food_label.pack(side="left", padx=10, pady=5)
            
            remove_button = ctk.CTkButton(
                food_frame,
                text="Remove",
                width=60,
                height=25,
                fg_color="red",
                command=lambda idx=i: self.remove_food(idx)
            )
            remove_button.pack(side="right", padx=10, pady=5)
            
            total_calories += food['calories']
        
        # Update meal data calories
        self.meal_data['calories'] = total_calories
    
    def remove_food(self, index):
        """Remove food from meal"""
        if 0 <= index < len(self.foods):
            self.foods.pop(index)
            self.refresh_foods_display()
    
    def save_meal(self):
        """Save meal data"""
        name = self.name_entry.get().strip()
        time = self.time_entry.get().strip()
        
        if not name:
            messagebox.showerror("Error", "Please enter a meal name")
            return
        
        if not time:
            messagebox.showerror("Error", "Please enter a meal time")
            return
        
        self.meal_data = {
            'name': name,
            'time': time,
            'foods': self.foods,
            'calories': sum(food['calories'] for food in self.foods)
        }
        
        self.result = True
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel meal entry"""
        self.result = False
        self.dialog.destroy()


class FoodEntryDialog:
    def __init__(self, parent):
        self.parent = parent
        self.result = False
        self.food_data = {}
        
        self.setup_dialog()
    
    def setup_dialog(self):
        """Setup food entry dialog"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Add Food")
        self.dialog.geometry("400x300")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.center_dialog()
        
        # Main container
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Food name
        name_label = ctk.CTkLabel(main_frame, text="Food Name")
        name_label.pack(anchor="w", padx=20, pady=(20, 5))
        
        self.name_entry = ctk.CTkEntry(main_frame, width=300)
        self.name_entry.pack(padx=20, pady=(0, 15))
        
        # Quantity
        quantity_label = ctk.CTkLabel(main_frame, text="Quantity")
        quantity_label.pack(anchor="w", padx=20, pady=(0, 5))
        
        self.quantity_entry = ctk.CTkEntry(main_frame, width=300, placeholder_text="e.g., 1 cup, 100g, 1 piece")
        self.quantity_entry.pack(padx=20, pady=(0, 15))
        
        # Calories
        calories_label = ctk.CTkLabel(main_frame, text="Calories")
        calories_label.pack(anchor="w", padx=20, pady=(0, 5))
        
        self.calories_entry = ctk.CTkEntry(main_frame, width=300)
        self.calories_entry.pack(padx=20, pady=(0, 20))
        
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
            text="Add Food",
            width=100,
            command=self.add_food
        )
        add_button.pack(side="right")
    
    def center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
        y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def add_food(self):
        """Add food"""
        name = self.name_entry.get().strip()
        quantity = self.quantity_entry.get().strip()
        calories_text = self.calories_entry.get().strip()
        
        if not name or not quantity or not calories_text:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        try:
            calories = int(calories_text)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number of calories")
            return
        
        self.food_data = {
            'name': name,
            'quantity': quantity,
            'calories': calories
        }
        
        self.result = True
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel food entry"""
        self.result = False
        self.dialog.destroy()