import pytest
import sys, os
import uuid
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.database import DatabaseManager
from config.database import DatabaseManager
from controllers.auth_controller import AuthController

@pytest.fixture
def db():
    """Initialize and return a fresh database connection."""
    db = DatabaseManager()
    db.initialize_database()
    return db

def test_database_connection(db):
    """Verify that the database initializes successfully."""
    assert db is not None

def test_add_user(db):
    """Check if a user can be added and retrieved."""
    username = f"test_user_{uuid.uuid4().hex[:6]}"
    db.add_user(username, "password123", "member")
    user = db.get_user(username)
    assert user is not None
    assert user['username'] == username

def test_authentication(db):
    """Test authentication using the AuthController."""
    auth = AuthController(db)

    user_data = {
        "username": "tester",
        "email": "tester@test.com",
        "password": "pass123",
        "user_type": "member",
        "first_name": "Test",
        "last_name": "User",
    }

    auth.register_user(user_data)
    result = auth.authenticate_user("tester", "pass123")
    assert result is not None
    assert result['username'] == "tester"

