from typing import List, Dict, Any
import javalang
from app.engine.checkers.base import BaseChecker

class NestedLoopChecker(BaseChecker):
    def check(self, tree: javalang.ast.Node) -> List[Dict[str, Any]]:
        violations = []
        loop_types = (javalang.tree.ForStatement, javalang.tree.WhileStatement, javalang.tree.DoStatement)

        def get_nesting_depth(node, current_depth=0) -> int:
            max_depth = current_depth
            for child in node.children:
                if isinstance(child, list):
                    for item in child:
                        if isinstance(item, javalang.tree.Node):
                            if isinstance(item, loop_types):
                                max_depth = max(max_depth, get_nesting_depth(item, current_depth + 1))
                            else:
                                max_depth = max(max_depth, get_nesting_depth(item, current_depth))
                elif isinstance(child, javalang.tree.Node):
                    if isinstance(child, loop_types):
                        max_depth = max(max_depth, get_nesting_depth(child, current_depth + 1))
                    else:
                        max_depth = max(max_depth, get_nesting_depth(child, current_depth))
            return max_depth

        for path, node in tree.filter(javalang.tree.Node):
            if isinstance(node, loop_types):
                parent_has_loop = any(isinstance(ancestor, loop_types) for ancestor in path[:-1])
                if parent_has_loop:
                    continue
                    
                depth = get_nesting_depth(node, current_depth=1)
                if depth >= 3:
                    pos = node.position
                    if not pos:
                        for ancestor in reversed(path):
                            if getattr(ancestor, 'position', None):
                                pos = ancestor.position
                                break
                    violations.append({
                        "rule_id": "JAVA_NESTED_LOOP_COMPLEXITY",
                        "line": pos.line if pos else 1,
                        "column": pos.column if pos else 1
                    })
        return violations
