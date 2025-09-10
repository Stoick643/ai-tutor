"""
Python AI Tutor v2 - Challenge Validation Service
"""
import ast
import re
import json
from typing import Dict, Tuple, Any

class ChallengeValidator:
    """Validates challenge solutions using different strategies"""
    
    def __init__(self):
        pass
    
    def validate_solution(self, user_code: str, user_output: str, 
                         validation_type: str, validation_rules: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate a solution based on the validation type
        Returns (is_correct, feedback_message)
        """
        
        if validation_type == 'output_match':
            return self._validate_output_match(user_output, validation_rules)
        elif validation_type == 'pattern_match':
            return self._validate_pattern_match(user_code, validation_rules)
        elif validation_type == 'exact_match':
            return self._validate_exact_match(user_code, validation_rules)
        elif validation_type == 'ast_check':
            return self._validate_ast_check(user_code, validation_rules)
        else:
            return False, f"Unknown validation type: {validation_type}"
    
    def _validate_output_match(self, user_output: str, rules: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate by comparing output"""
        expected_output = rules.get('expected_output', '').strip()
        actual_output = user_output.strip()
        
        if 'case_sensitive' in rules and not rules['case_sensitive']:
            expected_output = expected_output.lower()
            actual_output = actual_output.lower()
        
        is_correct = actual_output == expected_output
        
        if is_correct:
            return True, "Perfect! Your output matches exactly."
        else:
            return False, f"Expected: '{expected_output}'\nGot: '{actual_output}'"
    
    def _validate_pattern_match(self, user_code: str, rules: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate by checking if code matches a regex pattern"""
        pattern = rules.get('pattern', '')
        flags = re.IGNORECASE if rules.get('ignore_case', False) else 0
        
        try:
            match = re.search(pattern, user_code, flags)
            if match:
                return True, "Great! Your code follows the expected pattern."
            else:
                return False, "Your code doesn't match the expected pattern. Check the requirements."
        except re.error as e:
            return False, f"Pattern validation error: {e}"
    
    def _validate_exact_match(self, user_code: str, rules: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate by exact code matching (rarely used)"""
        expected_code = rules.get('expected_code', '').strip()
        actual_code = user_code.strip()
        
        # Normalize whitespace
        expected_normalized = re.sub(r'\s+', ' ', expected_code)
        actual_normalized = re.sub(r'\s+', ' ', actual_code)
        
        if expected_normalized == actual_normalized:
            return True, "Excellent! Your code matches the expected solution."
        else:
            return False, "Your code doesn't match the expected solution exactly."
    
    def _validate_ast_check(self, user_code: str, rules: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate by checking Abstract Syntax Tree structure"""
        try:
            tree = ast.parse(user_code)
            
            # Check for required elements
            required_elements = rules.get('required_elements', [])
            found_elements = self._extract_ast_elements(tree)
            
            missing_elements = []
            for element in required_elements:
                if element not in found_elements:
                    missing_elements.append(element)
            
            if missing_elements:
                return False, f"Missing required elements: {', '.join(missing_elements)}"
            
            # Check for forbidden elements
            forbidden_elements = rules.get('forbidden_elements', [])
            found_forbidden = []
            for element in forbidden_elements:
                if element in found_elements:
                    found_forbidden.append(element)
            
            if found_forbidden:
                return False, f"Please don't use: {', '.join(found_forbidden)}"
            
            return True, "Your code structure is correct!"
            
        except SyntaxError as e:
            return False, f"Syntax error: {e.msg} (line {e.lineno})"
        except Exception as e:
            return False, f"Code analysis error: {str(e)}"
    
    def _extract_ast_elements(self, tree: ast.AST) -> set:
        """Extract elements from AST for validation"""
        elements = set()
        
        for node in ast.walk(tree):
            # Function calls
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    elements.add(f"call:{node.func.id}")
                elif isinstance(node.func, ast.Attribute):
                    elements.add(f"method:{node.func.attr}")
            
            # Variable assignments
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        elements.add(f"assign:{target.id}")
            
            # Control structures
            elif isinstance(node, ast.If):
                elements.add("if")
            elif isinstance(node, ast.For):
                elements.add("for")
            elif isinstance(node, ast.While):
                elements.add("while")
            elif isinstance(node, ast.FunctionDef):
                elements.add("function")
                elements.add(f"function:{node.name}")
            
            # Literals
            elif isinstance(node, ast.Str):
                elements.add("string")
            elif isinstance(node, ast.Num):
                elements.add("number")
            elif isinstance(node, ast.List):
                elements.add("list")
            elif isinstance(node, ast.Dict):
                elements.add("dict")
        
        return elements

def check_syntax(code: str) -> Tuple[bool, str]:
    """Check if code has valid Python syntax"""
    try:
        ast.parse(code)
        return True, "Syntax is valid"
    except SyntaxError as e:
        return False, f"Syntax Error on line {e.lineno}: {e.msg}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_validation_feedback(is_correct: bool, base_message: str, 
                          attempt_count: int = 1) -> str:
    """Generate psychological feedback based on validation result"""
    
    if is_correct:
        success_messages = [
            "🎉 Fantastic work! You nailed it!",
            "⭐ Excellent! You're getting the hang of this!",
            "💪 Outstanding! Your solution is perfect!",
            "🚀 Brilliant! You're thinking like a programmer!",
            "🌟 Perfect! You've mastered this concept!",
            "🎯 Amazing! Your logic is spot-on!"
        ]
        
        # Add attempt-based encouragement
        if attempt_count == 1:
            prefix = "First try! " + success_messages[0]
        elif attempt_count <= 3:
            prefix = "Great persistence! " + success_messages[1]
        else:
            prefix = "Never giving up pays off! " + success_messages[2]
        
        return f"{prefix} {base_message}"
    
    else:
        encouragement_messages = [
            "💡 Almost there! Keep trying!",
            "🤔 Take another look at the example.",
            "📚 Review the concept and try again.",
            "💪 Every mistake is a step toward mastery!",
            "🔍 Look closely at what's expected.",
            "🧠 You're learning! Try a different approach."
        ]
        
        # Cycle through messages based on attempt count
        message_index = (attempt_count - 1) % len(encouragement_messages)
        prefix = encouragement_messages[message_index]
        
        return f"{prefix} {base_message}"