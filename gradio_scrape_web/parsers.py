import logging
import re
import requests
from typing import Iterable
from urllib.parse import quote as up_quote, urlparse as up_urlparse, urlunparse as up_urlunparse

from bs4 import BeautifulSoup

from .consts import Store, Fields, GameInfo

logger = logging.getLogger(__name__)

HEADERS = {"User-Agent": "Mozilla/5.0"}


def get_store_from_url(url: str) -> tuple[str,str]:
    """
    returns a site's name or an empty string
    """
    url_parsed = up_urlparse(url)
    domains = url_parsed.netloc.split('.')
    # Remove www. if it exists
    if domains[0] == "www":
        return domains[1], up_urlunparse((url_parsed.scheme, url_parsed.netloc, '', '' ,'', ''))
    return domains[0], up_urlunparse((url_parsed.scheme, url_parsed.netloc, '', '' ,'', ''))


def extract_price(text: str|None) -> float | str:
    if not text:
        return text
    price_match = re.search(r"-?\d+\.?\d*(?=грн)", text.replace(" ", ""))
    return float(price_match.group()) if price_match else text



def request_and_validate(url: str, api_scrape: bool = False) -> requests.Response:
    if api_scrape:
        target_url = up_quote(url, safe="")
        scrape_url = (
            f"http://api.scrape.do/?url={target_url}"
            "&token=38ae942e66b74a72b028b5b37dc722643d75efe81b6"
        )
    else:
        scrape_url = url

    r = requests.get(scrape_url, headers=HEADERS)
    if r.status_code != 200:
        if 400 <= r.status_code <= 499:
            addition_message = "Перевірте адресу"
        else:
            addition_message = "Повторіть спробу пізніше"
        raise ValueError(
            f"Помилка {r.status_code} при запиті \n {url}. \n {addition_message}"
        )
    return r


# -----------------------------
#  ПАРСЕРИ ДЛЯ КОЖНОГО МАГАЗИНУ
# -----------------------------

def parse_lelekan(url: str):
    r = request_and_validate(url)
    soup = BeautifulSoup(r.text, "html.parser")

    card = soup.select_one(".barb-card-product")
    if not card:
        logger.warning("⚠️ Не вдалося знайти картку товару на %s", url)
        return None, None, None, None

    name = card.select_one("h1").get_text(strip=True)

    card_info = card.find("div", class_="product-info")
    if not card_info:
        logger.warning("⚠️ Не вдалося знайти картку товару на %s", url)
        return None, None, None, None
    price_tag = card_info.find("li", class_="price").find("h2")
    price = extract_price(price_tag.get_text(strip=True)) if price_tag else None

    stock_tag = card_info.find("li", class_="outstock")
    available = "готовий до відправлення" in stock_tag.get_text(strip=True).lower() if stock_tag else False

    promo_tag = card_info.find(class_="special_profit")
    promo_active = bool(promo_tag and promo_tag.text.strip())

    return name, price, available, promo_active


def parse_gavial(url: str):
    r = request_and_validate(url, api_scrape=True)
    soup = BeautifulSoup(r.text, "html.parser")

    card = soup.find("div", class_="j-product-right-column")
    if not card:
        logger.warning("⚠️ Не вдалося знайти картку товару на %s", url)
        return None, None, None, None

    name = card.find("h1", class_="product-title").get_text(strip=True)

    price_tag = card.find("div", class_="product-price__item")
    price = extract_price(price_tag.get_text(strip=True)) if price_tag else None

    stock_tag = card.find("div", class_="product-header__availability")
    available = not ("немає в наявності" in stock_tag.get_text(strip=True).lower()) if stock_tag else False

    promo_tag = card.find("div", class_="product-price__old-price")
    promo_active = promo_tag is not None

    return name, price, available, promo_active


def parse_hobymonster(url: str):
    r = request_and_validate(url, api_scrape=True)
    soup = BeautifulSoup(r.text, "html.parser")

    card = soup.find("div", class_="j-product-right-column")
    if not card:
        logger.warning("⚠️ Не вдалося знайти картку товару на %s", url)
        return None, None, None, None

    name = card.find("h1", class_="product-title").get_text(strip=True)

    price_tag = card.find("div", class_="product-price__item")
    price = extract_price(price_tag.get_text(strip=True)) if price_tag else None

    stock_tag = card.find("div", class_="product-header__availability")
    available = not ("немає в наявності" in stock_tag.get_text(strip=True).lower()) if stock_tag else False

    promo_tag = card.find("div", class_="product-price__old-price")
    promo_active = promo_tag is not None

    return name, price, available, promo_active


