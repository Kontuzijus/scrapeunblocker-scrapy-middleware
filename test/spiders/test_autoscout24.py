import os
import pytest
from scrapy.http import HtmlResponse, Request
from scrapeunblocker_scrapy_middleware.spiders.autoscout24 import Autoscout24Spider

@pytest.fixture
def spider():
    return Autoscout24Spider()

@pytest.fixture
def fake_response_from_file():
    def _fake_response_from_file(folder, file_name, url=None):
        request = Request(url=url or "http://www.example.com")
        
        file_path = os.path.join(
            os.path.dirname(__file__), 
            "..", 
            "responses", 
            folder, 
            file_name
        )
        
        with open(file_path, "r", encoding="utf-8") as f:
            file_content = f.read()

        response = HtmlResponse(
            url=url or "http://www.example.com",
            request=request,
            body=file_content,
            encoding="utf-8"
        )
        return response
    return _fake_response_from_file

def test_producer_parse(spider, fake_response_from_file):
    fake_response = fake_response_from_file(
        "autoscout24",
        "search.html",
        "https://www.autoscout24.com/lst?atype=C&custtype=P&cy=D%2CA%2CB%2CE%2CF%2CI%2CL%2CNL&damaged_listing=exclude&desc=1&powertype=kw&sort=age&source=homepage_search-mask&ustate=N%2CU",
    )
    fake_response.meta["page"] = 1
    fake_response.meta["base_url"] = (
        "https://www.autoscout24.com/lst?atype=C&custtype=P&cy=D%2CA%2CB%2CE%2CF%2CI%2CL%2CNL&damaged_listing=exclude&desc=1&page={}&powertype=kw&sort=age&source=homepage_search-mask&ustate=N%2CU"
    )
    
    results = list(spider.parse(fake_response))

    ad_requests = [r for r in results if r.meta.get("is_ad")]
    assert len(ad_requests) == 20
    assert ad_requests[0].url == "https://www.autoscout24.com/offers/peugeot-308-diesel-6a08499c-97de-432f-9611-2b2769270362"
    assert ad_requests[19].url == "https://www.autoscout24.com/offers/mini-cooper-mini-1-5-cooper-0479-03-01-65-gasoline-white-6705d487-ab2b-4eb7-8629-7297a9dbff6d"

    next_page_requests = [r for r in results if not r.meta.get("is_ad")]
    assert len(next_page_requests) == 1
    assert next_page_requests[0].url == (
        "https://www.autoscout24.com/lst?atype=C&custtype=P&cy=D%2CA%2CB%2CE%2CF%2CI%2CL%2CNL&damaged_listing=exclude&desc=1&page=2&powertype=kw&sort=age&source=homepage_search-mask&ustate=N%2CU"
    )


def test_consumer_parse(spider, fake_response_from_file):
    fake_response = fake_response_from_file(
        "autoscout24",
        "ad.html",
        "https://www.autoscout24.com/offers/fiat-freemont-freemont-2-0-mjt-16v-black-code-4x4-170cv-auto-diesel-grey-6948bd01-e059-4398-9ee6-2d4e7a5dc554"
    )
    results = list(spider.parse_ad(fake_response))
    assert len(results) == 1

    expected_data = {
        'batteryCapacityKwh': None,
        'bodyType': 'Van',
        'city': "villanova d' asti",
        'color': 'Grey',
        'currency': 'EUR',
        'dealerName': None,
        'description': "Fiat freemont 4x4 modello black code, 7 posti, 2.0 di cilindrata 170 cv. tutti gli accessori ed optional sono inserite nell' equipaggiamento. Non accetto proposte di prezzo ridicole. Prezzo leggermente trattabile causa i due pneumatici anteriori sono da sostituire perchè consumati. Se realmente interessati contattatemi al n° 3737747643, no mail",
        'domain': 'autoscout24.com',
        'doors': 5,
        'engine_displacement_cc': 1956,
        'features': ['Air suspension', 'Armrest', 'Automatic climate control, 3 zones', 'Cruise control', 'Electrical side mirrors', 'Electrically adjustable seats', 'Electrically heated windshield', 'Keyless central door lock', 'Leather seats', 'Leather steering wheel', 'Light sensor', 'Lumbar support', 'Multi-function steering wheel', 'Navigation system', 'Park Distance Control', 'Parking assist system camera', 'Parking assist system sensors rear', 'Power windows', 'Rear seat heating', 'Split rear seats', 'Start-stop system', 'Tinted windows', 'Bluetooth', 'CD player', 'Digital cockpit', 'Digital radio', 'Hands-free equipment', 'Integrated music streaming', 'MP3', 'On-board computer', 'Radio', 'Sound system', 'USB', 'WLAN / WiFi hotspot', 'ABS', 'Central door lock', 'Central door lock with remote control', 'Daytime running lights', 'Driver-side airbag', 'Electronic stability control', 'Fog lights', 'Glare-free high beam headlights', 'Head airbag', 'High beam assist', 'Isofix', 'LED Daytime Running Lights', 'LED Headlights', 'Passenger-side airbag', 'Power steering', 'Side airbag', 'Speed limit control system', 'Tire pressure monitoring system', 'Traction control', 'Alloy wheels (19")', 'Automatically dimming interior mirror', 'Particle filter', 'Roof rack', 'Spare tyre', 'Summer tyres', 'Touch screen', 'Voice Control'],
        'firstRegistration': '2015-11-01',
        'fuelType': 'Diesel',
        'fuel_consumption': {'unit': 'l/100km', 'value': 7.3},
        'imageUrls': [
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_76321d63-d962-4906-aa6c-c5f65a79d19e.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_dd6497a2-122c-408b-a734-6d506b6d6b97.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_e4279ff8-0703-4fbd-b1d2-017eae2c1aa3.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_b4d45984-3cf1-4b0f-91fe-6a00caf13109.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_84da53d6-6af6-4afe-a659-4ef0b79df557.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_335f3fe1-b631-481e-a71a-8639c3817984.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_746c997b-d491-4923-9b81-51dcb1048557.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_e0569d46-1f13-4ffd-8458-579bfb11df05.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_3e94698b-4661-4530-b1f2-517515c26fea.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_3a2fc11c-79e5-415a-baa6-5ba6bdb5b1fe.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_cc1d613e-a156-4090-b964-4cb630273d1c.jpg/1280x960.webp',
            'https://prod.pictures.autoscout24.net/listing-images/6948bd01-e059-4398-9ee6-2d4e7a5dc554_93ec3d52-7f60-4b0f-8b06-4da4d912c50c.jpg/1280x960.webp'
        ],
        'make': 'Fiat',
        'mileage': 129000,
        'model': 'Freemont',
        'power': {'hp': 170, 'kW': 125},
        'price': 8900,
        'seats': 7,
        'sellerCountry': "IT",
        'transmission': 'Automatic',
        'url': 'https://www.autoscout24.com/offers/fiat-freemont-freemont-2-0-mjt-16v-black-code-4x4-170cv-auto-diesel-grey-6948bd01-e059-4398-9ee6-2d4e7a5dc554',
        'zipCode': "14019",
        "sellerType": "Private seller",
    }

    for key, value in expected_data.items():
        assert results[0][key] == value
