"""
Python AI Tutor v2 - Raw SQLite Database Operations
"""
import sqlite3
import json
import uuid
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple, Any
import os

def get_db_connection(db_path: str) -> sqlite3.Connection:
    """Get database connection with proper configuration"""
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # Enable column access by name
    conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints
    return conn

def init_database(db_path: str) -> None:
    """Initialize database with all required tables"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        # Users table for account management
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                preferences TEXT DEFAULT '{}',
                learning_style TEXT DEFAULT '{}'
            )
        ''')
        
        # Modules table for learning content structure
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS modules (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                duration_minutes INTEGER,
                difficulty_level INTEGER CHECK(difficulty_level IN (0,1,2,3)),
                prerequisites TEXT DEFAULT '[]',
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Module content for each level within modules
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS module_content (
                id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
                module_id TEXT NOT NULL REFERENCES modules(id),
                level INTEGER NOT NULL CHECK(level IN (0,1,2,3)),
                content_type TEXT CHECK(content_type IN ('concept','example','exercise','project')),
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                code_example TEXT,
                expected_output TEXT,
                explanation TEXT,
                key_concepts TEXT DEFAULT '[]',
                integration_notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(module_id, level)
            )
        ''')
        
        # Challenges with module/level association
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS challenges (
                id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
                module_id TEXT NOT NULL REFERENCES modules(id),
                level INTEGER NOT NULL CHECK(level IN (0,1,2,3)),
                sequence_order INTEGER NOT NULL,
                title TEXT NOT NULL,
                prompt TEXT NOT NULL,
                starter_code TEXT,
                solution TEXT NOT NULL,
                hints TEXT NOT NULL DEFAULT '[]',
                difficulty INTEGER CHECK(difficulty IN (1,2,3,4,5)),
                concepts_tested TEXT NOT NULL DEFAULT '[]',
                validation_type TEXT NOT NULL CHECK(validation_type IN 
                    ('exact_match', 'output_match', 'pattern_match', 'ast_check')) DEFAULT 'output_match',
                validation_rules TEXT NOT NULL DEFAULT '{}',
                time_estimate_minutes INTEGER DEFAULT 5,
                success_message TEXT,
                common_mistakes TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # User progress tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_progress (
                user_id TEXT NOT NULL REFERENCES users(id),
                module_id TEXT NOT NULL REFERENCES modules(id),
                current_level INTEGER DEFAULT 0,
                completed_levels TEXT DEFAULT '[]',
                challenge_completions TEXT DEFAULT '{}',
                time_spent_minutes INTEGER DEFAULT 0,
                last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                mastery_score REAL DEFAULT 0.0 CHECK(mastery_score >= 0 AND mastery_score <= 1),
                confidence_rating INTEGER,
                notes TEXT,
                PRIMARY KEY (user_id, module_id)
            )
        ''')
        
        # Learning sessions for analytics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_sessions (
                id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
                user_id TEXT NOT NULL REFERENCES users(id),
                module_id TEXT NOT NULL REFERENCES modules(id),
                level INTEGER NOT NULL,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ended_at TIMESTAMP,
                duration_minutes INTEGER,
                challenges_attempted INTEGER DEFAULT 0,
                challenges_completed INTEGER DEFAULT 0,
                errors_encountered TEXT DEFAULT '[]',
                help_requests INTEGER DEFAULT 0
            )
        ''')
        
        # Streak tracking for habit formation
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_streaks (
                user_id TEXT PRIMARY KEY REFERENCES users(id),
                current_streak INTEGER DEFAULT 0,
                longest_streak INTEGER DEFAULT 0,
                last_activity_date DATE,
                total_days_active INTEGER DEFAULT 0,
                streak_freezes_available INTEGER DEFAULT 2,
                achievements_unlocked TEXT DEFAULT '[]'
            )
        ''')
        
        # Create indexes for performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_progress_user ON user_progress(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_user ON learning_sessions(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_challenges_module_level ON challenges(module_id, level)')
        
        conn.commit()
        print("Database initialized successfully")
        
    except Exception as e:
        conn.rollback()
        print(f"Error initializing database: {e}")
        raise
    finally:
        conn.close()

def create_user(db_path: str, username: str, email: str = None) -> str:
    """Create a new user and return user_id"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        user_id = uuid.uuid4().hex
        cursor.execute(
            "INSERT INTO users (id, username, email) VALUES (?, ?, ?)",
            (user_id, username, email)
        )
        
        # Initialize streak tracking
        cursor.execute(
            "INSERT INTO user_streaks (user_id) VALUES (?)",
            (user_id,)
        )
        
        conn.commit()
        return user_id
        
    except sqlite3.IntegrityError:
        raise ValueError(f"Username '{username}' already exists")
    finally:
        conn.close()

