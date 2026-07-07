import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import javalang
from app.engine.checkers.base import BaseChecker
from app.engine.checkers.slow_io import SlowIOChecker
from app.engine.checkers.nested_loop import NestedLoopChecker
from app.engine.checkers.string_concat import StringConcatChecker

logger = logging.getLogger(__name__)

class ASTAnalysisEngine:
    def __init__(self):
        registry_path = Path(__file__).parent / "registry.json"
        with open(registry_path, "r", encoding="utf-8") as f:
            self.registry = json.load(f).get("rules", {})
        
        self.checkers: List[BaseChecker] = [
            SlowIOChecker(),
            NestedLoopChecker(),
            StringConcatChecker()
        ]

    def analyze(self, source_code: str) -> List[Dict[str, Any]]:
        diagnostics = []
        
        try:
            tree = javalang.parse.parse(source_code)
        except javalang.parser.JavaSyntaxError as e:
            return [{
                "rule_id": "JAVA_SYNTAX_ERROR",
                "severity": "ERROR",
                "title": "Java Syntax Compilation Error",
                "line": e.at[0] if e.at else 1,
                "column": e.at[1] if e.at else 1,
                "description": f"The Java code has a compilation error: {e.description}",
                "suggested_fix": "Fix syntax compile issues.",
                "example_bad": "",
                "example_good": ""
            }]
        except Exception as e:
            logger.error(f"AST Parsing failed: {str(e)}")
            return [{
                "rule_id": "PARSER_FAILURE",
                "severity": "ERROR",
                "title": "AST Parsing Failure",
                "line": 1,
                "column": 1,
                "description": "Failed to generate AST. Ensure classes and methods are properly structured.",
                "suggested_fix": "Ensure the Java source code is syntactically valid.",
                "example_bad": "",
                "example_good": ""
            }]
            
        for checker in self.checkers:
            try:
                violations = checker.check(tree)
                for violation in violations:
                    rule_meta = self.registry.get(violation["rule_id"], {})
                    diagnostics.append({
                        "rule_id": violation["rule_id"],
                        "severity": rule_meta.get("severity", "WARNING"),
                        "title": rule_meta.get("title", "Optimization Warning"),
                        "line": violation["line"],
                        "column": violation["column"],
                        "description": rule_meta.get("description", ""),
                        "suggested_fix": rule_meta.get("suggested_fix", ""),
                        "example_bad": rule_meta.get("example_bad", ""),
                        "example_good": rule_meta.get("example_good", "")
                    })
            except Exception as e:
                logger.error(f"Error running checker {checker.__class__.__name__}: {str(e)}")
                
        diagnostics.sort(key=lambda x: x["line"])
        return diagnostics
