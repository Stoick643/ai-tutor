"""
Python AI Tutor v2 - Progress Tracking Routes  
"""
from flask import Blueprint, render_template, session, redirect, url_for, current_app, jsonify
from app.services.database import get_user_progress, update_progress

bp = Blueprint('progress', __name__, url_prefix='/progress')

@bp.route('/')
def overview():
    """Show user's overall progress"""
    if 'user_id' not in session:
        return redirect(url_for('learning.login'))
    
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    progress_data = get_user_progress(db_path, user_id)
    
    # Calculate overall statistics
    total_modules = len(progress_data.get('modules', []))
    completed_modules = sum(1 for m in progress_data.get('modules', []) 
                          if len(m.get('completed_levels', [])) >= 4)
    
    total_challenges = 0
    completed_challenges = 0
    
    for module in progress_data.get('modules', []):
        challenge_completions = module.get('challenge_completions', {})
        total_challenges += len(challenge_completions) if challenge_completions else 0
        completed_challenges += sum(1 for c in challenge_completions.values() 
                                  if c.get('completed', False))
    
    statistics = {
        'total_modules': total_modules,
        'completed_modules': completed_modules,
        'total_challenges': total_challenges,
        'completed_challenges': completed_challenges,
        'completion_rate': (completed_challenges / total_challenges * 100) if total_challenges > 0 else 0
    }
    
    return render_template('progress.html',
                         progress_data=progress_data,
                         statistics=statistics)

@bp.route('/streak')
def streak_details():
    """Show detailed streak information"""
    if 'user_id' not in session:
        return redirect(url_for('learning.login'))
    
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    progress_data = get_user_progress(db_path, user_id)
    streak_data = progress_data.get('streak', {})
    
    return render_template('streak.html', streak_data=streak_data)

@bp.route('/api/update', methods=['POST'])
def api_update_progress():
    """API endpoint to update progress"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    from flask import request
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    module_id = data.get('module_id')
    challenge_id = data.get('challenge_id')
    completed = data.get('completed', False)
    level = data.get('level')
    
    if not module_id:
        return jsonify({'error': 'Module ID required'}), 400
    
    try:
        update_progress(db_path, user_id, module_id, challenge_id, completed, level)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500