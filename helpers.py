import os
import json
import webbrowser
from datetime import datetime
from difflib import get_close_matches
from sys import platform

import pyttsx3
import pyautogui
import psutil
import pyjokes
import speech_recognition as sr
import requests


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data.json")
MEMORY_PATH = os.path.join(BASE_DIR, "data.txt")
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")

engine = pyttsx3.init()
voices = engine.getProperty("voices") or []
if voices:
    engine.setProperty("voice", voices[0].id)

with open(DATA_PATH, encoding="utf-8") as dictionary_file:
    data = json.load(dictionary_file)

_browser_name = None


def speak(audio) -> None:
    engine.say(audio)
    engine.runAndWait()


def set_voice(female=False) -> None:
    available = engine.getProperty("voices") or []
    if not available:
        speak("No text to speech voices are installed.")
        return
    index = 1 if female and len(available) > 1 else 0
    engine.setProperty("voice", available[index].id)


def _register_browser():
    global _browser_name
    if _browser_name is not None:
        return _browser_name

    candidates = []
    if platform == "win32":
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        ]
    elif platform == "darwin":
        candidates = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    else:
        candidates = ["/usr/bin/google-chrome", "/usr/bin/chromium-browser", "/usr/bin/chromium"]

    for candidate in candidates:
        if os.path.isfile(candidate):
            webbrowser.register(
                "jarvis-browser", None, webbrowser.BackgroundBrowser(candidate)
            )
            _browser_name = "jarvis-browser"
            return _browser_name

    _browser_name = ""
    return _browser_name


def open_url(url) -> None:
    browser = _register_browser()
    if browser:
        webbrowser.get(browser).open_new_tab(url)
    else:
        webbrowser.open_new_tab(url)


def screenshot() -> None:
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    filename = datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png")
    path = os.path.join(SCREENSHOT_DIR, filename)
    pyautogui.screenshot().save(path)
    speak("Screenshot saved")
    print(path)


def cpu() -> None:
    usage = str(psutil.cpu_percent(interval=0.5))
    speak("CPU is at " + usage + " percent")

    battery = psutil.sensors_battery()
    if battery is None:
        speak("Battery status is not available on this machine")
    else:
        speak("Battery is at " + str(battery.percent) + " percent")


def joke() -> None:
    jokes = pyjokes.get_jokes()
    if not jokes:
        speak("I could not find a joke right now")
        return
    for joke_text in jokes[:3]:
        speak(joke_text)


def takeCommand() -> str:
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.pause_threshold = 1
            recognizer.energy_threshold = 494
            recognizer.adjust_for_ambient_noise(source, duration=0.6)
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)
    except Exception as error:
        print("Microphone error:", error)
        print("Say that again please...")
        return "None"

    try:
        print("Recognizing..")
        query = recognizer.recognize_google(audio, language="en-in")
        print(f"User said: {query}\n")
    except Exception:
        print("Say that again please...")
        return "None"
    return query


def weather():
    try:
        latitude, longitude = 28.9845, 77.7064
        try:
            import geocoder
            location = geocoder.ip("me")
            if location.latlng:
                latitude, longitude = location.latlng[0], location.latlng[1]
        except Exception as error:
            print("Location lookup failed:", error)

        api_url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={latitude}&longitude={longitude}"
            "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"
        )
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        current = response.json().get("current", {})

        descriptions = {
            0: "clear sky",
            1: "mainly clear",
            2: "partly cloudy",
            3: "overcast",
            45: "fog",
            48: "fog",
            51: "light drizzle",
            61: "light rain",
            63: "rain",
            65: "heavy rain",
            71: "light snow",
            80: "rain showers",
            95: "thunderstorm",
        }
        temp = current.get("temperature_2m")
        windspeed = current.get("wind_speed_10m")
        humidity = current.get("relative_humidity_2m")
        summary = descriptions.get(current.get("weather_code"), "current conditions")

        speak(f"Latitude {round(latitude, 2)}, longitude {round(longitude, 2)}")
        speak(f"The weather is {summary}")
        if temp is not None:
            speak(f"Temperature is {temp} degree celsius")
        if windspeed is not None:
            speak(f"Wind speed is {windspeed} kilometres per hour")
        if humidity is not None:
            speak(f"Humidity is {humidity} percent")
    except Exception as error:
        print("Weather lookup failed:", error)
        speak("Sorry, I could not fetch the weather right now.")


def _definition(value) -> str:
    if isinstance(value, list):
        return ". ".join(str(item) for item in value[:2])
    return str(value)


def translate(word):
    word = word.lower().strip()
    if not word or word == "none":
        speak("I did not hear a word to look up.")
        return
    if word in data:
        speak(_definition(data[word]))
    elif len(get_close_matches(word, data.keys())) > 0:
        suggestion = get_close_matches(word, data.keys())[0]
        speak("Did you mean " + suggestion + " instead? Respond with yes or no.")
        answer = takeCommand().lower()
        if "yes" in answer:
            speak(_definition(data[suggestion]))
        elif "no" in answer:
            speak("That word is not in the dictionary. Please check the spelling.")
        else:
            speak("I did not understand your entry.")
    else:
        speak("That word is not in the dictionary. Please double check it.")
