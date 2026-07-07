from typing import List, Dict, Any
import javalang
from app.engine.checkers.base import BaseChecker

class StringConcatChecker(BaseChecker):
    def check(self, tree: javalang.ast.Node) -> List[Dict[str, Any]]:
        violations = []
        loop_types = (javalang.tree.ForStatement, javalang.tree.WhileStatement, javalang.tree.DoStatement)
        
        for path, loop_node in tree.filter(javalang.tree.Node):
            if isinstance(loop_node, loop_types):
                for sub_path, sub_node in loop_node.filter(javalang.tree.Assignment):
                    pos = sub_node.position
                    if not pos:
                        for ancestor in reversed(sub_path):
                            if getattr(ancestor, 'position', None):
                                pos = ancestor.position
                                break
                    if not pos:
                        for ancestor in reversed(path):
                            if getattr(ancestor, 'position', None):
                                pos = ancestor.position
                                break

                    if sub_node.type == "+=":
                        violations.append({
                            "rule_id": "JAVA_STRING_CONCAT_LOOP",
                            "line": pos.line if pos else 1,
                            "column": pos.column if pos else 1
                        })
                    elif sub_node.type == "=":
                        if isinstance(sub_node.value, javalang.tree.BinaryOperation) and sub_node.value.operator == "+":
                            violations.append({
                                "rule_id": "JAVA_STRING_CONCAT_LOOP",
                                "line": pos.line if pos else 1,
                                "column": pos.column if pos else 1
                            })
        return violations
