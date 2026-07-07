from typing import List, Dict, Any
import javalang
from app.engine.checkers.base import BaseChecker

class SlowIOChecker(BaseChecker):
    def check(self, tree: javalang.ast.Node) -> List[Dict[str, Any]]:
        violations = []
        
        # Traverse AST searching for instances of ClassCreator targeting "Scanner"
        for path, node in tree.filter(javalang.tree.ClassCreator):
            if node.type.name == "Scanner":
                # Look for arguments containing "System.in"
                for arg in node.arguments:
                    if isinstance(arg, javalang.tree.MemberReference) and arg.member == "in" and arg.qualifier == "System":
                        # Find closest available position from ancestors
                        pos = node.position
                        if not pos:
                            for ancestor in reversed(path):
                                if getattr(ancestor, 'position', None):
                                    pos = ancestor.position
                                    break
                        
                        violations.append({
                            "rule_id": "JAVA_SLOW_IO",
                            "line": pos.line if pos else 1,
                            "column": pos.column if pos else 1
                        })
                        break
        return violations
