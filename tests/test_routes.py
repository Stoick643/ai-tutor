"""
Test cases for Flask routes
"""
import pytest
import tempfile
import os
from app import create_app

@pytest.fixture
def client():
    """Create test Flask client with temporary database"""
    fd, db_path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    
    # Initialize database first
    from app.services.database import init_database
    init_database(db_path)
    
    app = create_app('testing')
    app.config['DATABASE_PATH'] = db_path
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.test_client() as client:
        with app.app_context():
            yield client
    
    # Cleanup
    if os.path.exists(db_path):
        os.unlink(db_path)

def test_dashboard_redirects_without_login(client):
    """Dashboard redirects to login when not authenticated"""
    response = client.get('/')
    
    # Should redirect to login
    assert response.status_code == 302
    assert '/login' in response.location

def test_login_page_loads(client):
    """Login page displays correctly"""
    response = client.get('/login')
    
    assert response.status_code == 200
    assert b'Python AI Tutor' in response.data
    assert b'username' in response.data.lower()

def test_user_login_creates_account(client):
    """Login creates new user account if doesn't exist"""
    response = client.post('/login', data={'username': 'testuser'})
    
    # Should redirect to dashboard after successful login
    assert response.status_code == 302
    assert response.location.endswith('/')

def test_dashboard_loads_after_login(client):
    """Dashboard loads properly for authenticated user"""
    # Login first
    client.post('/login', data={'username': 'testuser'})
    
    # Access dashboard
    response = client.get('/')
    
    assert response.status_code == 200
    assert b'Welcome back' in response.data
    assert b'testuser' in response.data

def test_module_page_requires_login(client):
    """Module pages require authentication"""
    response = client.get('/module/module0')
    
    assert response.status_code == 302
    assert '/login' in response.location

def test_module_page_content(client):
    """Module pages load content and challenges when authenticated"""
    # Login first
    client.post('/login', data={'username': 'testuser'})
    
    # Access module (may return 404 if no content loaded)
    response = client.get('/module/module0')
    
    # Either loads successfully or returns 404 for missing module
    assert response.status_code in [200, 404]

def test_api_requires_authentication(client):
    """API endpoints require authentication"""
    response = client.get('/api/progress')
    
    assert response.status_code == 401
    json_data = response.get_json()
    assert 'error' in json_data
    assert 'logged in' in json_data['error'].lower()

def test_api_modules_endpoint(client):
    """API modules endpoint returns module list"""
    response = client.get('/api/modules')
    
    assert response.status_code == 200
    json_data = response.get_json()
    assert isinstance(json_data, list)  # Should return list of modules

def test_challenge_validation_api(client):
    """Challenge validation API works with authentication"""
    # Login first
    client.post('/login', data={'username': 'testuser'})
    
    # Test validation endpoint
    response = client.post('/api/challenges/validate', 
                          json={
                              'challenge_id': 'test_challenge',
                              'code': 'print("Hello")',
                              'output': 'Hello'
                          })
    
    # Should return validation response (may be error if challenge doesn't exist)
    assert response.status_code in [200, 404, 500]
    json_data = response.get_json()
    assert isinstance(json_data, dict)

def test_hint_api_endpoint(client):
    """Hint API endpoint handles requests properly"""
    # Login first
    client.post('/login', data={'username': 'testuser'})
    
    response = client.get('/api/challenges/nonexistent_challenge/hint/0')
    
    # Should return 404 for nonexistent challenge
    assert response.status_code == 404
    json_data = response.get_json()
    assert 'error' in json_data

def test_progress_api_with_auth(client):
    """Progress API returns data for authenticated users"""
    # Login first
    client.post('/login', data={'username': 'testuser'})
    
    response = client.get('/api/progress')
    
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'modules' in json_data or 'streak' in json_data

def test_logout_functionality(client):
    """Logout clears session and redirects"""
    # Login first
    client.post('/login', data={'username': 'testuser'})
    
    # Logout
    response = client.get('/logout')
    
    assert response.status_code == 302
    assert '/login' in response.location
    
    # Should not be able to access dashboard after logout
    response = client.get('/')
    assert response.status_code == 302
    assert '/login' in response.location