def get_user(db_path: str, username: str) -> Optional[Dict[str, Any]]:
    """Get user by username"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def get_user_progress(db_path: str, user_id: str) -> Dict[str, Any]:
    """Get complete progress for a user"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        # Get progress for all modules
        cursor.execute('''
            SELECT up.*, m.title, m.description, m.duration_minutes, m.difficulty_level
            FROM user_progress up
            JOIN modules m ON up.module_id = m.id
            WHERE up.user_id = ?
            ORDER BY m.id
        ''', (user_id,))
        
        progress_data = []
        for row in cursor.fetchall():
            progress = dict(row)
            progress['completed_levels'] = json.loads(progress['completed_levels'])
            progress['challenge_completions'] = json.loads(progress['challenge_completions'])
            progress_data.append(progress)
        
        # Get streak information
        cursor.execute("SELECT * FROM user_streaks WHERE user_id = ?", (user_id,))
        streak_row = cursor.fetchone()
        streak_data = dict(streak_row) if streak_row else {}
        
        return {
            'modules': progress_data,
            'streak': streak_data
        }
        
    finally:
        conn.close()

def update_progress(db_path: str, user_id: str, module_id: str, 
                   challenge_id: str = None, completed: bool = False,
                   level: int = None) -> None:
    """Update user progress for a module/challenge"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        # Get or create progress record
        cursor.execute(
            "SELECT * FROM user_progress WHERE user_id = ? AND module_id = ?",
            (user_id, module_id)
        )
        existing = cursor.fetchone()
        
        if not existing:
            # Create new progress record
            cursor.execute('''
                INSERT INTO user_progress (user_id, module_id, current_level, completed_levels, challenge_completions)
                VALUES (?, ?, 0, '[]', '{}')
            ''', (user_id, module_id))
            completed_levels = []
            challenge_completions = {}
            current_level = 0
        else:
            completed_levels = json.loads(existing['completed_levels'])
            challenge_completions = json.loads(existing['challenge_completions'])
            current_level = existing['current_level']
        
        # Update challenge completion if provided
        if challenge_id and completed:
            challenge_completions[challenge_id] = {
                'completed': True,
                'completed_at': datetime.now().isoformat(),
                'attempts': challenge_completions.get(challenge_id, {}).get('attempts', 0) + 1
            }
        
        # Update level progression if provided
        if level is not None and level not in completed_levels:
            if completed:
                completed_levels.append(level)
                completed_levels.sort()
                current_level = max(current_level, level + 1)
        
        # Update the record
        cursor.execute('''
            UPDATE user_progress 
            SET completed_levels = ?, challenge_completions = ?, current_level = ?, 
                last_accessed = CURRENT_TIMESTAMP
            WHERE user_id = ? AND module_id = ?
        ''', (json.dumps(completed_levels), json.dumps(challenge_completions), 
              current_level, user_id, module_id))
        
        # Update streak if activity today
        update_streak(db_path, user_id, cursor)
        
        conn.commit()
        
    finally:
        conn.close()

def update_streak(db_path: str, user_id: str, cursor: sqlite3.Cursor = None) -> None:
    """Update user's learning streak"""
    if cursor is None:
        conn = get_db_connection(db_path)
        cursor = conn.cursor()
        should_close = True
    else:
        should_close = False
    
    try:
        today = date.today()
        
        cursor.execute("SELECT * FROM user_streaks WHERE user_id = ?", (user_id,))
        streak = cursor.fetchone()
        
        if not streak:
            # Create streak record
            cursor.execute('''
                INSERT INTO user_streaks (user_id, current_streak, longest_streak, 
                                        last_activity_date, total_days_active)
                VALUES (?, 1, 1, ?, 1)
            ''', (user_id, today))
        else:
            last_date = datetime.strptime(streak['last_activity_date'], '%Y-%m-%d').date() if streak['last_activity_date'] else None
            
            if last_date == today:
                # Already updated today, no change needed
                return
            elif last_date == today - timedelta(days=1):
                # Consecutive day, increment streak
                new_streak = streak['current_streak'] + 1
                new_longest = max(streak['longest_streak'], new_streak)
                cursor.execute('''
                    UPDATE user_streaks 
                    SET current_streak = ?, longest_streak = ?, last_activity_date = ?,
                        total_days_active = total_days_active + 1
                    WHERE user_id = ?
                ''', (new_streak, new_longest, today, user_id))
            else:
                # Streak broken, reset
                cursor.execute('''
                    UPDATE user_streaks 
                    SET current_streak = 1, last_activity_date = ?,
                        total_days_active = total_days_active + 1
                    WHERE user_id = ?
                ''', (today, user_id))
        
        if should_close:
            conn.commit()
            
    finally:
        if should_close and cursor:
            cursor.connection.close()

