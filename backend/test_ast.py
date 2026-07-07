import sys
from app.engine.core import ASTAnalysisEngine

test_code = """
import java.util.Scanner;

public class TestClass {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        String s = "";
        
        for (int i = 0; i < n; i++) {
            s += "item"; // String concat in loop
            for (int j = 0; j < n; j++) {
                for (int k = 0; k < n; k++) {
                    System.out.println("Deeply nested loop");
                }
            }
        }
    }
}
"""

engine = ASTAnalysisEngine()
results = engine.analyze(test_code)

print("Analysis Results:")
for issue in results:
    print(f"- [{issue['severity']}] {issue['rule_id']} at Line {issue['line']}: {issue['title']}")

# Verification check
expected_rules = {"JAVA_SLOW_IO", "JAVA_STRING_CONCAT_LOOP", "JAVA_NESTED_LOOP_COMPLEXITY"}
detected_rules = {issue["rule_id"] for issue in results}

if expected_rules.issubset(detected_rules):
    print("\nSUCCESS: All expected issues detected correctly!")
    sys.exit(0)
else:
    print(f"\nFAILURE: Expected {expected_rules}, but got {detected_rules}")
    sys.exit(1)
