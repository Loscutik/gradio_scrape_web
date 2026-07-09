import logging
import csv
from importlib.resources import files
from pathlib import Path
import os
import shutil
import platform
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
    #path = Path(__file__).parent / 'data' / "games.csv"
    path = files("gradio_scrape_web.data") / "games.csv"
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


def get_default_downloads_dir() -> Path:
    """
    Return path to Downloads for Windows/macOS/Linux.
    Create it if it does not exit.
    """

    system = platform.system()

    if system == "Windows":
        # C:\Users\<USER>\Downloads
        downloads = Path(os.environ["USERPROFILE"]) / "Downloads"
    else:
        # ~/Downloads для macOS/Linux
        downloads = Path.home() / "Downloads"

    downloads.mkdir(parents=True, exist_ok=True)
    return downloads


def save_to_csv(
    data,
    fieldnames,
    filename: str = "results.csv",
    directory: Path = Path(__file__).parent / "data",
    download: bool = False,
) -> Path:
    """
    Save CSV to directory.
    download=True → copy the file into Downloads
    Return path to the saved file.
    """

    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename

    if path.exists():
        path.rename(path.with_suffix(path.suffix + ".bkp"))

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    logger.info(f"Save {filename} to {directory.resolve()}")


    if download:
        destination = get_default_downloads_dir() / filename
        destination.unlink(missing_ok=True)
        shutil.copy2(path, destination)

        logger.info(f"Copy {filename} to Downloads folder {destination.parent.resolve()}")
    
    return path


Style_Methods = {
    Fields.PRICE: lambda x: f'{x} грн.' if isinstance(x,(float, int)) else x,
    Fields.AVAILABILITY: lambda x: "✅" if x else "❌" if x is not None else "",
    Fields.PROMO: lambda x: "🔥" if x else "",
}

