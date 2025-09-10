"""
Python AI Tutor v2 - Learning Routes
"""
from flask import Blueprint, render_template, session, redirect, url_for, request, current_app
from app.services.content import get_available_modules, load_module_content
from app.services.database import get_user_progress, get_next_challenge, create_user, get_user

bp = Blueprint('learning', __name__)

@bp.route('/')
def dashboard():
    """Main dashboard showing available modules"""
    # Simple session-based user management for now
    if 'user_id' not in session:
        return redirect(url_for('learning.login'))
    
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    # Get available modules
    modules = get_available_modules(db_path)
    
    # Get user progress for each module
    progress_data = get_user_progress(db_path, user_id)
    
    # Create a lookup for module progress
    module_progress = {}
    for module_progress_item in progress_data.get('modules', []):
        module_progress[module_progress_item['module_id']] = module_progress_item
    
    # Add progress information to modules
    for module in modules:
        progress = module_progress.get(module['id'], {})
        module['progress'] = progress
        module['completed_levels'] = len(progress.get('completed_levels', []))
        module['total_levels'] = 4  # As per specification
        module['progress_percentage'] = (module['completed_levels'] / module['total_levels']) * 100
        
        # Determine if module is available (prerequisites met)
        module['available'] = True  # For now, all modules are available
        if module.get('prerequisites'):
            for prereq in module['prerequisites']:
                prereq_progress = module_progress.get(prereq, {})
                if len(prereq_progress.get('completed_levels', [])) < 4:
                    module['available'] = False
                    break
    
    return render_template('dashboard.html', 
                         modules=modules, 
                         streak_data=progress_data.get('streak', {}))

@bp.route('/module/<module_id>')
@bp.route('/module/<module_id>/level/<int:level>')
def module_view(module_id, level=None):
    """View a specific module and level"""
    if 'user_id' not in session:
        return redirect(url_for('learning.login'))
    
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    # Load module content
    module_data = load_module_content(db_path, module_id, level)
    if not module_data:
        return render_template('error.html', message="Module not found"), 404
    
    # Get user progress
    progress_data = get_user_progress(db_path, user_id)
    user_progress = None
    for module_progress in progress_data.get('modules', []):
        if module_progress['module_id'] == module_id:
            user_progress = module_progress
            break
    
    # If no specific level requested, determine current level
    if level is None:
        if user_progress:
            level = user_progress.get('current_level', 0)
        else:
            level = 0
    
    # Get content and challenges for this level
    level_content = None
    level_challenges = []
    
    for content in module_data.get('content', []):
        if content['level'] == level:
            level_content = content
            break
    
    for challenge in module_data.get('challenges', []):
        if challenge['level'] == level:
            level_challenges.append(challenge)
    
    # Sort challenges by sequence order
    level_challenges.sort(key=lambda x: x['sequence_order'])
    
    # Get next challenge for user
    next_challenge = get_next_challenge(db_path, user_id, module_id)
    
    return render_template('module.html',
                         module=module_data,
                         level=level,
                         level_content=level_content,
                         challenges=level_challenges,
                         next_challenge=next_challenge,
                         user_progress=user_progress)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Simple login system"""
    if request.method == 'POST':
        username = request.form.get('username')
        if not username:
            return render_template('login.html', error="Please enter a username")
        
        db_path = current_app.config['DATABASE_PATH']
        
        # Get or create user
        user = get_user(db_path, username)
        if not user:
            try:
                user_id = create_user(db_path, username)
                session['user_id'] = user_id
                session['username'] = username
                return redirect(url_for('learning.dashboard'))
            except ValueError as e:
                return render_template('login.html', error=str(e))
        else:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('learning.dashboard'))
    
    return render_template('login.html')

@bp.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('learning.login'))