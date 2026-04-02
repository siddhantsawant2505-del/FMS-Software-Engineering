from datetime import datetime
from config.database import DatabaseManager

class SessionRequest:
    def __init__(self, request_id=None, requester_id=None, target_id=None, 
                 request_type=None, session_type=None, preferred_date=None, 
                 preferred_time=None, duration=None, message=None, 
                 status='pending', created_at=None, responded_at=None):
        self.id = request_id
        self.requester_id = requester_id  
        self.target_id = target_id        
        self.request_type = request_type  
        self.session_type = session_type
        self.preferred_date = preferred_date
        self.preferred_time = preferred_time
        self.duration = duration
        self.message = message
        self.status = status  
        self.created_at = created_at
        self.responded_at = responded_at
        self.db = DatabaseManager()
    
    def save(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        if self.id:
            cursor.execute('''
                UPDATE session_requests 
                SET requester_id=?, target_id=?, request_type=?, session_type=?, 
                    preferred_date=?, preferred_time=?, duration=?, message=?, 
                    status=?, responded_at=?
                WHERE id=?
            ''', (self.requester_id, self.target_id, self.request_type, self.session_type,
                  self.preferred_date, self.preferred_time, self.duration, self.message,
                  self.status, self.responded_at, self.id))
        else:
            self.created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute('''
                INSERT INTO session_requests (requester_id, target_id, request_type, 
                                             session_type, preferred_date, preferred_time, 
                                             duration, message, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.requester_id, self.target_id, self.request_type, self.session_type,
                  self.preferred_date, self.preferred_time, self.duration, self.message, self.status, self.created_at))
            self.id = cursor.lastrowid
        conn.commit()
        return self.id

    @classmethod
    def get_by_id(cls, request_id):
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM session_requests WHERE id = ?", (request_id,))
        row = cursor.fetchone()
        if row:
            return cls(
                request_id=row['id'],
                requester_id=row['requester_id'],
                target_id=row['target_id'],
                request_type=row['request_type'],
                session_type=row['session_type'],
                preferred_date=row['preferred_date'],
                preferred_time=row['preferred_time'],
                duration=row['duration'],
                message=row['message'],
                status=row['status'],
                created_at=row['created_at'],
                responded_at=row['responded_at']
            )
        return None

    @classmethod
    def get_requests_for_user(cls, user_id, request_type=None, status=None):
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        query = '''
            SELECT * FROM session_requests 
            WHERE (requester_id = ? OR target_id = ?)
        '''
        params = [user_id, user_id]
        if request_type:
            query += ' AND request_type = ?'
            params.append(request_type)
        if status:
            query += ' AND status = ?'
            params.append(status)
        query += ' ORDER BY created_at DESC'
        cursor.execute(query, params)
        rows = cursor.fetchall()
        requests = []
        for row in rows:
            requests.append(cls(
                request_id=row['id'],
                requester_id=row['requester_id'],
                target_id=row['target_id'],
                request_type=row['request_type'],
                session_type=row['session_type'],
                preferred_date=row['preferred_date'],
                preferred_time=row['preferred_time'],
                duration=row['duration'],
                message=row['message'],
                status=row['status'],
                created_at=row['created_at'],
                responded_at=row['responded_at']
            ))
        return requests

    @classmethod
    def get_pending_requests_for_target(cls, target_id):
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM session_requests 
            WHERE target_id = ? AND status = 'pending'
            ORDER BY created_at DESC
        ''', (target_id,))
        rows = cursor.fetchall()
        requests = []
        for row in rows:
            requests.append(cls(
                request_id=row['id'],
                requester_id=row['requester_id'],
                target_id=row['target_id'],
                request_type=row['request_type'],
                session_type=row['session_type'],
                preferred_date=row['preferred_date'],
                preferred_time=row['preferred_time'],
                duration=row['duration'],
                message=row['message'],
                status=row['status'],
                created_at=row['created_at'],
                responded_at=row['responded_at']
            ))
        return requests

    def accept(self, response_message=None):
        self.status = 'accepted'
        self.responded_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.save()
        from models.notification import Notification
        from models.user import User
        target_user = User.get_by_id(self.target_id)
        requester_user = User.get_by_id(self.requester_id)
        if target_user and requester_user:
            if self.request_type == 'client_to_trainer':
                message = f"Great news! {target_user.full_name} has accepted your session request for {self.session_type}."
            else:
                message = f"{target_user.full_name} has accepted your training offer for {self.session_type}."
            if response_message:
                message += f" Message: {response_message}"
            Notification.create_notification(
                self.requester_id,
                "Session Request Accepted",
                message,
                "success"
            )

    def decline(self, response_message=None):
        self.status = 'declined'
        self.responded_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.save()
        from models.notification import Notification
        from models.user import User
        target_user = User.get_by_id(self.target_id)
        requester_user = User.get_by_id(self.requester_id)
        if target_user and requester_user:
            if self.request_type == 'client_to_trainer':
                message = f"{target_user.full_name} has declined your session request for {self.session_type}."
            else:
                message = f"{target_user.full_name} has declined your training offer for {self.session_type}."
            if response_message:
                message += f" Message: {response_message}"
            Notification.create_notification(
                self.requester_id,
                "Session Request Declined",
                message,
                "info"
            )

    def cancel(self):
        self.status = 'cancelled'
        self.save()
