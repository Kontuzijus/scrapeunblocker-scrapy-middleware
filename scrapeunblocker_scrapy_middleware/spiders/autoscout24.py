import json
import re
import scrapy
from json import JSONDecodeError

class Autoscout24Spider(scrapy.Spider):
    name = "autoscout24"
    allowed_domains = ["autoscout24.com", "www.autoscout24.com"]
    
    # Start URL: Used to fetch the first search page of car listings.
    # We focus on private and dealer listings to show versatility.
    start_urls = [
        "https://www.autoscout24.com/lst?atype=C&cy=D%2CA%2CB%2CE%2CF%2CI%2CL%2CNL&damaged_listing=exclude&desc=1&powertype=kw&sort=age&source=homepage_search-mask&ustate=N%2CU",
    ]
    
    base_urls = [
        "https://www.autoscout24.com/lst?atype=C&cy=D%2CA%2CB%2CE%2CF%2CI%2CL%2CNL&damaged_listing=exclude&desc=1&page={}&powertype=kw&sort=age&source=homepage_search-mask&ustate=N%2CU",
    ]

    custom_settings = {
        "DOWNLOAD_DELAY": 0.2,
        "CONCURRENT_REQUESTS": 8,
    }

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url,
                callback=self.parse,
                meta={
                    "page": 1,
                    "base_url": url.replace("&page={}", "") + "&page={}" if "{}" not in url else url,
                },
            )

    def parse(self, response):
        """
        Parses the search results page.
        Extracts listing URLs and handles pagination.
        """
        raw_json = response.xpath('//script[@id="__NEXT_DATA__"]/text()').get()

        if not raw_json:
            self.logger.warning(f"No NEXT_DATA found on {response.url}")
            return

        try:
            json_data = json.loads(raw_json)
        except JSONDecodeError:
            self.logger.error(f"Failed to decode JSON on {response.url}")
            return

        item_list = json_data.get("props", {}).get("pageProps", {}).get("listings", [])

        if not item_list:
            self.logger.info(f"No items found on page {response.meta.get('page', 1)}.")
            return

        self.logger.info(f"Found {len(item_list)} listings on page {response.meta.get('page', 1)}")

        for item in item_list:
            ad_url = item.get("url")
            if not ad_url:
                continue
            
            full_ad_url = response.urljoin(ad_url)
            yield scrapy.Request(
                full_ad_url,
                callback=self.parse_ad,
                meta={"is_ad": True}
            )

        # Pagination logic
        current_page = response.meta.get("page", 1)
        if current_page < 2:  # Limit to 2 pages for example
            next_page = current_page + 1
            # Adjusting base_url handling
            base_url = response.meta.get("base_url")
            if "{}" in base_url:
                next_url = base_url.format(next_page)
            else:
                next_url = f"{base_url}&page={next_page}"

            yield scrapy.Request(
                next_url,
                callback=self.parse,
                meta={"page": next_page, "base_url": base_url}
            )

    def extract_seller_info(self, seller_tag):
        """Helper to extract seller specific details from HTML."""
        seller_type = seller_tag.xpath(
            './/div[contains(@class,"VendorData_title__")]//span[contains(@class,"scr-tag")]/text()'
        ).get()

        if not seller_type:
            seller_type = ""

        dealer_name = None
        if "dealer" in seller_type.lower():
            dealer_name = seller_tag.xpath(
                './/div[contains(@class,"RatingsAndCompanyName_dealer__")]//div[@data-cs-mask="true"]/text()'
            ).get()

        return dealer_name, seller_type

    def parse_ad(self, response):
        """
        Parses an individual car listing page.
        Combines LD+JSON and NEXT_DATA for complete data extraction.
        """
        # 1. LD+JSON Extraction
        ld_scripts = response.xpath('//script[@type="application/ld+json"]/text()').getall()
        ld_data = {}
        for s in ld_scripts:
            if '"@type":"Product"' in s:
                try:
                    ld_data = json.loads(s)
                    break
                except JSONDecodeError:
                    continue

        if not ld_data:
            self.logger.warning(f"No LD+JSON Product data found on {response.url}")

        # 2. NEXT_DATA Extraction
        next_data_raw = response.xpath('//script[@id="__NEXT_DATA__"]/text()').get()
        next_data = {}
        if next_data_raw:
            try:
                next_data = json.loads(next_data_raw)
            except JSONDecodeError:
                pass

        # Helper to get nested values safely
        def get_deep(d, keys, default=None):
            for key in keys:
                if isinstance(d, dict):
                    d = d.get(key, {})
                elif isinstance(d, list) and isinstance(key, int):
                    d = d[key] if 0 <= key < len(d) else {}
                else:
                    return default
            return d if d != {} else default

        listing_details = get_deep(next_data, ["props", "pageProps", "listingDetails"]) or {}
        
        # Engine and Power info
        engine_info = get_deep(ld_data, ["offers", "itemOffered", "vehicleEngine", 0]) or {}
        fuel_type = engine_info.get("fuelType")
        power_dict = {}
        for p in engine_info.get("enginePower", []):
            if p.get("unitCode") == "BHP": power_dict["hp"] = p.get("value")
            elif p.get("unitCode") == "KWT": power_dict["kW"] = p.get("value")
        
        displacement_cc = get_deep(engine_info, ["engineDisplacement", "value"])

        # Consumption
        cons_data = get_deep(ld_data, ["offers", "itemOffered", "fuelConsumption"]) or {}
        fuel_consumption = None
        if cons_data.get("value"):
            fuel_consumption = {"unit": cons_data.get("unitText"), "value": cons_data.get("value")}

        # Images & Location from NEXT_DATA
        images = listing_details.get("images", [])
        location = listing_details.get("location", {})
        
        # Mileage
        mileage_val = get_deep(ld_data, ["offers", "itemOffered", "mileageFromOdometer"])
        if isinstance(mileage_val, dict):
            mileage = mileage_val.get("value", 0)
        else:
            mileage = mileage_val or 0

        # Features (Equipment)
        li_elements = response.xpath('//dl[contains(@class, "DataGrid_defaultDlStyle__xlLi_")]//li')
        equipment = [li.xpath('string(.)').get().strip() for li in li_elements if li.xpath('string(.)').get().strip()]

        # Description
        description = response.xpath('//div[contains(@class, "SellerNotesSection_content__")]').xpath('string(.)').get(default="").strip()

        # Seller Info
        seller_tag = response.xpath('//div[@id="vendor-and-cta-section"]')
        dealer_name, seller_type = self.extract_seller_info(seller_tag) if seller_tag else (None, "Private seller")

        yield {
            "url": response.url,
            "make": get_deep(ld_data, ["brand", "name"]),
            "model": get_deep(ld_data, ["offers", "itemOffered", "model"]),
            "price": get_deep(ld_data, ["offers", "price"]),
            "currency": get_deep(ld_data, ["offers", "priceCurrency"]),
            "bodyType": get_deep(ld_data, ["offers", "itemOffered", "bodyType"]),
            "mileage": mileage,
            "fuelType": fuel_type,
            "color": ld_data.get("color"),
            "doors": get_deep(ld_data, ["offers", "itemOffered", "numberOfDoors"]),
            "transmission": get_deep(ld_data, ["offers", "itemOffered", "vehicleTransmission"]),
            "seats": get_deep(ld_data, ["offers", "itemOffered", "seatingCapacity"]),
            "firstRegistration": get_deep(ld_data, ["offers", "itemOffered", "productionDate"]),
            "engine_displacement_cc": displacement_cc,
            "power": power_dict,
            "fuel_consumption": fuel_consumption,
            "features": equipment,
            "description": description,
            "imageUrls": images,
            "batteryCapacityKwh": None, # Could be parsed from title if needed
            "dealerName": dealer_name,
            "sellerType": seller_type,
            "zipCode": location.get("zip"),
            "city": location.get("city"),
            "sellerCountry": location.get("countryCode"),
            "domain": "autoscout24.com",
        }