def get_module_content(db_path: str, module_id: str, level: int = None) -> Dict[str, Any]:
    """Load module content and challenges"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        # Get module info
        cursor.execute("SELECT * FROM modules WHERE id = ?", (module_id,))
        module = cursor.fetchone()
        if not module:
            return None
        
        result = dict(module)
        
        # Get content for specific level or all levels
        if level is not None:
            cursor.execute('''
                SELECT * FROM module_content 
                WHERE module_id = ? AND level = ?
            ''', (module_id, level))
        else:
            cursor.execute('''
                SELECT * FROM module_content 
                WHERE module_id = ?
                ORDER BY level
            ''', (module_id,))
        
        content_rows = cursor.fetchall()
        result['content'] = [dict(row) for row in content_rows]
        
        # Get challenges for specific level or all levels
        if level is not None:
            cursor.execute('''
                SELECT * FROM challenges 
                WHERE module_id = ? AND level = ?
                ORDER BY sequence_order
            ''', (module_id, level))
        else:
            cursor.execute('''
                SELECT * FROM challenges 
                WHERE module_id = ?
                ORDER BY level, sequence_order
            ''', (module_id,))
        
        challenge_rows = cursor.fetchall()
        challenges = []
        for row in challenge_rows:
            challenge = dict(row)
            challenge['hints'] = json.loads(challenge['hints'])
            challenge['concepts_tested'] = json.loads(challenge['concepts_tested'])
            challenge['validation_rules'] = json.loads(challenge['validation_rules'])
            challenge['common_mistakes'] = json.loads(challenge['common_mistakes'])
            challenges.append(challenge)
        
        result['challenges'] = challenges
        return result
        
    finally:
        conn.close()

def get_next_challenge(db_path: str, user_id: str, module_id: str) -> Optional[Dict[str, Any]]:
    """Get the next appropriate challenge for a user"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        # Get user's progress
        cursor.execute('''
            SELECT completed_levels, challenge_completions, current_level
            FROM user_progress 
            WHERE user_id = ? AND module_id = ?
        ''', (user_id, module_id))
        
        progress = cursor.fetchone()
        if not progress:
            # No progress yet, start with level 0
            target_level = 0
        else:
            completed_levels = json.loads(progress['completed_levels'])
            current_level = progress['current_level']
            target_level = current_level
        
        # Get uncompleted challenge at current level
        cursor.execute('''
            SELECT c.* FROM challenges c
            WHERE c.module_id = ? AND c.level = ?
            ORDER BY c.sequence_order
        ''', (module_id, target_level))
        
        challenges = cursor.fetchall()
        if not challenges:
            return None
        
        # If we have progress, check which challenges are completed
        if progress:
            challenge_completions = json.loads(progress['challenge_completions'])
            for challenge in challenges:
                if challenge['id'] not in challenge_completions:
                    result = dict(challenge)
                    result['hints'] = json.loads(result['hints'])
                    result['concepts_tested'] = json.loads(result['concepts_tested'])
                    return result
        else:
            # Return first challenge
            result = dict(challenges[0])
            result['hints'] = json.loads(result['hints'])
            result['concepts_tested'] = json.loads(result['concepts_tested'])
            return result
        
        return None
        
    finally:
        conn.close()

# Import datetime.timedelta for streak calculations
from datetime import timedelta