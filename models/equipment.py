from datetime import datetime
from config.database import DatabaseManager

class Equipment:
    def __init__(self, equipment_id=None, name=None, category=None, description=None,
                 quantity=1, status='available', maintenance_date=None, 
                 purchase_date=None, cost=None, is_active=True):
        self.id = equipment_id
        self.name = name
        self.category = category
        self.description = description
        self.quantity = quantity
        self.status = status  # 'available', 'in_use', 'maintenance', 'out_of_order'
        self.maintenance_date = maintenance_date
        self.purchase_date = purchase_date
        self.cost = cost
        self.is_active = is_active
        self.db = DatabaseManager()
    
    def save(self):
        """Save equipment to database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            # Update existing equipment
            cursor.execute('''
                UPDATE equipment 
                SET name=?, category=?, description=?, quantity=?, status=?,
                    maintenance_date=?, purchase_date=?, cost=?, is_active=?
                WHERE id=?
            ''', (self.name, self.category, self.description, self.quantity, self.status,
                  self.maintenance_date, self.purchase_date, self.cost, self.is_active, self.id))
        else:
            # Insert new equipment
            cursor.execute('''
                INSERT INTO equipment (name, category, description, quantity, status,
                                     maintenance_date, purchase_date, cost, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.name, self.category, self.description, self.quantity, self.status,
                  self.maintenance_date, self.purchase_date, self.cost, self.is_active))
            self.id = cursor.lastrowid
        
        conn.commit()
        return self.id
    
    @classmethod
    def get_all(cls):
        """Get all equipment"""
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM equipment WHERE is_active = 1 ORDER BY name")
        rows = cursor.fetchall()
        
        equipment_list = []
        for row in rows:
            equipment_list.append(cls(
                equipment_id=row['id'],
                name=row['name'],
                category=row['category'],
                description=row['description'],
                quantity=row['quantity'],
                status=row['status'],
                maintenance_date=row['maintenance_date'],
                purchase_date=row['purchase_date'],
                cost=row['cost'],
                is_active=row['is_active']
            ))
        
        return equipment_list
    
    @classmethod
    def get_by_status(cls, status):
        """Get equipment by status"""
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM equipment WHERE status = ? AND is_active = 1 ORDER BY name", (status,))
        rows = cursor.fetchall()
        
        equipment_list = []
        for row in rows:
            equipment_list.append(cls(
                equipment_id=row['id'],
                name=row['name'],
                category=row['category'],
                description=row['description'],
                quantity=row['quantity'],
                status=row['status'],
                maintenance_date=row['maintenance_date'],
                purchase_date=row['purchase_date'],
                cost=row['cost'],
                is_active=row['is_active']
            ))
        
        return equipment_list
    
    def delete(self):
        """Soft delete equipment"""
        self.is_active = False
        self.save()

class MembershipPlan:
    def __init__(self, plan_id=None, name=None, description=None, price=None,
                 duration_months=None, features=None, is_active=True, created_at=None):
        self.id = plan_id
        self.name = name
        self.description = description
        self.price = price
        self.duration_months = duration_months
        self.features = features or []  # JSON formatted
        self.is_active = is_active
        self.created_at = created_at
        self.db = DatabaseManager()
    
    def save(self):
        """Save membership plan to database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        import json
        features_json = json.dumps(self.features)
        
        if self.id:
            # Update existing plan
            cursor.execute('''
                UPDATE membership_plans 
                SET name=?, description=?, price=?, duration_months=?, features=?, is_active=?
                WHERE id=?
            ''', (self.name, self.description, self.price, self.duration_months,
                  features_json, self.is_active, self.id))
        else:
            # Insert new plan
            cursor.execute('''
                INSERT INTO membership_plans (name, description, price, duration_months, features, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (self.name, self.description, self.price, self.duration_months,
                  features_json, self.is_active))
            self.id = cursor.lastrowid
        
        conn.commit()
        return self.id
    
    @classmethod
    def get_all_active(cls):
        """Get all active membership plans"""
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM membership_plans WHERE is_active = 1 ORDER BY price")
        rows = cursor.fetchall()
        
        plans = []
        for row in rows:
            import json
            features = json.loads(row['features']) if row['features'] else []
            plans.append(cls(
                plan_id=row['id'],
                name=row['name'],
                description=row['description'],
                price=row['price'],
                duration_months=row['duration_months'],
                features=features,
                is_active=row['is_active'],
                created_at=row['created_at']
            ))
        
        return plans