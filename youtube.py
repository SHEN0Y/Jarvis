import urllib.parse

from helpers import open_url


def youtube(textToSearch):
    if not textToSearch or textToSearch.lower() == "none":
        return
    query = urllib.parse.quote(textToSearch)
    url = "https://www.youtube.com/results?search_query=" + query
    open_url(url)


if __name__ == "__main__":
    youtube("jarvis assistant")
