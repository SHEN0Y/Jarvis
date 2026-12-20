import datetime
import json
import os
import shutil
import smtplib
import sys
import urllib.parse
import time

import cv2
import wikipedia

from news import speak_news, getNewsUrl
from OCR import OCR
from helpers import (
    BASE_DIR,
    MEMORY_PATH,
    cpu,
    joke,
    open_url,
    screenshot,
    set_voice,
    speak,
    takeCommand,
    translate,
    weather,
)
from youtube import youtube


def send_email(to, content) -> None:
    sender = os.environ.get("JARVIS_EMAIL", "").strip()
    password = os.environ.get("JARVIS_EMAIL_PASSWORD", "").strip()
    if not sender or not password:
        speak(
            "Email is not configured. Set the JARVIS_EMAIL and JARVIS_EMAIL_PASSWORD environment variables."
        )
        return

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.ehlo()
    server.starttls()
    server.login(sender, password)
    message = f"Subject: Message from JARVIS\n\n{content}"
    server.sendmail(sender, to, message)
    server.close()


def play_music() -> None:
    extensions = {".mp3", ".wav", ".m4a", ".flac", ".wma"}
    folders = [
        os.path.join(os.path.expanduser("~"), "Music"),
        os.path.join(BASE_DIR, "music"),
    ]
    for folder in folders:
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if os.path.splitext(name)[1].lower() in extensions:
                os.startfile(os.path.join(folder, name))
                speak("Playing music")
                return
    speak("I could not find a music file in your Music folder.")


def open_code() -> None:
    code = shutil.which("code") or shutil.which("code.cmd")
    if code:
        os.startfile(code)
        return
    local = os.path.join(
        os.environ.get("LOCALAPPDATA", ""),
        "Programs",
        "Microsoft VS Code",
        "Code.exe",
    )
    if os.path.isfile(local):
        os.startfile(local)
        return
    speak("Visual Studio Code is not installed, or it is not on your PATH.")


def remember(message) -> None:
    with open(MEMORY_PATH, "w", encoding="utf-8") as memory_file:
        memory_file.write(message)


def recall() -> None:
    if not os.path.isfile(MEMORY_PATH):
        speak("I do not remember anything yet.")
        return
    with open(MEMORY_PATH, "r", encoding="utf-8") as memory_file:
        message = memory_file.read().strip()
    if not message:
        speak("I do not remember anything yet.")
    else:
        speak("You told me to remember that " + message)


def person_name(person_id) -> str:
    names_path = os.path.join(BASE_DIR, "Face-Recognition", "names.json")
    names = {}
    if os.path.isfile(names_path):
        with open(names_path, encoding="utf-8") as names_file:
            names = {int(key): value for key, value in json.load(names_file).items()}
    return names.get(person_id, "Sir")


