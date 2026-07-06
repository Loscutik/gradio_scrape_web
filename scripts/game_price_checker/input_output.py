import csv
from urllib.parse import urlparse as up_urlparse
from pathlib import Path
from consts import *
from parsers import PARSERS


def load_urls():
    info_blocks = {}
    with open(Path(__file__).parent / 'games.csv', newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            game_info_blocks = []
            for store_name in PARSERS.keys():
                game_info_block = { Field_Store: store_name,
                                    Field_Price: '', 
                                    Field_Availability: None, 
                                    Field_Promo: None
                                }
                try:
                    game_info_block[Field_Url] = row[U_stores_names[store_name]]
                    if up_urlparse(game_info_block[Field_Url]).netloc != Store_Urls[store_name]:
                        game_info_block[Field_Url] = ''
                except KeyError:
                    game_info_block[Field_Url] = ''

                game_info_blocks.append(game_info_block)      
            info_blocks[row[U_game_name]] = game_info_blocks

    return info_blocks


def save_to_csv(data, fieldnames, filename="results.csv", backup=True):
    path = Path(__file__).parent / filename
    ###
    print(path.resolve())

    if path.exists():
        path.rename(path.with_suffix(path.suffix + ".bkp"))
        
    with open(Path(__file__).parent / filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


# def style_text(text: str, title_level: int=3, coursive: bool=True, bold: bool = False, capitalize: bool=True) -> str:
#     asterix_level = int(coursive) + 2*int(bold)
#     t=text.capitalize() if capitalize else text
#     return f"{'#'*title_level} {'*'*asterix_level}{t}{'*'*asterix_level}"


Style_Methods = {
    Field_Price: lambda x: f'{x} грн.' if isinstance(x,(float, int)) else x,
    Field_Availability: lambda x: "✅" if x else "❌" if x is not None else "",
    Field_Promo: lambda x: "🔥" if x else "",
}
