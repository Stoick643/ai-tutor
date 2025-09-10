"""
Python AI Tutor v2 - Flask Application Factory
"""
from flask import Flask
import os
import json

def create_app(config_name=None):
    """Create and configure the Flask application"""
    app = Flask(__name__)
    
    # Load configuration
    config_name = config_name or os.environ.get('FLASK_ENV', 'development')
    if config_name == 'development':
        from config import DevelopmentConfig
        app.config.from_object(DevelopmentConfig)
    elif config_name == 'production':
        from config import ProductionConfig
        app.config.from_object(ProductionConfig)
    elif config_name == 'testing':
        from config import TestingConfig
        app.config.from_object(TestingConfig)
    else:
        from config import DevelopmentConfig
        app.config.from_object(DevelopmentConfig)
    
    # Ensure data directory exists
    if app.config['DATABASE_PATH'] != ':memory:':
        os.makedirs(os.path.dirname(app.config['DATABASE_PATH']), exist_ok=True)
    
    # Initialize database on first run (skip for testing with external init)
    if not app.config.get('TESTING'):
        from app.services.database import init_database
        init_database(app.config['DATABASE_PATH'])
        
        # Initialize content from JSON files
        from app.services.content import ContentManager
        content_manager = ContentManager(app.config['DATABASE_PATH'])
        content_manager.initialize_modules()
    
    # Register template filters
    @app.template_filter('nl2br')
    def nl2br_filter(text):
        """Convert newlines to HTML line breaks"""
        if text is None:
            return ''
        return text.replace('\n', '<br>\n')
    
    @app.template_filter('from_json')
    def from_json_filter(json_str):
        """Parse JSON string to Python object"""
        if not json_str:
            return []
        try:
            return json.loads(json_str)
        except (json.JSONDecodeError, TypeError):
            return []
    
    # Register blueprints
    from app.routes.learning import bp as learning_bp
    from app.routes.progress import bp as progress_bp
    from app.routes.api import bp as api_bp
    
    app.register_blueprint(learning_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    return app