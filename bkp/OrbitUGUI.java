import javafx.application.Application;
import javafx.application.Platform;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.TextArea;
import javafx.scene.layout.VBox;
import javafx.stage.Stage;

import java.io.BufferedReader;
import java.io.InputStreamReader;

public class OrbitUGUI extends Application {

    private TextArea outputArea;

    @Override
    public void start(Stage primaryStage) {
        primaryStage.setTitle("OrbitU - Java Frontend");

        Label label = new Label("OrbitU Voice Assistant (JavaFX Frontend)");
        outputArea = new TextArea();
        outputArea.setEditable(false);
        outputArea.setPrefHeight(220);

        Button startBtn = new Button("🎤 Start Listening (Python)");
        startBtn.setOnAction(e -> runPythonListen());

        Button factorialBtn = new Button("⚡ Factorial 6 (Java)");
        factorialBtn.setOnAction(e -> runJavaMath("factorial", "6"));

        Button fibonacciBtn = new Button("🔢 Fibonacci 10 (Java)");
        fibonacciBtn.setOnAction(e -> runJavaMath("fibonacci", "10"));

        VBox vbox = new VBox(12, label, startBtn, factorialBtn, fibonacciBtn, outputArea);
        vbox.setStyle("-fx-padding: 16;");
        Scene scene = new Scene(vbox, 480, 380);

        primaryStage.setScene(scene);
        primaryStage.show();
    }

    // Try "python", then fallback to "python3" (useful across Windows/Linux/Mac)
    private String[] pythonCommand(String... args) {
        String[] base = new String[]{"python"};
        String[] cmd = new String[base.length + args.length];
        System.arraycopy(base, 0, cmd, 0, base.length);
        System.arraycopy(args, 0, cmd, base.length, args.length);
        return cmd;
    }

    private String[] pythonCommandFallback(String... args) {
        String[] base = new String[]{"python3"};
        String[] cmd = new String[base.length + args.length];
        System.arraycopy(base, 0, cmd, 0, base.length);
        System.arraycopy(args, 0, cmd, base.length, args.length);
        return cmd;
    }

    private void runPythonListen() {
        append(">>> Launching Python: orbitu.py listen");
        new Thread(() -> {
            try {
                ProcessBuilder pb = new ProcessBuilder(pythonCommand("orbitu.py", "listen"));
                pb.redirectErrorStream(true);
                Process process = pb.start();

                try (BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()))) {
                    String line;
                    while ((line = reader.readLine()) != null) {
                        append(line);
                    }
                }

                int code = process.waitFor();
                if (code != 0) {
                    // Try python3 fallback
                    append("Python exit code " + code + ". Trying python3...");
                    ProcessBuilder pb2 = new ProcessBuilder(pythonCommandFallback("orbitu.py", "listen"));
                    pb2.redirectErrorStream(true);
                    Process process2 = pb2.start();
                    try (BufferedReader reader = new BufferedReader(new InputStreamReader(process2.getInputStream()))) {
                        String line;
                        while ((line = reader.readLine()) != null) {
                            append(line);
                        }
                    }
                    int code2 = process2.waitFor();
                    append("Python3 exit code: " + code2);
                }
            } catch (Exception ex) {
                append("Error running Python: " + ex.getMessage());
            }
        }, "python-listen").start();
    }

    private void runJavaMath(String operation, String number) {
        append(">>> Running Java MathModule: " + operation + "(" + number + ")");
        new Thread(() -> {
            try {
                ProcessBuilder pb = new ProcessBuilder("java", "MathModule", operation, number);
                pb.redirectErrorStream(true);
                Process process = pb.start();

                try (BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()))) {
                    String line;
                    while ((line = reader.readLine()) != null) {
                        append("Result: " + line);
                    }
                }
                int code = process.waitFor();
                append("MathModule exit code: " + code);
            } catch (Exception ex) {
                append("Error running Java Math: " + ex.getMessage());
            }
        }, "java-math").start();
    }

    private void append(String msg) {
        Platform.runLater(() -> outputArea.appendText(msg + "\n"));
    }

    public static void main(String[] args) {
        launch(args);
    }
}
