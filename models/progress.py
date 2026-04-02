from datetime import datetime
from config.database import DatabaseManager

class ProgressRecord:
    def __init__(self, record_id=None, member_id=None, record_date=None,notes=None, photo_path=None, created_at=None,weight=None,  muscle_mass=None):
       self.weight = weight
       self.muscle_mass = muscle_mass
       self.db = DatabaseManager()

    def save(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
                
        if self.id:
            # Update existing record
            cursor.execute('''
                UPDATE progress_records 
                SET member_id=?, record_date=?, weight=?, body_fat=?, muscle_mass=?, 
                    measurements=?, notes=?, photo_path=?
                WHERE id=?
            ''', (self.member_id, self.record_date, self.weight, self.body_fat,
                  self.muscle_mass, self.measurements, self.notes, self.photo_path, self.id))
        else:
            # Insert new record
            cursor.execute('''
                INSERT INTO progress_records (member_id, record_date, weight, body_fat, 
                                            muscle_mass, measurements, notes, photo_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.member_id, self.record_date, self.weight, self.body_fat,
                  self.muscle_mass, self.measurements, self.notes, self.photo_path))
            self.id = cursor.lastrowid
        
        conn.commit()
        return self.id
    
    @classmethod
    def get_by_member_id(cls, member_id):
        """Get all progress records for a member"""
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM progress_records 
            WHERE member_id = ? 
            ORDER BY record_date DESC
        ''', (member_id,))
        rows = cursor.fetchall()
        
        records = []
        for row in rows:
            records.append(cls(
                record_id=row['id'],
                member_id=row['member_id'],
                record_date=row['record_date'],
                weight=row['weight'],
                body_fat=row['body_fat'],
                muscle_mass=row['muscle_mass'],
                measurements=row['measurements'],
                notes=row['notes'],
                photo_path=row['photo_path'],
                created_at=row['created_at'] if 'created_at' in row.keys() else None
            ))
        
        return records
    
    @classmethod
    def get_latest_by_member_id(cls, member_id):
        """Get latest progress record for a member"""
        records = cls.get_by_member_id(member_id)
        return records[0] if records else None

class MealPlan:
    def __init__(self, plan_id=None, member_id=None, trainer_id=None, name=None,
                 description=None, meals=None, calories_target=None, 
                 protein_target=None, carbs_target=None, fat_target=None,
                 start_date=None, end_date=None, is_active=True, created_at=None):
        self.id = plan_id
        self.member_id = member_id
        self.trainer_id = trainer_id
        self.name = name
        self.description = description
        self.meals = meals or []  # JSON formatted
        self.calories_target = calories_target
        self.protein_target = protein_target
        self.carbs_target = carbs_target
        self.fat_target = fat_target
        self.start_date = start_date
        self.end_date = end_date
        self.is_active = is_active
        self.created_at = created_at
        self.db = DatabaseManager()
    
    def save(self):
        """Save meal plan to database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        import json
        meals_json = json.dumps(self.meals)
        
        if self.id:
            # Update existing plan
            cursor.execute('''
                UPDATE meal_plans 
                SET member_id=?, trainer_id=?, name=?, description=?, meals=?,
                    calories_target=?, protein_target=?, carbs_target=?, fat_target=?,
                    start_date=?, end_date=?, is_active=?
                WHERE id=?
            ''', (self.member_id, self.trainer_id, self.name, self.description, meals_json,
                  self.calories_target, self.protein_target, self.carbs_target, self.fat_target,
                  self.start_date, self.end_date, self.is_active, self.id))
        else:
            # Insert new plan
            cursor.execute('''
                INSERT INTO meal_plans (member_id, trainer_id, name, description, meals,
                                      calories_target, protein_target, carbs_target, fat_target,
                                      start_date, end_date, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.member_id, self.trainer_id, self.name, self.description, meals_json,
                  self.calories_target, self.protein_target, self.carbs_target, self.fat_target,
                  self.start_date, self.end_date, self.is_active))
            self.id = cursor.lastrowid
        
        conn.commit()
        return self.id
    
    @classmethod
    def get_by_member_id(cls, member_id):
        """Get all meal plans for a member"""
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM meal_plans 
            WHERE member_id = ? AND is_active = 1 
            ORDER BY created_at DESC
        ''', (member_id,))
        rows = cursor.fetchall()
        
        plans = []
        for row in rows:
            import json
            meals = json.loads(row['meals']) if row['meals'] else []
            plans.append(cls(
                plan_id=row['id'],
                member_id=row['member_id'],
                trainer_id=row['trainer_id'],
                name=row['name'],
                description=row['description'],
                meals=meals,
                calories_target=row['calories_target'],
                protein_target=row['protein_target'],
                carbs_target=row['carbs_target'],
                fat_target=row['fat_target'],
                start_date=row['start_date'],
                end_date=row['end_date'],
                is_active=row['is_active'],
                created_at=row['created_at']
            ))
        
        return plans

class Payment:
    def __init__(self, payment_id=None, payer_id=None, payee_id=None, session_id=None,
                 amount=None, payment_method=None, status='pending', 
                 transaction_id=None, payment_date=None, created_at=None):
        self.id = payment_id
        self.payer_id = payer_id  # Member paying
        self.payee_id = payee_id  # Trainer receiving
        self.session_id = session_id
        self.amount = amount
        self.payment_method = payment_method  # 'credit_card', 'cash', 'bank_transfer'
        self.status = status  # 'pending', 'completed', 'failed', 'refunded'
        self.transaction_id = transaction_id
        self.payment_date = payment_date
        self.created_at = created_at
        self.db = DatabaseManager()
    
    def save(self):
        """Save payment to database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            # Update existing payment
            cursor.execute('''
                UPDATE payments 
                SET payer_id=?, payee_id=?, session_id=?, amount=?, payment_method=?,
                    status=?, transaction_id=?, payment_date=?
                WHERE id=?
            ''', (self.payer_id, self.payee_id, self.session_id, self.amount, self.payment_method,
                  self.status, self.transaction_id, self.payment_date, self.id))
        else:
            # Insert new payment
            cursor.execute('''
                INSERT INTO payments (payer_id, payee_id, session_id, amount, payment_method,
                                    status, transaction_id, payment_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.payer_id, self.payee_id, self.session_id, self.amount, self.payment_method,
                  self.status, self.transaction_id, self.payment_date))
            self.id = cursor.lastrowid
        
        conn.commit()
        return self.id
    
    @classmethod
    def get_by_member_id(cls, member_id):
        """Get all payments for a member"""
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM payments 
            WHERE payer_id = ? 
            ORDER BY created_at DESC
        ''', (member_id,))
        rows = cursor.fetchall()
        
        payments = []
        for row in rows:
            payments.append(cls(
                payment_id=row['id'],
                payer_id=row['payer_id'],
                payee_id=row['payee_id'],
                session_id=row['session_id'],
                amount=row['amount'],
                payment_method=row['payment_method'],
                status=row['status'],
                transaction_id=row['transaction_id'],
                payment_date=row['payment_date'],
                created_at=row['created_at']
            ))
        
        return payments
    
    @classmethod
    def get_by_trainer_id(cls, trainer_id):
        """Get all payments for a trainer"""
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM payments 
            WHERE payee_id = ? 
            ORDER BY created_at DESC
        ''', (trainer_id,))
        rows = cursor.fetchall()
        
        payments = []
        for row in rows:
            payments.append(cls(
                payment_id=row['id'],
                payer_id=row['payer_id'],
                payee_id=row['payee_id'],
                session_id=row['session_id'],
                amount=row['amount'],
                payment_method=row['payment_method'],
                status=row['status'],
                transaction_id=row['transaction_id'],
                payment_date=row['payment_date'],
                created_at=row['created_at']
            ))
        
        return payments