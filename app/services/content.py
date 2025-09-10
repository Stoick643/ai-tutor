"""
Python AI Tutor v2 - Content Management Service
"""
import json
import os
from typing import Dict, List, Optional, Any
from app.services.database import get_db_connection

class ContentManager:
    """Manages loading and caching of educational content"""
    
    def __init__(self, db_path: str, content_dir: str = "content"):
        self.db_path = db_path
        self.content_dir = content_dir
        self._content_cache = {}
    
    def load_module_from_json(self, module_id: str) -> Optional[Dict[str, Any]]:
        """Load module content from JSON file"""
        json_path = os.path.join(self.content_dir, f"{module_id}.json")
        
        if not os.path.exists(json_path):
            return None
        
        if json_path not in self._content_cache:
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    self._content_cache[json_path] = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading {json_path}: {e}")
                return None
        
        return self._content_cache[json_path]
    
    def seed_module_to_database(self, module_data: Dict[str, Any]) -> None:
        """Seed module content from JSON to database"""
        conn = get_db_connection(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Insert module
            module = module_data['module']
            cursor.execute('''
                INSERT OR REPLACE INTO modules 
                (id, title, description, duration_minutes, difficulty_level, prerequisites)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                module['id'],
                module['title'],
                module['description'],
                module['duration_minutes'],
                module['difficulty_level'],
                json.dumps(module.get('prerequisites', []))
            ))
            
            # Insert module content
            for level_data in module_data.get('content', []):
                cursor.execute('''
                    INSERT OR REPLACE INTO module_content
                    (module_id, level, content_type, title, content, code_example, 
                     expected_output, explanation, key_concepts, integration_notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    module['id'],
                    level_data['level'],
                    level_data.get('content_type', 'concept'),
                    level_data['title'],
                    level_data['content'],
                    level_data.get('code_example', ''),
                    level_data.get('expected_output', ''),
                    level_data.get('explanation', ''),
                    json.dumps(level_data.get('key_concepts', [])),
                    level_data.get('integration_notes', '')
                ))
            
            # Insert challenges
            for challenge in module_data.get('challenges', []):
                cursor.execute('''
                    INSERT OR REPLACE INTO challenges
                    (id, module_id, level, sequence_order, title, prompt, starter_code,
                     solution, hints, difficulty, concepts_tested, validation_type,
                     validation_rules, time_estimate_minutes, success_message, common_mistakes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    challenge['id'],
                    module['id'],
                    challenge['level'],
                    challenge['sequence_order'],
                    challenge['title'],
                    challenge['prompt'],
                    challenge.get('starter_code', ''),
                    challenge['solution'],
                    json.dumps(challenge.get('hints', [])),
                    challenge.get('difficulty', 1),
                    json.dumps(challenge.get('concepts_tested', [])),
                    challenge.get('validation_type', 'output_match'),
                    json.dumps(challenge.get('validation_rules', {})),
                    challenge.get('time_estimate_minutes', 5),
                    challenge.get('success_message', ''),
                    json.dumps(challenge.get('common_mistakes', []))
                ))
            
            conn.commit()
            print(f"Successfully seeded module {module['id']} to database")
            
        except Exception as e:
            conn.rollback()
            print(f"Error seeding module to database: {e}")
            raise
        finally:
            conn.close()
    
    def initialize_modules(self) -> None:
        """Initialize all modules from JSON files to database"""
        if not os.path.exists(self.content_dir):
            print(f"Content directory {self.content_dir} does not exist")
            return
        
        for filename in os.listdir(self.content_dir):
            if filename.endswith('.json') and filename.startswith('module'):
                module_id = filename.replace('.json', '')
                print(f"Loading {module_id}...")
                
                module_data = self.load_module_from_json(module_id)
                if module_data:
                    self.seed_module_to_database(module_data)

def load_module_content(db_path: str, module_id: str, level: int = None) -> Dict[str, Any]:
    """Load module content from database or JSON fallback"""
    from app.services.database import get_module_content
    
    # Try database first
    content = get_module_content(db_path, module_id, level)
    if content:
        return content
    
    # Fallback to JSON
    content_manager = ContentManager(db_path)
    module_data = content_manager.load_module_from_json(module_id)
    if module_data:
        # Seed to database for next time
        content_manager.seed_module_to_database(module_data)
        return get_module_content(db_path, module_id, level)
    
    return None

def get_available_modules(db_path: str) -> List[Dict[str, Any]]:
    """Get all available modules"""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT id, title, description, duration_minutes, difficulty_level, prerequisites
            FROM modules 
            WHERE is_active = TRUE
            ORDER BY id
        ''')
        
        modules = []
        for row in cursor.fetchall():
            module = dict(row)
            module['prerequisites'] = json.loads(module['prerequisites'])
            modules.append(module)
        
        return modules
        
    finally:
        conn.close()