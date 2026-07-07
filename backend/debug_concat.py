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
loop_types = (javalang.tree.ForStatement, javalang.tree.WhileStatement, javalang.tree.DoStatement)

for path, loop_node in tree.filter(loop_types):
    print("Found loop:", type(loop_node))
    for sub_path, sub_node in loop_node.filter(javalang.tree.Assignment):
        print("  Found assignment:", type(sub_node))
        print("  sub_node.type:", repr(sub_node.type))
        print("  sub_node.type == '+=':", sub_node.type == '+=')
