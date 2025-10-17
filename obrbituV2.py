import sys
import threading
import subprocess
import datetime
import tkinter as tk
import requests

import speech_recognition as sr
import pyttsx3
import pywhatkit
import wikipedia
import pyjokes
from plyer import notification

# ---------------- Speech Engine ----------------
engine = pyttsx3.init()
history_widget = None  # will be set in GUI

def add_to_history(speaker: str, text: str):
    """Append messages to chat history widget."""
    global history_widget
    if history_widget:
        history_widget.config(state="normal")
        history_widget.insert(tk.END, f"{speaker}: {text}\n")
        history_widget.config(state="disabled")
        history_widget.see(tk.END)
    else:
        print(f"{speaker}: {text}")

def talk(text: str):
    """Speak + log response."""
    add_to_history("OrbitU", text)
    engine.say(text)
    engine.runAndWait()

# ---------------- Voice Input ----------------
def take_command() -> str:
    """Listen for voice input."""
    listener = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            add_to_history("OrbitU", "Listening...")
            listener.adjust_for_ambient_noise(source, duration=1)
            voice = listener.listen(source, timeout=6, phrase_time_limit=8)
            command = listener.recognize_google(voice)
            command = command.lower().strip()
            add_to_history("User (voice)", command)
            return command
    except sr.UnknownValueError:
        talk("Sorry, I didn’t catch that.")
        return ""
    except sr.RequestError:
        talk("Speech service is unavailable.")
        return ""
    except Exception as e:
        print("Error:", e)
        return ""

# ---------------- Java Math Module ----------------
def run_java_math(operation: str, number: int):
    try:
        output = subprocess.check_output(
            ["java", "MathModule", operation, str(number)],
            text=True
        )
        result = output.strip()
        talk(f"The result is {result}")
    except FileNotFoundError:
        talk("Java is not installed or not on PATH.")
    except subprocess.CalledProcessError as e:
        print("Java error:", e.output)
        talk("There was an error running the Java math module.")
    except Exception as e:
        print("Error running Java math:", e)
        talk("Error running the Java math module.")

# ---------------- Internet Features ----------------
def get_weather(city="Delhi"):
    try:
        api_key = "4df3573a5addc1350dff945d0248873f"  # replace with your key
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        response = requests.get(url)
        data = response.json()
        if data["cod"] != 200:
            return "City not found."
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"The weather in {city} is {desc} with {temp}°C."
    except Exception:
        return "I couldn't fetch the weather right now."

def get_news():
    try:
        api_key = "b57ce660963c42f5a82ff8743b673ae6"  # replace with your key
        url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={api_key}"
        response = requests.get(url)
        articles = response.json().get("articles", [])
        headlines = [a["title"] for a in articles[:3]]
        return "Here are the top headlines: " + "; ".join(headlines)
    except Exception:
        return "I couldn't fetch the news right now."

# ---------------- Assistant Logic ----------------
def process_command(command: str):
    if not command:
        return

    if command.startswith('play '):
        song = command.replace('play', '', 1).strip()
        if song:
            talk('Playing ' + song)
            pywhatkit.playonyt(song)
        else:
            talk("Please say the song name after 'play'.")

    elif 'time' in command:
        now = datetime.datetime.now().strftime('%I:%M %p')
        talk('Current time is ' + now)

    elif command.startswith('who is') or command.startswith('what is'):
        try:
            person = command.replace('who is', '', 1).replace('what is', '', 1).strip()
            if not person:
                talk("Please say the topic after 'who is' or 'what is'.")
                return
            info = wikipedia.summary(person, sentences=1)
            talk(info)
        except Exception:
            talk("I couldn't find information on that.")

    elif 'joke' in command:
        talk(pyjokes.get_joke())

    elif 'reminder' in command:
        talk("What should I remind you about?")
        reminder_text = take_command()
        if reminder_text:
            talk("Reminder set.")
            notification.notify(
                title="OrbitU Reminder",
                message=reminder_text,
                timeout=5
            )

    elif command.startswith('factorial'):
        try:
            number = int(command.replace('factorial', '', 1).strip())
            talk(f"Calculating factorial of {number} using Java.")
            run_java_math("factorial", number)
        except ValueError:
            talk("Please say a valid number after factorial.")

    elif command.startswith('fibonacci'):
        try:
            number = int(command.replace('fibonacci', '', 1).strip())
            talk(f"Calculating fibonacci of {number} using Java.")
            run_java_math("fibonacci", number)
        except ValueError:
            talk("Please say a valid number after fibonacci.")

    elif command.startswith("weather"):
        city = command.replace("weather", "", 1).strip()
        if not city:
            city = "Delhi"
        talk(get_weather(city))

    elif "news" in command:
        talk(get_news())

    elif command.startswith("search "):
        query = command.replace("search", "", 1).strip()
        if query:
            talk(f"Searching Google for {query}")
            pywhatkit.search(query)

    elif any(word in command for word in ['exit', 'quit', 'stop']):
        talk("Goodbye! Shutting down OrbitU.")
        sys.exit(0)

    else:
        talk("I did not understand. Please repeat.")

def run_orbitu_once():
    command = take_command()
    process_command(command)

# ---------------- Tkinter GUI ----------------
def run_orbitu_gui_once():
    threading.Thread(target=run_orbitu_once, daemon=True).start()

def start_gui():
    global history_widget
    root = tk.Tk()
    root.title("OrbitU Assistant")
    root.geometry("420x400")

    label = tk.Label(root, text="OrbitU Voice Assistant", font=("Arial", 14))
    label.pack(pady=10)

    history_widget = tk.Text(root, height=15, width=50, wrap="word")
    history_widget.pack(pady=5)
    history_widget.config(state="disabled")

    button_voice = tk.Button(root, text="🎤 Start Listening", command=run_orbitu_gui_once)
    button_voice.pack(pady=5)

    entry = tk.Entry(root, width=40)
    entry.pack(pady=5)

    def submit_text():
        command = entry.get().strip().lower()
        if command:
            add_to_history("User (text)", command)
            process_command(command)
            entry.delete(0, tk.END)

    button_text = tk.Button(root, text="➡️ Submit Text", command=submit_text)
    button_text.pack(pady=5)

    root.bind('<Return>', lambda event: submit_text())

    root.mainloop()

# ---------------- Entry ----------------
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].lower() == "listen":
        run_orbitu_once()
    else:
        start_gui()
