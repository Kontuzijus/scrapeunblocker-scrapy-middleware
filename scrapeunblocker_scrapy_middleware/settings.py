import os
from importlib.util import find_spec

BOT_NAME = "scrapeunblocker_scrapy_middleware"

SPIDER_MODULES = ["scrapeunblocker_scrapy_middleware.spiders"]
NEWSPIDER_MODULE = "scrapeunblocker_scrapy_middleware.spiders"

# Obey robots.txt rules (Set to False for scraping heavily protected sites)
ROBOTSTXT_OBEY = False

# ScrapeUnblocker API Key - Get yours at https://scrapeunblocker.com
# Set it in your environment variables or replace the string below.
SU_KEY = os.getenv("SU_KEY", "your_scrapeunblocker_api_key_here")

# Configure maximum concurrent requests performed by Scrapy (default: 16)
CONCURRENT_REQUESTS = 4

# Enable or disable downloader middlewares
DOWNLOADER_MIDDLEWARES = {
   "scrapeunblocker_scrapy_middleware.middlewares.ScrapeUnblockerMiddleware": 543,
}

# Set settings whose default value is deprecated to a future-proof value
REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
