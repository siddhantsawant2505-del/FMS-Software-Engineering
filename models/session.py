from datetime import datetime
from config.database import DatabaseManager

class Session:
    def __init__(self, session_id=None, member_id=None, trainer_id=None, 
                 session_date=None, duration=None, session_type=None, 
                 status='scheduled', price=None, notes=None, created_at=None):
        self.id = session_id
        self.member_id = member_id
        self.trainer_id = trainer_id
        self.session_date = session_date
        self.duration = duration  
        self.session_type = session_type
        self.status = status  
        self.price = price
        self.notes = notes
        self.created_at = created_at
        self.db = DatabaseManager()
    
    def save(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        if self.id:
            cursor.execute('''
                UPDATE sessions 
                SET member_id=?, trainer_id=?, session_date=?, duration=?, 
                    session_type=?, status=?, price=?, notes=?
                WHERE id=?
            ''', (self.member_id, self.trainer_id, self.session_date, self.duration,
                  self.session_type, self.status, self.price, self.notes, self.id))
        else:
            self.created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute('''
                INSERT INTO sessions (member_id, trainer_id, session_date, duration, 
                                      session_type, status, price, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.member_id, self.trainer_id, self.session_date, self.duration,
                  self.session_type, self.status, self.price, self.notes, self.created_at))
            self.id = cursor.lastrowid
        conn.commit()
        return self.id
    
    @classmethod
    def get_by_id(cls, session_id):
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        if row:
            return cls(
                session_id=row['id'],
                member_id=row['member_id'],
                trainer_id=row['trainer_id'],
                session_date=row['session_date'],
                duration=row['duration'],
                session_type=row['session_type'],
                status=row['status'],
                price=row['price'],
                notes=row['notes'],
                created_at=row['created_at']
            )
        return None

    @classmethod
    def get_by_member_id(cls, member_id):
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM sessions 
            WHERE member_id = ? 
            ORDER BY session_date DESC
        ''', (member_id,))
        rows = cursor.fetchall()
        sessions = []
        for row in rows:
            sessions.append(cls(
                session_id=row['id'],
                member_id=row['member_id'],
                trainer_id=row['trainer_id'],
                session_date=row['session_date'],
                duration=row['duration'],
                session_type=row['session_type'],
                status=row['status'],
                price=row['price'],
                notes=row['notes'],
                created_at=row['created_at']
            ))
        return sessions

    @classmethod
    def get_by_trainer_id(cls, trainer_id):
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM sessions 
            WHERE trainer_id = ? 
            ORDER BY session_date DESC
        ''', (trainer_id,))
        rows = cursor.fetchall()
        sessions = []
        for row in rows:
            sessions.append(cls(
                session_id=row['id'],
                member_id=row['member_id'],
                trainer_id=row['trainer_id'],
                session_date=row['session_date'],
                duration=row['duration'],
                session_type=row['session_type'],
                status=row['status'],
                price=row['price'],
                notes=row['notes'],
                created_at=row['created_at']
            ))
        return sessions

    @classmethod
    def get_upcoming_sessions(cls, user_id, user_type):
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        if user_type == 'member':
            cursor.execute('''
                SELECT * FROM sessions 
                WHERE member_id = ? AND session_date > datetime('now') AND status = 'scheduled'
                ORDER BY session_date ASC
            ''', (user_id,))
        elif user_type == 'trainer':
            cursor.execute('''
                SELECT * FROM sessions 
                WHERE trainer_id = ? AND session_date > datetime('now') AND status = 'scheduled'
                ORDER BY session_date ASC
            ''', (user_id,))
        else:
            return []
        rows = cursor.fetchall()
        sessions = []
        for row in rows:
            sessions.append(cls(
                session_id=row['id'],
                member_id=row['member_id'],
                trainer_id=row['trainer_id'],
                session_date=row['session_date'],
                duration=row['duration'],
                session_type=row['session_type'],
                status=row['status'],
                price=row['price'],
                notes=row['notes'],
                created_at=row['created_at']
            ))
        return sessions
    
    def cancel(self):
        self.status = 'cancelled'
        self.save()
    
    def complete(self):
        self.status = 'completed'
        self.save()
