# Python AI Tutor v2

A pedagogically superior Python learning platform using spiral learning methodology, where concepts are learned together as they're used in real programming.

## Phase 1 Implementation Complete ✅

This implementation includes the foundation for the Python AI Tutor v2 system with Module 0 (Hello Python) fully functional.

### Features Implemented

- **Spiral Learning Architecture**: Module 0 teaches print functions, variables, string concatenation, and f-strings together across 4 progressive levels
- **Interactive Code Execution**: Browser-based Python execution using Pyodide - no server-side execution needed
- **Challenge System**: Progressive challenges with hints, validation, and encouraging psychological feedback
- **Progress Tracking**: User progress with streak tracking and completion statistics
- **Responsive UI**: Clean Bulma CSS-based interface that works on desktop and mobile

### Technical Stack

- **Backend**: Flask with raw SQLite database (optimized for small scale)
- **Frontend**: Bulma CSS + Vanilla JavaScript 
- **Python Execution**: Pyodide (client-side Python interpreter)
- **Database**: SQLite with comprehensive schema for users, progress, streaks, and content
- **Testing**: Pytest with comprehensive test coverage

### Project Structure

```
python-ai-tutor-v2/
├── app/
│   ├── __init__.py              # Flask app factory with template filters
│   ├── routes/
│   │   ├── learning.py          # Module and dashboard routes
│   │   ├── progress.py          # Progress tracking routes
│   │   └── api.py              # RESTful API endpoints
│   ├── services/
│   │   ├── database.py          # Raw SQLite operations
│   │   ├── validator.py         # Challenge validation engine
│   │   ├── content.py           # Content loading and management
│   │   └── __init__.py
│   ├── templates/
│   │   ├── base.html            # Base template with Bulma
│   │   ├── login.html           # Simple username login
│   │   ├── dashboard.html       # Module selection with progress
│   │   ├── module.html          # Interactive learning interface
│   │   ├── progress.html        # Progress overview
│   │   └── error.html           # Error handling
│   └── static/
│       ├── css/style.css        # Custom styling with psychological colors
│       └── js/
│           ├── pyodide-setup.js # Python environment initialization
│           └── challenges.js    # Challenge interaction system
├── content/
│   └── module0.json             # Module 0: Hello Python content
├── tests/
│   ├── test_database.py         # Database operation tests
│   ├── test_validator.py        # Validation logic tests
│   └── test_routes.py           # Flask route tests
├── data/                        # SQLite database files
├── requirements.txt             # Compiled dependencies
├── requirements.in              # Base dependencies for pip-tools
├── config.py                    # Application configuration
├── run.py                       # Application entry point
└── README.md                    # This file
```

## Getting Started

### Installation

1. **Clone and setup**:
```bash
cd python-ai-tutor-v2
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**:
```bash
pip install pip-tools
pip-sync requirements.txt
```

### Running the Application

1. **Development server**:
```bash
python run.py
```

2. **Visit**: http://localhost:5000

3. **Login**: Enter any username to create an account

### Running Tests

```bash
# All tests
python -m pytest

# Specific test file
python -m pytest tests/test_database.py -v

# With coverage
python -m pytest --cov=app tests/
```

## Module 0: Hello Python

The implemented module teaches:

### Level 0: Your First Program
- Basic `print()` function usage
- String literals and syntax
- First success experience

### Level 1: Variables Meet Print  
- Variable assignment and naming
- Using variables in print statements
- Multiple arguments to print

### Level 2: String Concatenation
- Combining strings with `+` operator
- Building complex strings piece by piece
- Precise control over output formatting

### Level 3: Modern Python Formatting
- F-string syntax and usage
- Variable interpolation 
- Professional Python practices

### Challenge Examples

Each level includes progressive challenges:
- **Level 0**: "Hello Python!" output matching
- **Level 1**: Variable creation and usage
- **Level 2**: String concatenation exercises  
- **Level 3**: F-string implementation challenges

## Key Features

### Psychological Learning Principles

- **Growth Mindset**: Encouraging feedback that reframes mistakes as learning
- **Self-Determination Theory**: Autonomy in challenge progression, competence through achievable goals
- **Progressive Disclosure**: Complexity introduced gradually as users demonstrate mastery

### Technical Features

- **Safe Code Execution**: Client-side Python via Pyodide, no server security risks
- **Multiple Validation Types**: Output matching, pattern matching, AST analysis
- **Hint System**: Progressive hints that guide without giving away solutions
- **Streak Tracking**: Habit formation through consistent learning rewards
- **Responsive Design**: Works across devices with touch-friendly interface

## Database Schema

Comprehensive SQLite schema supporting:

- **Users**: Account management with preferences
- **Modules**: Learning content structure and prerequisites  
- **Challenges**: Exercises with validation rules and feedback
- **Progress**: Detailed tracking of completion and mastery
- **Streaks**: Habit formation and engagement metrics
- **Sessions**: Learning analytics and time tracking

## API Endpoints

RESTful API for frontend interactions:

- `GET /api/modules` - Available learning modules
- `POST /api/challenges/validate` - Solution validation
- `GET /api/challenges/{id}/hint/{n}` - Progressive hints
- `GET /api/progress` - User progress data
- `POST /api/code/execute` - Code syntax validation

## Configuration

Three environments supported:

- **Development**: Debug mode, SQLite file database
- **Testing**: In-memory database, testing optimizations
- **Production**: Security hardened, environment-based secrets

## Future Roadmap (Phase 2 & 3)

- **Additional Modules**: Variables, Conditionals, Lists, Loops, Functions, Dictionaries, Error Handling
- **AI Tutor Integration**: Context-aware help using Claude API
- **Social Features**: Peer learning and code sharing
- **Advanced Analytics**: Learning style detection and personalized pacing
- **Mobile App**: Native mobile learning experience

## Contributing

1. Follow the existing code style and patterns
2. Add tests for new functionality
3. Update documentation for API changes
4. Use pip-tools for dependency management

## License

This project implements educational research in spiral learning methodology and psychological engagement principles for programming education.

---

**Phase 1 Status**: ✅ Complete - Foundation with Module 0 ready for learning!

The application successfully demonstrates the spiral learning approach where students learn print, variables, string operations, and formatting together in increasing complexity, rather than mastering topics in isolation. This creates a more natural and effective learning progression that mirrors real-world programming.