def face_unlock() -> bool:
    trainer_path = os.path.join(BASE_DIR, "Face-Recognition", "trainer", "trainer.yml")
    cascade_path = os.path.join(
        BASE_DIR, "Face-Recognition", "haarcascade_frontalface_default.xml"
    )
    if not os.path.isfile(cascade_path):
        cascade_path = os.path.join(
            cv2.data.haarcascades, "haarcascade_frontalface_default.xml"
        )

    if not os.path.isfile(trainer_path):
        speak("No trained face model found. Starting without face recognition.")
        return True

    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(trainer_path)
    except Exception as error:
        print("Face model failed to load:", error)
        speak("The face model could not be loaded. Starting without face recognition.")
        return True

    face_cascade = cv2.CascadeClassifier(cascade_path)
    if face_cascade.empty():
        speak("The face detector could not be loaded. Starting without face recognition.")
        return True

    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not camera.isOpened():
        camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        speak("I could not open the camera. Starting without face recognition.")
        return True

    camera.set(3, 640)
    camera.set(4, 480)
    speak("Look at the camera. Press escape to skip face recognition.")

    started = time.time()
    recognized_name = None
    while time.time() - started < 25:
        ok, frame = camera.read()
        if not ok:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(60, 60))
        for (x, y, w, h) in faces:
            person_id, confidence = recognizer.predict(gray[y:y + h, x:x + w])
            # Lower confidence is a closer match for this recognizer.
            if confidence < 70:
                recognized_name = person_name(person_id)
                label = recognized_name
                color = (0, 255, 0)
            else:
                label = "unknown"
                color = (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, f"{label} {round(confidence)}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow("JARVIS Face Recognition", frame)
        key = cv2.waitKey(1) & 0xFF
        if recognized_name:
            break
        if key == 27:
            break

    camera.release()
    cv2.destroyAllWindows()

    if recognized_name:
        speak(f"Optical face recognition done. Welcome {recognized_name}.")
        return True

    speak("Face recognition was skipped. You can still use voice commands.")
    return True


class Jarvis:
    def wishMe(self) -> None:
        hour = datetime.datetime.now().hour
        if hour < 12:
            speak("Good Morning SIR")
        elif hour < 18:
            speak("Good Afternoon SIR")
        else:
            speak("Good Evening SIR")

        weather()
        speak("I am JARVIS. Please tell me how can I help you SIR?")

    def execute_query(self, query):
        if not query or query.lower() == "none":
            return
        query = query.lower()

        if "wikipedia" in query:
            speak("Searching Wikipedia.")
            topic = query.replace("wikipedia", "").strip()
            if not topic:
                speak("What should I search on Wikipedia?")
                topic = takeCommand()
            try:
                results = wikipedia.summary(topic, sentences=2, auto_suggest=True)
                speak("According to Wikipedia")
                print(results)
                speak(results)
            except Exception as error:
                print("Wikipedia lookup failed:", error)
                speak("Sorry, I could not find that on Wikipedia.")

        elif "youtube downloader" in query or "download youtube" in query:
            speak("Opening the YouTube downloader.")
            import importlib.util
            downloader_path = os.path.join(BASE_DIR, "youtube_downloader.py")
            spec = importlib.util.spec_from_file_location("youtube_downloader", downloader_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.start_app()

        elif "search youtube" in query or "youtube search" in query:
            speak("What do you want to search on YouTube?")
            youtube(takeCommand())

        elif "open youtube" in query:
            open_url("https://youtube.com")

        elif "open amazon" in query:
            open_url("https://amazon.com")

        elif "open google" in query:
            open_url("https://google.com")

        elif "open stackoverflow" in query or "stack overflow" in query:
            open_url("https://stackoverflow.com")

        elif "github" in query:
            open_url("https://github.com")

        elif "weather" in query or "temperature" in query:
            weather()

        elif "time" in query:
            current = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"Sir, the time is {current}")

        elif "the date" in query or "what day" in query or "today's date" in query or "todays date" in query:
            today = datetime.datetime.now().strftime("%A, %d %B %Y")
            speak(f"Sir, today is {today}")

        elif "cpu" in query or "battery" in query:
            cpu()

        elif "joke" in query:
            joke()

        elif "screenshot" in query:
            speak("Taking a screenshot")
            screenshot()

        elif "play music" in query or "play song" in query:
            play_music()

        elif "location" in query or "map" in query:
            speak("What is the location?")
            location = takeCommand()
            if not location or location.lower() == "none":
                speak("I did not hear a location.")
                return
            url = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(location)
            open_url(url)
            speak("Here is the location " + location)

        elif query.startswith("search") or "search for" in query or "google search" in query:
            topic = query.replace("google search", "").replace("search for", "").replace("search", "").strip()
            if not topic:
                speak("What do you want to search for?")
                topic = takeCommand()
            if not topic or topic.lower() == "none":
                speak("I did not hear a search.")
                return
            url = "https://www.google.com/search?q=" + urllib.parse.quote(topic)
            open_url(url)
            speak("Here is what I found for " + topic)

        elif "your master" in query:
            speak("I run on this computer for you, sir.")

        elif "who made you" in query or "who built you" in query:
            speak("I was built by group 10, and I am running for you now.")

        elif "are you there" in query:
            speak("Yes Sir, at your service")

        elif "your name" in query:
            speak("My name is JARVIS")

        elif "stands for" in query:
            speak("JARVIS stands for JUST A RATHER VERY INTELLIGENT SYSTEM")

        elif "your friend" in query:
            speak("My friends are Google Assistant, Alexa, and Siri")

        elif "open code" in query or "visual studio" in query:
            open_code()

        elif "shutdown" in query:
            speak("Are you sure you want to shut down this computer? Say yes to confirm.")
            answer = takeCommand().lower()
            if "yes" in answer:
                speak("Shutting down.")
                if sys.platform == "win32":
                    os.system("shutdown /s /t 5")
                else:
                    os.system("poweroff")
            else:
                speak("Shutdown cancelled.")

        elif "remember that" in query or "remember this" in query:
            speak("What should I remember, sir?")
            message = takeCommand()
            if not message or message.lower() == "none":
                speak("I did not hear anything to remember.")
                return
            remember(message)
            speak("You told me to remember " + message)

        elif "do you remember" in query or "what do you remember" in query:
            recall()

        elif "sleep" in query or "exit" in query or "quit" in query or "goodbye" in query:
            speak("Goodbye sir.")
            sys.exit()

        elif "dictionary" in query or "meaning of" in query:
            speak("What word should I look up?")
            translate(takeCommand())

        elif "news" in query or "headline" in query:
            speak("Of course sir.")
            speak_news()
            speak("Do you want to open the full story?")
            answer = takeCommand()
            if answer and "yes" in answer.lower():
                speak("Opening the browser.")
                open_url(getNewsUrl())
                speak("You can read the full story in the browser.")
            else:
                speak("No problem sir.")

        elif "voice" in query:
            set_voice(female=("female" in query or "friday" in query))
            speak("Hello Sir, I have switched my voice. How is it?")

        # elif "email" in query:
        #     try:
        #         recipient = os.environ.get("JARVIS_EMAIL_TO", "").strip()
        #         if not recipient:
        #             speak("Who should I send the email to? Please type the address in the terminal.")
        #             print("Recipient email: ", end="", flush=True)
        #             recipient = input().strip()
        #         if not recipient:
        #             speak("I do not have an email address.")
        #             return
        #         speak("What should I say?")
        #         content = takeCommand()
        #         if not content or content.lower() == "none":
        #             speak("I did not hear a message.")
        #             return
        #         send_email(recipient, content)
        #         if os.environ.get("JARVIS_EMAIL") and os.environ.get("JARVIS_EMAIL_PASSWORD"):
        #             speak("Email has been sent.")
        #     except Exception as error:
        #         print("Email failed:", error)
        #         speak("Sorry sir, I am not able to send email at the moment.")

        elif "read text" in query or "ocr" in query or "scan text" in query:
            speak("Showing the camera. Press Q to stop reading text.")
            OCR()

        else:
            speak("Sorry, I did not understand that command.")


def wakeUpJARVIS():
    bot = Jarvis()
    bot.wishMe()
    while True:
        query = takeCommand()
        bot.execute_query(query)


if __name__ == "__main__":
    face_unlock()
    wakeUpJARVIS()
