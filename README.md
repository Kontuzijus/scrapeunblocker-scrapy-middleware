# ScrapeUnblocker Scrapy Example

This repository is a completely functional example demonstrating how to integrate **[ScrapeUnblocker](https://scrapeunblocker.com/)** with a Python Scrapy project to scrape highly protected websites seamlessly. 

In this example, we scrape car listings directly from `autoscout24.com`. By routing our requests through the **ScrapeUnblocker API**, we bypass heavily protected anti-bot measures (like Cloudflare, PerimeterX, Datadome, Captchas, etc.) without needing proxies, manual headers, or browser automation overhead like Playwright or Selenium.

## 🚀 Features

- **Ready-to-use Scrapy Project** with no extra database setup required.
- **Combined Spider:** Producer (listing search results) and Consumer (individual car details) logic are combined into one standalone `autoscout24` spider.
- **`ScrapeUnblockerMiddleware`**: A custom downloader middleware that intercepts standard Scrapy requests, forwards them to the ScrapeUnblocker API, and processes the HTML response seamlessly back into Scrapy.
- **Data extraction**: Full parsing of JSON-LD, Next.js hydration data, and standard HTML elements to output comprehensive car details.

## ⚙️ Prerequisites

1. **Python 3.8+**
2. **Scrapy**
3. **Requests library**

Install the dependencies:

```bash
pip install scrapy requests
```

## 🔑 Configuration

To start scraping, you'll need a **ScrapeUnblocker API Key**. 
You can grab one at [ScrapeUnblocker](https://scrapeunblocker.com/).

You can set up the key in two ways:

1. **As an Environment Variable:**
   ```bash
   export SU_KEY="your_api_key_here"
   ```

2. **In `scrapeunblocker_scrapy_middleware/settings.py`:**
   Modify the `SU_KEY` variable directly:
   ```python
   SU_KEY = "your_api_key_here"
   ```

## 🛠️ Usage

To run the scraper and output the parsed items to a JSON file:

```bash
scrapy crawl autoscout24 -O cars.json
```

Scrapy will load, the `ScrapeUnblockerMiddleware` will kick in, and you will see items safely extracted without being blocked or receiving CAPTCHA challenges.

## 📂 Project Structure

- `scrapeunblocker_scrapy_middleware/middlewares.py` - Contains the `ScrapeUnblockerMiddleware` which passes the target URL and API Key directly to the `getPageSource` endpoint.
- `scrapeunblocker_scrapy_middleware/spiders/autoscout24.py` - The core spider demonstrating scraping pagination on `autoscout24.com` and fetching details of individual items.
- `scrapeunblocker_scrapy_middleware/settings.py` - Scrapy configuration showing how to hook up the middleware securely.
