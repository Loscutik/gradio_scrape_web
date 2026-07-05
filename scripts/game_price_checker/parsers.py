from typing import Iterable
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote as up_quote, urlparse as up_urlparse

from consts import *


def get_store_name_from_url(url: str) -> str:
    """
    returns a site's name or an empty string
    """
    netloc = up_urlparse(url).netloc
    domains = netloc.split('.')
    # Remove www. if it exists
    if domains[0] == 'www':
        return domains[1]
    else:
        return domains[0]


HEADERS = {"User-Agent": "Mozilla/5.0"}


def extract_price(text: str) -> float | str:
    import re
    price = re.search(r'-?\d+\.?\d*(?=грн)', text.replace(" ", ""))
    price = float(price.group()) if price else text
    return price

def request_and_validate (url, api_scrape=False):
    if api_scrape:
        targetUrl = up_quote(url, safe='')
        scrape_url = f"http://api.scrape.do/?url={targetUrl}&token=38ae942e66b74a72b028b5b37dc722643d75efe81b6"
    else: 
        scrape_url = url

    r = requests.get(scrape_url, headers=HEADERS)
    if r.status_code != 200:
        if r.status_code>=400 and r.status_code<=499:
            addition_message = "Перевірте адресу"
        else:
            addition_message = "Повторіть спробу пізніше"
        raise ValueError(f"Помилка {r.status_code} при запиті \n {url}. \n {addition_message}")
    return r

# -----------------------------
#  ПАРСЕРИ ДЛЯ КОЖНОГО МАГАЗИНУ
# -----------------------------
def parse_lelekan(url):
    r = request_and_validate(url)
    soup = BeautifulSoup(r.text, "html.parser")

    card = soup.select_one(".barb-card-product")
    if not card:
        print(f"⚠️ Не вдалося знайти картку товару на {url}")
        return None, None, None, None
    
    name = card.select_one("h1").get_text(strip=True)
    
    card = card.find("div", class_="product-info")
    price_tag = card.find("li", class_="price").find("h2")
    price = price_tag.get_text(strip=True) if price_tag else None
    price = extract_price(price)

    stock_tag = card.find("li", class_="outstock")
    available = "готовий до відправлення" in stock_tag.get_text(strip=True).lower() if stock_tag else False

    promo_tag = card.find(class_="special_profit")
    promo_active = promo_tag is not None and promo_tag.text.strip() != ""

    return name, price, available, promo_active


def parse_gavial(url):

    r = request_and_validate(url, api_scrape=True)

    soup = BeautifulSoup(r.text, "html.parser")
    card = soup.find("div", class_="j-product-right-column")
    if not card:
        print(f"⚠️ Не вдалося знайти картку товару на {url}")
        return None, None, None, None
    
    name = card.find("h1", class_="product-title").get_text(strip=True)

    price_tag = card.find("div", class_="product-price__item")
    price = price_tag.get_text(strip=True) if price_tag else None
    price = extract_price(price)

    stock_tag = card.find("div", class_="product-header__availability")
    available = not ("немає в наявності" in stock_tag.get_text(strip=True).lower()) if stock_tag else False

    promo_tag = card.find("div", class_="product-price__old-price")
    promo_active = promo_tag is not None

    return name, price, available, promo_active


def parse_hobymonster(url):
    r = request_and_validate(url, api_scrape=True)

    soup = BeautifulSoup(r.text, "html.parser")
    card = soup.find("div", class_="j-product-right-column")
    if not card:
        print(f"⚠️ Не вдалося знайти картку товару на {url}")
        return None, None, None, None
    
    name = card.find("h1", class_="product-title").get_text(strip=True)

    price_tag = card.find("div", class_="product-price__item")
    price = price_tag.get_text(strip=True) if price_tag else None
    price = extract_price(price)

    stock_tag = card.find("div", class_="product-header__availability")
    available = not ("немає в наявності" in stock_tag.get_text(strip=True).lower()) if stock_tag else False

    promo_tag = card.find("div", class_="product-price__old-price")
    promo_active = promo_tag is not None

    return name, price, available, promo_active


def parse_octopus(url):
    r = request_and_validate(url)
    soup = BeautifulSoup(r.text, "html.parser")

    name = soup.select_one("h1.cathead").get_text(strip=True)

    stock_tag = soup.select_one(".stock_status ")
    available = not ("немає в наявності" in stock_tag.get_text(strip=True).lower()) if stock_tag else False

    promo_tag = soup.select_one(".pricedisc")
    promo_active = False
    if promo_tag and (txt := promo_tag.get_text(strip=True).lower()):
        try:
            promo_active = int(txt.replace("%", "")) > 3
        except ValueError:
            promo_active = False
    
    price_tag = soup.select_one(".normalprice" if promo_active else ".oldprice")
    price = price_tag.get_text(strip=True) if price_tag else None
    price = extract_price(price)

    return name, price, available, promo_active


# -----------------------------
#  МАПІНГ МАГАЗИН → ПАРСЕР
# -----------------------------

PARSERS = {
    Lelekan: parse_lelekan,
    Gavial: parse_gavial,
    Hobymonster: parse_hobymonster,
    Octopus: parse_octopus,
}


# -----------------------------
#  ОТРИМАННЯ ІНФОРМАЦІЇ З МАГАЗИНІВ
# -----------------------------

def fetch_game_from_store(game_name: str | None = None, url: str | None = None) -> dict:
    if not url:
        return {Field_Game: game_name, Field_Store: None, Field_name_in_store: None, Field_Price: None, Field_Availability: None, Field_Promo: None, Field_Url: None}
    
    store = get_store_name_from_url(url)
    if store not in PARSERS:
        raise ValueError(f"⚠️ Магазин '{store}' не підтримується. Можливо помилка у посиланні на сторінку гри: {url[:20]}... \nПідтримувані магазини: {list(PARSERS.keys())}\n")
    
    print(f"  🏬 Магазин: {store} ")
    parser = PARSERS[store]
    name, price, availability, promo_active = parser(url)
    game_name = game_name or name
    return {
        Field_Game: game_name,
        Field_Store: store,
        Field_name_in_store: name,
        Field_Price: price,
        Field_Availability: availability,
        Field_Promo: promo_active,
        Field_Url: url
    }

def fetch_game(game_name: str, urls: Iterable) -> tuple[list[dict], list[str]]:
    results = []
    errors = []
    for url in urls:
        try:
            results.append(fetch_game_from_store(game_name, url))
        except Exception as e:
            print(f"Error fetching game from {url}: {e}")
            errors.append(e)
            results.append({Field_Game: game_name, 
                            Field_Store: "Error", 
                            Field_name_in_store: "Error", 
                            Field_Price: "Error", 
                            Field_Availability: False, 
                            Field_Promo: False, 
                            Field_Url: url})
    return results, errors


def fetch_all(references_to_games: dict[dict]) -> tuple[list[dict], list[str]]:
    results = []
    errors = []
    for game, stores_urls in references_to_games.items():
        print(f"🔍 Перевіряємо '{game}'...")
        game_results, game_errors = fetch_game(game, stores_urls)
        results.extend(game_results)
        errors.extend(game_errors)
    return results, errors
