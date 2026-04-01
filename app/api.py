
from fastapi import FastAPI, HTTPException
from scraper.base import SmartScraper
from scraper.parser import HTMLParser
from scraper.utils import is_valid_url

app = FastAPI()

@app.post("/scrape")
async def scrape(url: str):

    if not is_valid_url(url):
        raise HTTPException(status_code=400, detail="Invalid URL")

    scraper = SmartScraper()
    parser = HTMLParser()

    html = await scraper.scrape(url)
    text = parser.extract_text(html)

    return {"length": len(text)}