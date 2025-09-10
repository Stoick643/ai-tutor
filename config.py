"""
Python AI Tutor v2 - Configuration Settings
"""
import os
from pathlib import Path

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database settings
    DATABASE_PATH = os.path.join('data', 'tutor.db')
    
    # Code execution settings
    CODE_EXECUTION_TIMEOUT = 5  # seconds
    MAX_OUTPUT_LENGTH = 10000  # characters
    
    # Learning settings
    MIN_SESSION_MINUTES = 5
    STREAK_GRACE_HOURS = 48
    
    # Psychological settings
    ENCOURAGEMENT_FREQUENCY = 0.3  # 30% of responses
    CELEBRATION_THRESHOLD = 3  # Challenges before celebration

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    DATABASE_PATH = os.path.join('data', 'tutor_dev.db')

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    def __init__(self):
        if not os.environ.get('SECRET_KEY'):
            raise ValueError("No SECRET_KEY set for production environment")

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_PATH = ':memory:'  # In-memory database for tests
    WTF_CSRF_ENABLED = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}