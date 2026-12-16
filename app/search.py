import urllib.parse


def build_search_url(description: str) -> str:
    return "https://www.google.com/search?" + urllib.parse.urlencode({"q": description})
