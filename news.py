import html
import xml.etree.ElementTree as ET

import requests

from helpers import speak


HEADLINES = []
FEEDS = [
    "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
    "https://feeds.bbci.co.uk/news/rss.xml",
]


def _load_headlines():
    global HEADLINES
    headers = {"User-Agent": "Mozilla/5.0"}
    last_error = None
    for url in FEEDS:
        try:
            response = requests.get(url, timeout=15, headers=headers)
            response.raise_for_status()
            root = ET.fromstring(response.content)
            items = []
            for item in root.findall(".//item"):
                title = html.unescape((item.findtext("title") or "").strip())
                link = (item.findtext("link") or "").strip()
                if title:
                    items.append((title, link))
            if items:
                HEADLINES = items[:8]
                return HEADLINES
        except Exception as error:
            last_error = error
            print("News feed failed:", url, error)
    HEADLINES = []
    if last_error:
        print("News lookup failed:", last_error)
    return HEADLINES


def speak_news():
    headlines = _load_headlines()
    if not headlines:
        speak("Sorry sir, I could not fetch the news headlines right now.")
        return

    speak("Here are the latest headlines.")
    for index, (title, _link) in enumerate(headlines):
        speak(title)
        if index != len(headlines) - 1:
            speak("Moving on to the next headline.")
    speak("Those were the top headlines, sir.")


def getNewsUrl():
    if not HEADLINES:
        _load_headlines()
    if HEADLINES and HEADLINES[0][1]:
        return HEADLINES[0][1]
    return "https://timesofindia.indiatimes.com/"


if __name__ == "__main__":
    speak_news()
