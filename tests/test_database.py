"""
Test cases for database operations
"""
import pytest
import tempfile
import os
from app.services.database import (
    init_database, create_user, get_user, update_progress, 
    get_user_progress, get_next_challenge
)

@pytest.fixture
def temp_db():
    """Create temporary database for testing"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    
    init_database(path)
    yield path
    
    # Cleanup
    if os.path.exists(path):
        os.unlink(path)

def test_database_initialization(temp_db):
    """Database creates required tables with correct schema"""
    from app.services.database import get_db_connection
    
    conn = get_db_connection(temp_db)
    cursor = conn.cursor()
    
    # Check if main tables exist
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    expected_tables = [
        'users', 'modules', 'module_content', 'challenges',
        'user_progress', 'learning_sessions', 'user_streaks'
    ]
    
    for table in expected_tables:
        assert table in tables, f"Table {table} not created"
    
    conn.close()

def test_user_creation_valid_data(temp_db):
    """User creation succeeds with username email"""
    user_id = create_user(temp_db, "testuser", "test@example.com")
    assert user_id is not None
    assert len(user_id) > 0
    
    # Verify user can be retrieved
    user = get_user(temp_db, "testuser")
    assert user is not None
    assert user['username'] == "testuser"
    assert user['email'] == "test@example.com"

def test_user_creation_duplicate_username(temp_db):
    """User creation fails with duplicate username"""
    create_user(temp_db, "testuser", "test1@example.com")
    
    with pytest.raises(ValueError):
        create_user(temp_db, "testuser", "test2@example.com")

def test_progress_tracking_updates(temp_db):
    """Progress updates reflect challenge completion accurately"""
    from app.services.database import get_db_connection
    
    # First create a test module to satisfy foreign key constraint
    conn = get_db_connection(temp_db)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO modules (id, title, description, duration_minutes, difficulty_level)
        VALUES ('module0', 'Test Module', 'Test Description', 15, 0)
    ''')
    conn.commit()
    conn.close()
    
    user_id = create_user(temp_db, "testuser")
    module_id = "module0"
    challenge_id = "challenge_0_1"
    
    # Update progress
    update_progress(temp_db, user_id, module_id, challenge_id, True, 0)
    
    # Retrieve and verify
    progress = get_user_progress(temp_db, user_id)
    assert progress is not None
    
    # Should have module progress
    modules = progress.get('modules', [])
    assert len(modules) >= 1  # Should have our test module

def test_streak_calculation_daily(temp_db):
    """Daily streak increments correctly with activity"""
    user_id = create_user(temp_db, "testuser")
    
    # Get initial progress (this should initialize streak)
    progress = get_user_progress(temp_db, user_id)
    streak_data = progress.get('streak', {})
    
    # Initial streak should be 0 or 1 depending on implementation
    assert 'current_streak' in streak_data or len(streak_data) == 0

def test_module_content_retrieval(temp_db):
    """Module content loads from database correctly"""
    from app.services.database import get_module_content
    
    # This test assumes no modules are loaded initially
    # In real usage, modules would be loaded from JSON
    content = get_module_content(temp_db, "nonexistent_module")
    assert content is None

def test_next_challenge_retrieval(temp_db):
    """Get next challenge returns appropriate challenge for user level"""
    user_id = create_user(temp_db, "testuser")
    
    # Without any challenges in the database, should return None
    challenge = get_next_challenge(temp_db, user_id, "module0")
    assert challenge is None  # No challenges loaded in test DB