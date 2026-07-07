import javalang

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
print("Filter result for ForStatement:")
for path, node in tree.filter(javalang.tree.ForStatement):
    print(f"ForStatement: {node}")
    print("Filter result for Assignment inside this ForStatement:")
    for sub_path, sub_node in node.filter(javalang.tree.Assignment):
        print(f"  Assignment: {sub_node}, type: {sub_node.type}, value: {sub_node.value}")
