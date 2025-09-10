"""
Test cases for challenge validation logic
"""
import pytest
from app.services.validator import ChallengeValidator, check_syntax, get_validation_feedback

@pytest.fixture
def validator():
    """Create validator instance"""
    return ChallengeValidator()

def test_simple_print_validation(validator):
    """Basic hello world code validates correctly"""
    rules = {'expected_output': 'Hello World'}
    is_correct, message = validator.validate_solution(
        'print("Hello World")', 'Hello World', 'output_match', rules
    )
    
    assert is_correct == True
    assert "Perfect!" in message or "matches" in message

def test_output_validation_failure(validator):
    """Wrong output returns helpful error message"""
    rules = {'expected_output': 'Hello World'}
    is_correct, message = validator.validate_solution(
        'print("Goodbye")', 'Goodbye', 'output_match', rules
    )
    
    assert is_correct == False
    assert "Expected:" in message and "Got:" in message

def test_syntax_error_handling():
    """Invalid syntax returns helpful error messages"""
    is_valid, message = check_syntax('print("Hello World"')  # Missing closing quote
    
    assert is_valid == False
    assert "Syntax Error" in message

def test_valid_syntax_check():
    """Valid Python syntax passes check"""
    is_valid, message = check_syntax('print("Hello World")')
    
    assert is_valid == True
    assert "valid" in message

def test_pattern_matching_validation(validator):
    """Pattern matching works for code structure validation"""
    rules = {'pattern': r'print\s*\('}  # Must contain print function call
    
    is_correct, message = validator.validate_solution(
        'print("Hello")', '', 'pattern_match', rules
    )
    
    assert is_correct == True

def test_pattern_matching_failure(validator):
    """Pattern matching fails appropriately"""
    rules = {'pattern': r'input\s*\('}  # Must contain input function call
    
    is_correct, message = validator.validate_solution(
        'print("Hello")', '', 'pattern_match', rules
    )
    
    assert is_correct == False
    assert "pattern" in message.lower()

def test_ast_validation_basic(validator):
    """AST validation detects required elements"""
    rules = {
        'required_elements': ['call:print'],
        'forbidden_elements': []
    }
    
    is_correct, message = validator.validate_solution(
        'print("Hello")', '', 'ast_check', rules
    )
    
    assert is_correct == True

def test_ast_validation_missing_elements(validator):
    """AST validation catches missing required elements"""
    rules = {
        'required_elements': ['call:input'],
        'forbidden_elements': []
    }
    
    is_correct, message = validator.validate_solution(
        'print("Hello")', '', 'ast_check', rules
    )
    
    assert is_correct == False
    assert "Missing" in message

def test_validation_feedback_success():
    """Success feedback includes encouragement"""
    feedback = get_validation_feedback(True, "Great job!", 1)
    
    assert "🎉" in feedback or "⭐" in feedback or "💪" in feedback
    assert "Great job!" in feedback

def test_validation_feedback_failure():
    """Failure feedback includes encouragement to try again"""
    feedback = get_validation_feedback(False, "Try again", 1)
    
    assert "💡" in feedback or "🤔" in feedback or "💪" in feedback
    assert "Try again" in feedback

def test_case_insensitive_output_matching(validator):
    """Case insensitive matching works when specified"""
    rules = {
        'expected_output': 'Hello World',
        'case_sensitive': False
    }
    
    is_correct, message = validator.validate_solution(
        'print("hello world")', 'hello world', 'output_match', rules
    )
    
    assert is_correct == True