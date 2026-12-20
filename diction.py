import json
import os
from difflib import get_close_matches

from helpers import speak, takeCommand

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "data.json"), encoding="utf-8") as dictionary_file:
    data = json.load(dictionary_file)


def _definition(value) -> str:
    if isinstance(value, list):
        return ". ".join(str(item) for item in value[:2])
    return str(value)


def translate(word):
    word = (word or "").lower().strip()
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


if __name__ == "__main__":
    speak("What word should I look up?")
    translate(takeCommand())
