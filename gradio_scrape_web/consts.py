from enum import StrEnum
from typing import TypedDict


class Store(StrEnum):
    LELEKAN = "lelekan"
    GAVIAL = "gavial"
    HOBYMONSTER = "hobymonster"
    OCTOPUS = "octopus"
    DESKTOPGAMES = "desktopgames"

U_GAME_NAME = "Назва гри"
U_STORES_NAMES = {
    Store.LELEKAN: "Лелекан",
    Store.GAVIAL: "Ґавіал",
    Store.HOBYMONSTER: "Хобімонстр",
    Store.OCTOPUS: "Октопус",
    Store.DESKTOPGAMES: "Ігромаг",
}

STORE_URLS = {
    Store.LELEKAN: "lelekan.com.ua",
    Store.GAVIAL: "gavial.com.ua",
    Store.HOBYMONSTER: "hobymonster.com.ua",
    Store.OCTOPUS: "octopus.in.ua",
    Store.DESKTOPGAMES: "desktopgames.com.ua",

}

class Fields(StrEnum):
    GAME = "game"
    STORE = "store"
    STORE_URL = "store_url"
    NAME_IN_STORE = "name_in_store"
    PRICE = "price"
    AVAILABILITY = "availability"
    PROMO = "promo"
    URL = "url"

    @classmethod
    def financial_fields(cls) -> list["Fields"]:
        return [cls.PRICE, cls.AVAILABILITY, cls.PROMO]

GameInfo = TypedDict('GameInfo', {
    Fields.GAME: str | None,
    Fields.STORE: str | None,
    Fields.NAME_IN_STORE: str | None,
    Fields.PRICE: float | str | None,
    Fields.AVAILABILITY: bool | None,
    Fields.PROMO: bool | None,
    Fields.URL: str | None
})
