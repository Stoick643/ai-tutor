"""
Python AI Tutor v2 - API Routes
"""
from flask import Blueprint, jsonify, request, session, current_app
from app.services.database import get_user_progress, update_progress, get_module_content, get_next_challenge
from app.services.content import get_available_modules
import json
import random

bp = Blueprint('api', __name__)

@bp.route('/modules')
def api_modules():
    """Get all available modules"""
    db_path = current_app.config['DATABASE_PATH']
    modules = get_available_modules(db_path)
    return jsonify(modules)

@bp.route('/modules/<module_id>')
def api_module_details(module_id):
    """Get module details"""
    db_path = current_app.config['DATABASE_PATH']
    module_data = get_module_content(db_path, module_id)
    
    if not module_data:
        return jsonify({'error': 'Module not found'}), 404
    
    return jsonify(module_data)

@bp.route('/modules/<module_id>/level/<int:level>')
def api_module_level(module_id, level):
    """Get specific level content"""
    db_path = current_app.config['DATABASE_PATH']
    module_data = get_module_content(db_path, module_id, level)
    
    if not module_data:
        return jsonify({'error': 'Module or level not found'}), 404
    
    return jsonify(module_data)

@bp.route('/challenges/<challenge_id>/hint/<int:hint_number>')
def api_get_hint(challenge_id, hint_number):
    """Get a specific hint for a challenge"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    db_path = current_app.config['DATABASE_PATH']
    
    # Get challenge from database
    from app.services.database import get_db_connection
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT hints FROM challenges WHERE id = ?", (challenge_id,))
        result = cursor.fetchone()
        
        if not result:
            return jsonify({'error': 'Challenge not found'}), 404
        
        hints = json.loads(result['hints'])
        
        if hint_number < 0 or hint_number >= len(hints):
            return jsonify({'error': 'Hint not found'}), 404
        
        # Return hint with encouragement
        encouragement_messages = [
            "Don't worry, everyone needs hints sometimes! 💡",
            "You're on the right track! 🌟",
            "Great question! Here's a nudge in the right direction 🚀",
            "Learning means asking for help when you need it! 💪"
        ]
        
        return jsonify({
            'hint': hints[hint_number],
            'hint_number': hint_number,
            'total_hints': len(hints),
            'encouragement': random.choice(encouragement_messages)
        })
        
    finally:
        conn.close()

@bp.route('/code/execute', methods=['POST'])
def api_execute_code():
    """Execute Python code (placeholder for client-side execution)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    if not data or 'code' not in data:
        return jsonify({'error': 'No code provided'}), 400
    
    code = data['code']
    
    # This is a placeholder - actual execution will be done client-side with Pyodide
    # We can do basic syntax checking here
    try:
        compile(code, '<string>', 'exec')
        return jsonify({
            'success': True,
            'message': 'Code syntax is valid. Execute client-side for results.',
            'syntax_valid': True
        })
    except SyntaxError as e:
        return jsonify({
            'success': False,
            'error': f"Syntax Error: {str(e)}",
            'line': e.lineno,
            'syntax_valid': False
        })

@bp.route('/challenges/validate', methods=['POST'])
def api_validate_challenge():
    """Validate a challenge solution"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    challenge_id = data.get('challenge_id')
    user_code = data.get('code', '')
    output = data.get('output', '')
    
    if not challenge_id:
        return jsonify({'error': 'Challenge ID required'}), 400
    
    db_path = current_app.config['DATABASE_PATH']
    user_id = session['user_id']
    
    # Get challenge details
    from app.services.database import get_db_connection
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT c.*, m.id as module_id 
            FROM challenges c 
            JOIN modules m ON c.module_id = m.id 
            WHERE c.id = ?
        ''', (challenge_id,))
        
        challenge = cursor.fetchone()
        if not challenge:
            return jsonify({'error': 'Challenge not found'}), 404
        
        challenge_dict = dict(challenge)
        validation_rules = json.loads(challenge_dict['validation_rules'])
        validation_type = challenge_dict['validation_type']
        
        # Validate based on type
        is_correct = False
        feedback_message = ""
        
        if validation_type == 'output_match':
            expected_output = validation_rules.get('expected_output', '').strip()
            is_correct = output.strip() == expected_output
            
            if is_correct:
                feedback_message = challenge_dict.get('success_message', 'Great job!')
            else:
                feedback_message = f"Expected output: '{expected_output}', but got: '{output.strip()}'"
        
        elif validation_type == 'pattern_match':
            import re
            pattern = validation_rules.get('pattern', '')
            is_correct = bool(re.search(pattern, user_code))
            
            if is_correct:
                feedback_message = challenge_dict.get('success_message', 'Well done!')
            else:
                feedback_message = "Your code doesn't match the expected pattern. Check the requirements."
        
        # If correct, update progress
        if is_correct:
            update_progress(db_path, user_id, challenge_dict['module_id'], 
                          challenge_id, True, challenge_dict['level'])
        
        # Add psychological encouragement
        if is_correct:
            encouragement = [
                "🎉 Fantastic work!",
                "⭐ You're getting the hang of this!",
                "💪 Keep up the great progress!",
                "🚀 You're thinking like a programmer!"
            ]
            feedback_message = f"{random.choice(encouragement)} {feedback_message}"
        else:
            encouragement = [
                "💡 Almost there! Keep trying!",
                "🤔 Take another look at the example.",
                "📚 Review the concept and try again.",
                "💪 Every mistake is a step toward mastery!"
            ]
            feedback_message = f"{random.choice(encouragement)} {feedback_message}"
        
        return jsonify({
            'correct': is_correct,
            'feedback': feedback_message,
            'challenge_id': challenge_id,
            'validation_type': validation_type
        })
        
    finally:
        conn.close()

@bp.route('/progress')
def api_progress():
    """Get user's progress data"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    progress_data = get_user_progress(db_path, user_id)
    return jsonify(progress_data)

@bp.route('/progress/streak')
def api_streak():
    """Get user's streak information"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    progress_data = get_user_progress(db_path, user_id)
    return jsonify(progress_data.get('streak', {}))

@bp.route('/next-challenge/<module_id>')
def api_next_challenge(module_id):
    """Get next appropriate challenge for user"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user_id = session['user_id']
    db_path = current_app.config['DATABASE_PATH']
    
    challenge = get_next_challenge(db_path, user_id, module_id)
    
    if not challenge:
        return jsonify({'message': 'No more challenges available'}), 404
    
    return jsonify(challenge)