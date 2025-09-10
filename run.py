#!/usr/bin/env python3
"""
Python AI Tutor v2 - Application Entry Point
"""
import os
from app import create_app

if __name__ == '__main__':
    # Create the Flask application
    app = create_app()
    
    # Run in debug mode for development
    debug_mode = os.environ.get('FLASK_ENV') == 'development'
    port = int(os.environ.get('PORT', 5000))
    
    app.run(host='0.0.0.0', port=port, debug=debug_mode)