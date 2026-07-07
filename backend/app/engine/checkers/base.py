from abc import ABC, abstractmethod
from typing import List, Dict, Any
import javalang

class BaseChecker(ABC):
    @abstractmethod
    def check(self, tree: javalang.ast.Node) -> List[Dict[str, Any]]:
        """
        Scans AST and returns a list of violations.
        Each violation is structured as:
        {
            "rule_id": str,
            "line": int,
            "column": int
        }
        """
        pass