def parse_octopus(url: str):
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
    price = extract_price(price_tag.get_text(strip=True)) if price_tag else None

    return name, price, available, promo_active


def parse_desktopgames(url: str):
    r = request_and_validate(url, api_scrape=True)
    soup = BeautifulSoup(r.text, "html.parser")

    card = soup.find("div", class_="view")
    if not card:
        logger.warning("⚠️ Не вдалося знайти картку товару на %s", url)
        return None, None, None, None

    name = card.find("h1").get_text(strip=True).removeprefix("Настільна гра ")

    card = card.find("div", class_="detail-tool")
    if not card:
        logger.warning("⚠️ Не вдалося знайти картку товару на %s", url)
        return None, None, None, None

    not_available_tag = card.find("div", class_="not_available")

    if not not_available_tag:
        available = True 

        price_tag = card.find("div", class_="price")
        price = extract_price(price_tag.get_text(strip=True)) if price_tag else None
        promo_tag = card.find("s")
        promo_active = promo_tag is not None

    else:
        price = 0 
        available = promo_active = False 

    return name, price, available, promo_active


# -----------------------------
#  МАПІНГ МАГАЗИН → ПАРСЕР
# -----------------------------

PARSERS = {
    Store.LELEKAN: parse_lelekan,
    Store.GAVIAL: parse_gavial,
    Store.HOBYMONSTER: parse_hobymonster,
    Store.OCTOPUS: parse_octopus,
    Store.DESKTOPGAMES: parse_desktopgames,
}


# -----------------------------
#  ОТРИМАННЯ ІНФОРМАЦІЇ З МАГАЗИНІВ
# -----------------------------

def fetch_game_from_store(game_name: str | None = None, url: str | None = None) -> GameInfo:
    if not url:
        res = {key: None for key in Fields if key != Fields.GAME}
        res[Fields.GAME] = game_name
        return res
    
    store, _ = get_store_from_url(url)
    if store not in PARSERS:
        logger.warning("⚠️ Магазин '%s' не підтримується. Можливо помилка у посиланні на сторінку гри: %s", store, url[:20])
        raise ValueError(
            f"⚠️ Магазин '{store}' не підтримується. "
            f"Можливо помилка у посиланні на сторінку гри: {url[:20]}... \n"
            f"Підтримувані магазини: {list(PARSERS.keys())}\n"
        )

    logger.info("🏬 Магазин: %s", store)

    parser = PARSERS[store]
    name, price, availability, promo_active = parser(url)
    game_name = game_name or name
    return {
        Fields.GAME: game_name,
        Fields.STORE: store,
        Fields.NAME_IN_STORE: name,
        Fields.PRICE: price,
        Fields.AVAILABILITY: availability,
        Fields.PROMO: promo_active,
        Fields.URL: url
    }

def fetch_game(game_name: str, urls: Iterable) -> tuple[list[GameInfo], list[str]]:
    results = []
    errors = []
    for url in urls:
        try:
            results.append(fetch_game_from_store(game_name, url))
        except Exception as e:
            logger.warning(f"Error while fetching game from {url}: {e}")
            errors.append(e)
            results.append({Fields.GAME: game_name, 
                            Fields.STORE: "Error", 
                            Fields.NAME_IN_STORE: "Error", 
                            Fields.PRICE: "Error", 
                            Fields.AVAILABILITY: False, 
                            Fields.PROMO: False, 
                            Fields.URL: url})
    return results, errors


def fetch_all(references_to_games: dict[dict]) -> tuple[list[GameInfo], list[str]]:
    results = []
    errors = []
    for game, stores_urls in references_to_games.items():
        logger.info(f"🔍 Перевіряємо '{game}'...")
        game_results, game_errors = fetch_game(game, stores_urls)
        results.extend(game_results)
        errors.extend(game_errors)
    return results, errors

