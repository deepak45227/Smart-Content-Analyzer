from bs4 import BeautifulSoup


class HTMLParser:

    def parse(self, html: str, base_url: str = None):
        soup = BeautifulSoup(html, "lxml")

        # Remove unwanted tags
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        links = []
        if base_url:
            for a in soup.find_all("a", href=True):
                links.append(a["href"])

        return {
            "text": text,
            "links": links
        }

    def extract_text(self, html: str):
        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)

    def extract_links(self, html: str):
        soup = BeautifulSoup(html, "lxml")
        return [a["href"] for a in soup.find_all("a", href=True)]