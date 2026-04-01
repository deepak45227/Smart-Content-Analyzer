from scraper.static_scraper import StaticScraper
from scraper.dynamic_scraper import DynamicScraper
from tenacity import RetryError
from httpx import ConnectError, HTTPStatusError


class SmartScraper:

    def __init__(self):
        self.static = StaticScraper()
        self.dynamic = DynamicScraper()

    async def scrape(self, url: str):
        try:
            html = await self.static.fetch(url)

            if html and len(html) > 1500:
                print("USED STATIC SCRAPER FOR:", url)
                return html ,"static scraper"

        except HTTPStatusError as e:
            if e.response.status_code == 403:
                print("STATIC BLOCKED (403). Switching to Selenium:", url)
            else:
                raise Exception(f"HTTP error: {str(e)}")

        except RetryError:
            print("STATIC RETRY FAILED. Switching to Selenium:", url)

        except ConnectError:
            raise Exception("Unable to connect to the website.")

        except Exception as e:
            print("STATIC FAILED. Switching to Selenium:", str(e))

        try:
            html = await self.dynamic.fetch(url)
            print("USED DYNAMIC SCRAPER FOR:", url)
        
            if not html or len(html) < 1000:
                raise Exception("Dynamic scraper returned empty or blocked page")
        
            return html , "dynamic scraper"
        
        except Exception as e:
            print("DYNAMIC SCRAPER ERROR:", repr(e))
            raise Exception(f"Dynamic scraping failed: {str(e)}")