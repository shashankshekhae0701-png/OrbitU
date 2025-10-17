import sys
import threading
import subprocess
import datetime
import tkinter as tk

import speech_recognition as sr
import pyttsx3
import pywhatkit
import wikipedia
import pyjokes
from plyer import notification

# ---------------- Speech Engine ----------------
engine = pyttsx3.init()

def talk(text: str):
    """Convert text to speech and print to console."""
    print(f"OrbitU: {text}")
    engine.say(text)
    engine.runAndWait()

# ---------------- Voice Input ----------------
def take_command() -> str:
    """Listen to user command and return as lowercase text."""
    listener = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Listening...")
            listener.adjust_for_ambient_noise(source, duration=1)
            voice = listener.listen(source, timeout=6, phrase_time_limit=8)
            command = listener.recognize_google(voice)
            command = command.lower().strip()
            print(f"User said: {command}")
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
    """Call Java MathModule with operation + number via subprocess."""
    try:
        # If MathModule.class is in another folder, add: ["-cp", "path/to/classes"]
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

    elif any(word in command for word in ['exit', 'quit', 'stop']):
        talk("Goodbye! Shutting down OrbitU.")
        sys.exit(0)

    elif 'whatsapp' in command:
        talk("Who should I send the message to?")
        talk("This feature is available in the full pywhatkit implementation.")

    else:
        talk("I did not understand. Please repeat.")

def run_orbitu_once():
    """Listen once and process a single command (CLI mode for Java GUI)."""
    command = take_command()
    process_command(command)

# ---------------- Tkinter GUI (optional) ----------------
def run_orbitu_gui_once():
    """Used by the Tkinter button to avoid blocking the UI."""
    threading.Thread(target=run_orbitu_once, daemon=True).start()

def start_gui():
    root = tk.Tk()
    root.title("OrbitU Assistant")
    root.geometry("360x260")

    label = tk.Label(root, text="OrbitU Voice Assistant", font=("Arial", 14))
    label.pack(pady=20)

    button = tk.Button(root, text="Start Listening", command=run_orbitu_gui_once)
    button.pack(pady=20)

    root.mainloop()

# ---------------- Entry ----------------
if __name__ == "__main__":
    # If called as: python orbitu.py listen  -> run one-shot listening (for Java GUI)
    if len(sys.argv) > 1 and sys.argv[1].lower() == "listen":
        run_orbitu_once()
    else:
        # Normal desktop usage with Tkinter UI
        start_gui()
