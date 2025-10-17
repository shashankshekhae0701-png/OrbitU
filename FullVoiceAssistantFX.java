import javafx.application.Application;
import javafx.geometry.Insets;
import javafx.scene.Scene;
import javafx.scene.control.*;
import javafx.scene.layout.*;
import javafx.stage.Stage;

import com.sun.speech.freetts.Voice;
import com.sun.speech.freetts.VoiceManager;

import org.jsoup.Jsoup;
import org.json.JSONObject;

import java.awt.Desktop;
import java.io.InputStream;
import java.net.URI;
import java.net.URL;
import java.net.HttpURLConnection;
import java.time.LocalTime;
import java.util.Scanner;

public class FullVoiceAssistantFX extends Application {

    private VBox chatBox;
    private TextField inputField;
    private Voice voice;

    private final String OPENWEATHER_API_KEY = "YOUR_OPENWEATHER_KEY";

    @Override
    public void start(Stage stage) throws Exception {
        VoiceManager vm = VoiceManager.getInstance();
        voice = vm.getVoice("kevin16");
        voice.allocate();

        chatBox = new VBox(5);
        chatBox.setPadding(new Insets(10));

        ScrollPane scrollPane = new ScrollPane(chatBox);
        scrollPane.setFitToWidth(true);

        inputField = new TextField();
        inputField.setPromptText("Type a message or press Enter to send...");

        Button sendButton = new Button("Send");
        sendButton.setOnAction(e -> processUserInput());

        Button micButton = new Button("🎤 Speak");
        micButton.setOnAction(e -> listenAndProcess());

        HBox inputBox = new HBox(5, inputField, sendButton, micButton);
        inputBox.setPadding(new Insets(10));

        VBox root = new VBox(scrollPane, inputBox);
        Scene scene = new Scene(root, 550, 450);

        inputField.setOnAction(e -> processUserInput());

        stage.setTitle("OrbitU FX Voice Assistant");
        stage.setScene(scene);
        stage.show();
    }

    private void processUserInput() {
        String userText = inputField.getText().trim();
        if (userText.isEmpty()) return;
        addChatMessage("You", userText);
        inputField.clear();

        new Thread(() -> {
            String response = handleCommand(userText);
            addChatMessage("Assistant", response);
            speak(response);
        }).start();
    }

    private void listenAndProcess() {
        new Thread(() -> {
            try {
                edu.cmu.sphinx.api.Configuration configuration = new edu.cmu.sphinx.api.Configuration();
                configuration.setAcousticModelPath("resource:/edu/cmu/sphinx/models/en-us/en-us");
                configuration.setDictionaryPath("resource:/edu/cmu/sphinx/models/en-us/cmudict-en-us.dict");
                configuration.setLanguageModelPath("resource:/edu/cmu/sphinx/models/en-us/en-us.lm.bin");

                edu.cmu.sphinx.api.LiveSpeechRecognizer recognizer =
                        new edu.cmu.sphinx.api.LiveSpeechRecognizer(configuration);
                recognizer.startRecognition(true);
                addChatMessage("Assistant", "Listening...");
                String utterance = recognizer.getResult().getHypothesis();
                recognizer.stopRecognition();

                addChatMessage("You (voice)", utterance);
                String response = handleCommand(utterance);
                addChatMessage("Assistant", response);
                speak(response);

            } catch (Exception e) {
                addChatMessage("Assistant", "Voice recognition error: " + e.getMessage());
            }
        }).start();
    }

    private String handleCommand(String command) {
        command = command.toLowerCase().trim();

        try {
            if (command.startsWith("time")) {
                return "Current time is " + LocalTime.now().withNano(0);
            } else if (command.contains("joke")) {
                return "Why did the programmer quit? Because he didn't get arrays!";
            } else if (command.startsWith("who is") || command.startsWith("what is")) {
                String query = command.replace("who is", "").replace("what is", "").trim();
                return fetchWikipedia(query);
            } else if (command.startsWith("weather")) {
                String city = command.replace("weather", "").trim();
                if (city.isEmpty()) city = "Delhi";
                return getWeather(city);
            } else if (command.startsWith("play ")) {
                String song = command.replace("play", "").trim();
                Desktop.getDesktop().browse(new URI("https://www.youtube.com/results?search_query=" + song));
                return "Playing " + song + " on YouTube.";
            } else if (command.contains("exit") || command.contains("quit")) {
                System.exit(0);
            } else {
                return "I didn't understand that. Try 'time', 'joke', 'weather', or 'who is ...'.";
            }
        } catch (Exception e) {
            return "Error handling command: " + e.getMessage();
        }
    }

    private void addChatMessage(String speaker, String text) {
        javafx.application.Platform.runLater(() -> {
            Label label = new Label(speaker + ": " + text);
            label.setWrapText(true);
            chatBox.getChildren().add(label);
        });
    }

    private void speak(String text) {
        voice.speak(text);
    }

    private String fetchWikipedia(String query) {
        try {
            String url = "https://en.wikipedia.org/wiki/" + query.replace(" ", "_");
            String doc = Jsoup.connect(url).get().select("p").first().text();
            return doc.length() > 500 ? doc.substring(0, 500) + "..." : doc;
        } catch (Exception e) {
            try {
                Desktop.getDesktop().browse(new URI("https://www.google.com/search?q=" + query));
            } catch (Exception ignored) {}
            return "I couldn't fetch Wikipedia info, opened Google instead.";
        }
    }

    private String getWeather(String city) {
        try {
            String urlString = "http://api.openweathermap.org/data/2.5/weather?q=" + city +
                    "&appid=" + OPENWEATHER_API_KEY + "&units=metric";
            URL url = new URL(urlString);
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            InputStream is = conn.getInputStream();
            Scanner scanner = new Scanner(is).useDelimiter("\\A");
            String result = scanner.hasNext() ? scanner.next() : "";
            JSONObject json = new JSONObject(result);
            String desc = json.getJSONArray("weather").getJSONObject(0).getString("description");
            double temp = json.getJSONObject("main").getDouble("temp");
            return "Weather in " + city + ": " + desc + ", " + temp + "°C";
        } catch (Exception e) {
            return "Could not fetch weather for " + city;
        }
    }

    public static void main(String[] args) {
        launch(args);
    }
}
