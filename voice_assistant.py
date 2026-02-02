import pyttsx3
import speech_recognition as sr
import os
import requests
import openai
import wikipedia
import sympy as sp
import pywhatkit as kit
import psutil
import subprocess

# Initialize Text-to-Speech
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

# Load OpenAI API Key Securely
openai.api_key = os.getenv("OPENAI_API_KEY")

# Speak Function
def speak(text):
    engine.say(text)
    engine.runAndWait()

# Listen Function
def take_command():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        recognizer.pause_threshold = 1
        recognizer.dynamic_energy_threshold = True
        audio = recognizer.listen(source)

    try:
        command = recognizer.recognize_google(audio).lower()
        print(f"You said: {command}")
        return command
    except sr.UnknownValueError:
        print("Sorry, I could not understand.")
        return ""
    except sr.RequestError:
        print("Could not request results, check internet connection.")
        return ""

# Open System Applications
def open_application(command):
    apps = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "command prompt": "cmd.exe"
    }
    for key in apps:
        if key in command:
            speak(f"Opening {key}")
            subprocess.Popen(apps[key])

# Close Applications
def close_application(app_name):
    for process in psutil.process_iter():
        try:
            if app_name.lower() in process.name().lower():
                process.terminate()
                speak(f"Closed {app_name}")
                return
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    speak(f"Could not find {app_name} running.")

# File Management Functions
def create_file(filename):
    with open(filename, 'w') as f:
        speak(f"File {filename} created successfully")

def rename_file(old_name, new_name):
    os.rename(old_name, new_name)
    speak(f"Renamed {old_name} to {new_name}")

def open_file(filepath):
    os.startfile(filepath)
    speak(f"Opened {filepath}")

def close_file(file_name):
    close_application(file_name)

# Play & Stop YouTube Videos
def play_music():
    speak("What song would you like to play?")
    song = take_command()
    if song:
        speak(f"Playing {song} on YouTube")
        kit.playonyt(song)

def stop_music():
    close_application("chrome")
    speak("Stopped playing music")

# Open & Close Web Applications
def open_website(site):
    os.system(f"start https://www.{site}.com")
    speak(f"Opened {site}")

def close_website():
    close_application("chrome")

# Answering Questions
def get_wikipedia_info(query):
    try:
        return wikipedia.summary(query, sentences=2)
    except wikipedia.exceptions.DisambiguationError as e:
        return f"Multiple results found: {', '.join(e.options[:5])}."
    except wikipedia.exceptions.PageError:
        return "No information found."

def solve_math_expression(expression):
    try:
        result = sp.sympify(expression)
        return str(result)
    except Exception:
        return "Sorry, I couldn't solve that."

def process_command(command):
    if "open" in command:
        if "youtube" in command or "google" in command:
            site = "youtube" if "youtube" in command else "google"
            open_website(site)
        else:
            open_application(command)

    elif "close" in command:
        if "youtube" in command or "google" in command:
            close_website()
        else:
            app_name = command.replace("close", "").strip()
            close_application(app_name)

    elif "play music" in command:
        play_music()

    elif "stop music" in command:
        stop_music()

    elif "create file" in command:
        speak("What should be the file name?")
        filename = take_command()
        if filename:
            create_file(filename + ".txt")

    elif "rename file" in command:
        speak("What is the current file name?")
        old_name = take_command()
        speak("What should be the new file name?")
        new_name = take_command()
        if old_name and new_name:
            rename_file(old_name + ".txt", new_name + ".txt")

    elif "open file" in command:
        speak("Which file should I open?")
        filename = take_command()
        if filename:
            open_file(filename + ".txt")

    elif "close file" in command:
        speak("Which file should I close?")
        filename = take_command()
        if filename:
            close_file(filename + ".txt")

    elif "tell me about" in command:
        speak("What topic would you like to know about?")
        topic = take_command()
        if topic:
            info = get_wikipedia_info(topic)
            speak(info)

    elif "calculate" in command:
        speak("What calculation would you like to perform?")
        expression = take_command()
        if expression:
            result = solve_math_expression(expression)
            speak(f"The result is {result}")

    elif "exit" in command or "stop" in command:
        speak("Goodbye!")
        exit()

    else:
        speak("Sorry, I didn't understand that.")

# Main Function
def main():
    speak("Hello, I am your assistant. How can I help you?")
    while True:
        command = take_command()
        if command:
            process_command(command)

if __name__ == "__main__":
    main()