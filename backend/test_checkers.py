import javalang
from app.engine.checkers.slow_io import SlowIOChecker
from app.engine.checkers.nested_loop import NestedLoopChecker
from app.engine.checkers.string_concat import StringConcatChecker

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

tree = javalang.parse.parse(test_code)

print("Running SlowIOChecker...")
try:
    print("SlowIOChecker violations:", SlowIOChecker().check(tree))
except Exception as e:
    import traceback
    traceback.print_exc()

print("\nRunning StringConcatChecker...")
try:
    print("StringConcatChecker violations:", StringConcatChecker().check(tree))
except Exception as e:
    import traceback
    traceback.print_exc()

print("\nRunning NestedLoopChecker...")
try:
    print("NestedLoopChecker violations:", NestedLoopChecker().check(tree))
except Exception as e:
    import traceback
    traceback.print_exc()
