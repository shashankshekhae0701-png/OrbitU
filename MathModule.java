public class MathModule {
    public static void main(String[] args) {
        if (args.length < 2) {
            System.out.println("Usage: java MathModule <operation> <number>");
            return;
        }

        String operation = args[0];
        int n;
        try {
            n = Integer.parseInt(args[1]);
        } catch (NumberFormatException e) {
            System.out.println("Invalid number");
            return;
        }

        switch (operation) {
            case "factorial":
                System.out.println(factorial(n));
                break;
            case "fibonacci":
                System.out.println(fibonacci(n));
                break;
            default:
                System.out.println("Unknown operation: " + operation);
        }
    }

    // Factorial (iterative to avoid deep recursion for big n)
    public static long factorial(int n) {
        if (n < 0) return -1;
        long res = 1L;
        for (int i = 2; i <= n; i++) res *= i;
        return res;
    }

    // Fibonacci (iterative)
    public static long fibonacci(int n) {
        if (n < 0) return -1;
        if (n <= 1) return n;
        long a = 0, b = 1;
        for (int i = 2; i <= n; i++) {
            long t = a + b;
            a = b;
            b = t;
        }
        return b;
    }
}