from typing import Iterable
from parsers import PARSERS # parsers for each shop
from parsers import fetch_all
from input_output import load_urls, save_to_csv
from consts import *



loaded_urls = load_urls()
game_info, errors = fetch_all({game: [block[Field_Url] for block in stores_blocks] for game, stores_blocks in loaded_urls.items()})
for item in game_info:
    print(f"{item['game']} - {item['store']}: | Price: {item['price']} | Available: {item['availability']} | Promo: {item['promo']} ")
save_to_csv(game_info, fieldnames=[Field_Game, Field_Store, Field_name_in_store, Field_Price, Field_Availability, Field_Promo, Field_Url], filename="results_extra.csv")

if errors:
    print(f"⚠️ Виникли помилки при перевірці деяких ігор. Перевірте логи для деталей.")

print("✅ Дані збережено у results_extra.csv")