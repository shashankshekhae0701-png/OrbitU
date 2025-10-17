import sys
import threading
import subprocess
import datetime
import tkinter as tk
import requests
import difflib
import webbrowser

import speech_recognition as sr
import pyttsx3
import pywhatkit
import wikipedia
import pyjokes
from plyer import notification
from googleapiclient.discovery import build

# ---------------- Speech Engine ----------------
engine = pyttsx3.init()
history_widget = None  # Will be set in GUI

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
            listener.adjust_for_ambient_noise(source, duration=2)
            voice = listener.listen(source, timeout=8, phrase_time_limit=12)
            command = listener.recognize_google(voice, language="en-IN")
            command = command.lower().strip()
            add_to_history("User (voice)", command)
            print("Recognized command:", repr(command))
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
        api_key = "4df3573a5addc1350dff945d0248873f"
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"The weather in {city} is {desc} with {temp}°C."
    except Exception:
        return "I couldn't fetch the weather right now."

def get_news():
    try:
        api_key = "b57ce660963c42f5a82ff8743b673ae6"
        url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={api_key}"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        articles = response.json().get("articles", [])
        headlines = [a["title"] for a in articles[:3]]
        return "Here are the top headlines: " + "; ".join(headlines)
    except Exception:
        return "I couldn't fetch the news right now."

# ---------------- Google Search Fallback ----------------
def fetch_info(query: str) -> str:
    """Fetch info from Wikipedia; fallback to Google Custom Search or browser."""
    try:
        # Wikipedia first
        return wikipedia.summary(query, sentences=2)
    except (wikipedia.DisambiguationError, wikipedia.PageError):
        print("Wikipedia page not found or ambiguous, falling back to Google...")
    except Exception as e:
        print("Wikipedia Error:", e)

    # Google Custom Search fallback
    try:
        api_key = "AIzaSyAbGW6uoLIorZr986Ep51JaDYvP2I7js0I"
        cx = "d0086bcfd74c74827"
        service = build("customsearch", "v1", developerKey=api_key)
        res = service.cse().list(q=query, cx=cx, num=3).execute()
        if "items" in res:
            snippets = [item["snippet"] for item in res["items"]]
            summary = " ".join(snippets).replace("\n", " ")
            return summary[:500] + "..." if len(summary) > 500 else summary
    except Exception as e:
        print("Google Search API Error:", e)

    # Browser fallback if both fail
    webbrowser.open(f"https://www.google.com/search?q={query}")
    return "I couldn't fetch info via Wikipedia or Google API, so I opened a Google search page for you."

# ---------------- Thread Helper ----------------
def threaded_talk(func, *args):
    """Run a function in a thread and speak its result."""
    threading.Thread(target=lambda: talk(func(*args)), daemon=True).start()

# ---------------- Assistant Logic ----------------
def process_command(command: str):
    if not command:
        return

    command = command.lower().strip()

    # Play song
    if command.startswith('play '):
        song = command.replace('play', '', 1).strip()
        if song:
            talk('Playing ' + song)
            threading.Thread(target=lambda: pywhatkit.playonyt(song), daemon=True).start()
        else:
            talk("Please say the song name after 'play'.")

    # Time
    elif 'time' in command:
        now = datetime.datetime.now().strftime('%I:%M %p')
        talk('Current time is ' + now)

    # Wikipedia / Google Info
    elif command.startswith('who is') or command.startswith('what is'):
        topic = command.replace('who is', '', 1).replace('what is', '', 1).strip()
        if topic:
            threaded_talk(fetch_info, topic)
        else:
            talk("Please say the topic after 'who is' or 'what is'.")

    # Joke
    elif 'joke' in command:
        talk(pyjokes.get_joke())

    # Reminder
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

    # Factorial
    elif command.startswith('factorial'):
        try:
            number = int(command.replace('factorial', '', 1).strip())
            talk(f"Calculating factorial of {number} using Java.")
            threading.Thread(target=lambda: run_java_math("factorial", number), daemon=True).start()
        except ValueError:
            talk("Please say a valid number after factorial.")

    # Fibonacci
    elif command.startswith('fibonacci'):
        try:
            number = int(command.replace('fibonacci', '', 1).strip())
            talk(f"Calculating fibonacci of {number} using Java.")
            threading.Thread(target=lambda: run_java_math("fibonacci", number), daemon=True).start()
        except ValueError:
            talk("Please say a valid number after fibonacci.")

    # Weather
    elif command.startswith("weather"):
        city = command.replace("weather", "", 1).strip() or "Delhi"
        threaded_talk(get_weather, city)

    # News
    elif "news" in command:
        threaded_talk(get_news)

    # Search Google
    elif command.startswith("search "):
        query = command.replace("search", "", 1).strip()
        if query:
            talk(f"Searching Google for {query}")
            threading.Thread(target=lambda: pywhatkit.search(query), daemon=True).start()
        else:
            talk("Please say what you want to search after 'search'.")

    # Exit
    elif any(word in command for word in ['exit', 'quit', 'stop']):
        talk("Goodbye! Shutting down OrbitU.")
        sys.exit(0)

    # Fuzzy match suggestion
    else:
        known_commands = ['play', 'time', 'who is', 'what is', 'joke', 'reminder',
                          'factorial', 'fibonacci', 'weather', 'news', 'search']
        first_word = command.split()[0] if command.split() else ''
        suggestion = difflib.get_close_matches(first_word, known_commands, n=1, cutoff=0.6)
        if suggestion:
            talk(f"I didn’t understand that. Did you mean '{suggestion[0]}'?")
        else:
            talk("I didn’t understand. You can ask me things like "
                 "'play song name', 'tell me a joke', 'weather Delhi', or 'news'.")

# ---------------- Run OrbitU ----------------
def run_orbitu_once():
    command = take_command()
    process_command(command)

def run_orbitu_gui_once():
    threading.Thread(target=run_orbitu_once, daemon=True).start()

# ---------------- Tkinter GUI ----------------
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
