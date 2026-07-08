from gradio_scrape_web.parsers import fetch_all
from gradio_scrape_web.input_output import load_urls, save_to_csv
from gradio_scrape_web.consts import *



loaded_urls = load_urls()
game_info, errors = fetch_all({game: [block[Fields.URL] for block in stores_blocks] for game, stores_blocks in loaded_urls.items()})
for item in game_info:
    print(f"{item['game']} - {item['store']}: | Price: {item['price']} | Available: {item['availability']} | Promo: {item['promo']} ")
save_to_csv(game_info, fieldnames=[Fields.GAME, Fields.STORE, Fields.NAME_IN_STORE, Fields.PRICE, Fields.AVAILABILITY, Fields.PROMO, Fields.URL], filename="results_extra.csv")

if errors:
    print(f"⚠️ Виникли помилки при перевірці деяких ігор. Перевірте логи для деталей.")

print("✅ Дані збережено у results_extra.csv")