import logging
import csv
from pathlib import Path
from urllib.parse import urlparse as up_urlparse

from .consts import (
    Fields,
    U_GAME_NAME,
    U_STORES_NAMES,
    STORE_URLS,
)
from .parsers import PARSERS

logger = logging.getLogger(__name__)

def load_urls() -> dict[str, list[dict]]:
    info_blocks: dict[str, list[dict]] = {}
    path = Path(__file__).parent.parent / "games.csv"
    logger.info(f"Loading URLs from {path}")
    if not path.exists():
        return {}

    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            game_info_blocks = []
            for store_name in PARSERS.keys():
                game_info_block = { 
                    Fields.STORE: store_name,
                    Fields.PRICE: '', 
                    Fields.AVAILABILITY: None, 
                    Fields.PROMO: None
                }
                try:
                    url = row[U_STORES_NAMES[store_name]]
                    if up_urlparse(url).netloc != STORE_URLS[store_name]:
                        url = ""
                    game_info_block[Fields.URL] = url
                except KeyError:
                    game_info_block[Fields.URL] = ""

                game_info_blocks.append(game_info_block)
            info_blocks[row[U_GAME_NAME]] = game_info_blocks

    return info_blocks


def save_to_csv(data, fieldnames, filename: str = "results.csv") -> None:
    path = Path(__file__).parent.parent / filename

    if path.exists():
        path.rename(path.with_suffix(path.suffix + ".bkp"))

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


Style_Methods = {
    Fields.PRICE: lambda x: f'{x} грн.' if isinstance(x,(float, int)) else x,
    Fields.AVAILABILITY: lambda x: "✅" if x else "❌" if x is not None else "",
    Fields.PROMO: lambda x: "🔥" if x else "",
}

