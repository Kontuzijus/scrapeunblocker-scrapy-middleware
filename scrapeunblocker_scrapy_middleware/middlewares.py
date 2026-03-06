import logging
import requests
from scrapy.http import HtmlResponse

logger = logging.getLogger(__name__)

class ScrapeUnblockerMiddleware:
    """
    Middleware that bypasses anti-bot protections using ScrapeUnblocker.
    It intercepts the request and uses the ScrapeUnblocker API to retrieve
    the page source, circumventing Captchas, Cloudflare, PerimeterX, etc.
    """
    API_URL = "https://api.scrapeunblocker.com/getPageSource"

    @classmethod
    def from_crawler(cls, crawler):
        su_key = crawler.settings.get("SU_KEY")
        return cls(su_key=su_key)

    def __init__(self, su_key):
        self.su_key = su_key

    def process_request(self, request, spider):
        # Skip API if disabled via meta flag
        if request.meta.get("disable_unblocker"):
            return None

        if not self.su_key or self.su_key == "your_scrapeunblocker_api_key_here":
            spider.logger.warning("SU_KEY not configured! ScrapeUnblocker will not be used.")
            return None

        spider.logger.info(f"Routing request through ScrapeUnblocker: {request.url}")
        
        querystring = {"url": request.url}
        headers = {"x-scrapeunblocker-key": self.su_key}

        try:
            # Note: For production with high concurrency, you may want to use Scrapy's
            # native Request with a proxy, or an async HTTP client instead of blocking requests.
            # But this works perfectly for simplicity and demonstration!
            resp = requests.post(self.API_URL, headers=headers, params=querystring, timeout=60)
            
            if resp.status_code == 200:
                spider.logger.info(f"Successfully fetched {request.url} via ScrapeUnblocker")
                return HtmlResponse(
                    url=request.url,
                    body=resp.text.encode("utf-8", errors="ignore"),
                    encoding="utf-8",
                    status=resp.status_code,
                    request=request,
                )
            else:
                spider.logger.warning(f"ScrapeUnblocker returned status {resp.status_code}: {resp.text}")
                return None
                
        except Exception as e:
            spider.logger.error(f"Failed to fetch via ScrapeUnblocker: {e}")
            return None
