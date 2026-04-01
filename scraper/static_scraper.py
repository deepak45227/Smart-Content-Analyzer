import httpx
from fake_useragent import UserAgent
from tenacity import retry, stop_after_attempt, wait_exponential
from scraper.proxy_manager import ProxyManager

class StaticScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.proxy_manager = ProxyManager()

    @retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=8),
    reraise=True
     )
    async def fetch(self, url: str) -> str:
      try:
        headers = {
            "User-Agent": self.ua.random,
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.text

      except Exception as e:
        print("REAL ERROR:", repr(e))
        raise e