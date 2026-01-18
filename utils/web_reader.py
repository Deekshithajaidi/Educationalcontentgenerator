import requests
from bs4 import BeautifulSoup


def extract_text_from_website(url):
    """
    Extracts main readable text from a webpage.
    """
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove scripts and styles
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator=" ")

    # Clean whitespace
    text = " ".join(text.split())

    return text
