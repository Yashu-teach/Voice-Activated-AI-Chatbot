#!/usr/bin/env python3
"""
Voice-Activated Chatbot (Windows + VS Code)
- Voice mode: Uses microphone (requires PyAudio + SpeechRecognition)
- Test mode: Type commands (no microphone needed)
"""

import datetime
import os
import webbrowser
import argparse

# Libraries (install these with pip)
try:
    import speech_recognition as sr # type: ignore
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    import wikipediaapi # type: ignore
except ImportError:
    wikipediaapi = None

# -----------------------
# Setup
# -----------------------
VOICE_RATE = 160
VOICE_VOLUME = 1.0
NOTE_FILE = "notes.txt"

# Initialize TTS
def init_tts():
    if pyttsx3 is None:
        return None
    engine = pyttsx3.init()
    engine.setProperty("rate", VOICE_RATE)
    engine.setProperty("volume", VOICE_VOLUME)
    return engine

TTS_ENGINE = init_tts()

def speak(text):
    """Speak out text or just print if TTS not available"""
    if TTS_ENGINE:
        TTS_ENGINE.say(text)
        TTS_ENGINE.runAndWait()
    else:
        print("[SPEAK]:", text)

# -----------------------
# Greetings
# -----------------------
def wish_me():
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        greet = "Good morning!"
    elif 12 <= hour < 17:
        greet = "Good afternoon!"
    elif 17 <= hour < 22:
        greet = "Good evening!"
    else:
        greet = "Hello!"
    speak(greet + " I am your assistant. How can I help you? Tell me!")

# -----------------------
# Input (Voice or Text)
# -----------------------
def take_command_text():
    return input("Type command: ").strip()

def take_command_voice():
    if sr is None:
        raise RuntimeError("speech_recognition not installed")
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        speak("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
    try:
        return recognizer.recognize_google(audio, language="en-US")
    except:
        speak("Sorry, could not understand.")
        return ""

# -----------------------
# Features
# -----------------------
def get_time():
    return datetime.datetime.now().strftime("%I:%M %p")

def open_site(keyword):
    sites = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "github": "https://github.com"
    }
    url = sites.get(keyword, "https://" + keyword)
    speak(f"Opening {url}")
    webbrowser.open(url)

def search_wiki(query):
    if wikipediaapi is None:
        return "Wikipedia library not installed."
    wiki = wikipediaapi.Wikipedia("en")
    page = wiki.page(query)
    if page.exists():
        return page.summary[:400]
    else:
        return "No results found on Wikipedia."

def write_note(text):
    with open(NOTE_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now()}: {text}\n")
    speak("Note saved.")

# -----------------------
# Command Handler
# -----------------------
def handle_command(cmd):
    cmd = cmd.lower()

    if cmd in ["exit", "quit", "bye"]:
        speak("Goodbye Takecare and Seeyou!")
        return "exit"

    elif "time" in cmd:
        t = get_time()
        speak("The time is " + t)

    elif cmd.startswith("open "):
        site = cmd.replace("open ", "")
        open_site(site)

    elif "wikipedia" in cmd or cmd.startswith("who is") or cmd.startswith("what is"):
        query = cmd.replace("wikipedia", "").replace("who is", "").replace("what is", "").strip()
        result = search_wiki(query)
        speak(result)

    elif cmd.startswith("note:") or cmd.startswith("write note"):
        note = cmd.split(":", 1)[1] if ":" in cmd else cmd.replace("write note", "").strip()
        write_note(note)

    else:
        speak("I can open sites, tell time, search Wikipedia, and write notes.")

# -----------------------
# Main Loop
# -----------------------
def main(test_mode=False):
    wish_me()
    if test_mode:
        speak("Running in test mode. Type commands.")
        while True:
            cmd = take_command_text()
            if handle_command(cmd) == "exit":
                break
    else:
        if sr is None:
            speak("SpeechRecognition not installed. Run with --test.")
            return
        speak("Say something...")
        while True:
            cmd = take_command_voice()
            if handle_command(cmd) == "exit":
                break

# -----------------------
# Run
# -----------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Run with microphone")
    args = parser.parse_args()
    main(test_mode=args.test)
