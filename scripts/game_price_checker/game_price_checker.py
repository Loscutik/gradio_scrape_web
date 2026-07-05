# Use scrape.do API to fetch the page content. Check liimigs at https://dashboard.scrape.do/overview (4pidpysok)
# TODO : 

## додавати нові поля
### іншу структуру для зберігання блоків інтерфейсу, подібно до зберігання завантаженої інформації. 
## видаляти блоки
### використати класи замість створення рядків з HTML чи markdown
### для кнопок  видалення та додавання - на початку збирати інформацію з блоків та зберігати її в статусі. 

from typing import Iterable
from bs4 import BeautifulSoup
import gradio as gr

from parsers import PARSERS # parsers for each shop
from parsers import get_store_name_from_url
from input_output import load_urls, save_to_csv, style_price, style_availability, style_promo
from consts import *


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


def validate_game_names(checking_name: str, gotten_name: str, url: str):
    if not gotten_name:
        return
    words = checking_name.split()
    mismatches = 0
    for word in words:
        if word not in gotten_name:
            mismatches += 1
    if mismatches * 100.0 / len(words) > 70: 
            gr.Warning(f'⚠️ Назва гри за посиланням "{url}" не відповідає назві, що перевіряється \n\n Назва за посиланням: \n\n {gotten_name} \n\n Перевіряється: \n\n {checking_name}', duration=15)

loaded_urls = load_urls()
for store_blocks in loaded_urls.values():
    for store_block in store_blocks:
        store_block[Field_Price] = style_price(store_block[Field_Price])
        store_block[Field_Availability] = style_availability(store_block[Field_Availability])
        store_block[Field_Promo] = style_promo(store_block[Field_Promo])

loaded_urls = {k: v for k,v  in list(loaded_urls.items())[:3]} ### temporary
loaded_game_names = list(loaded_urls.keys())[:3]
Supported_Store_Names = PARSERS.keys()

Gr_Urls = 'gr_urls'
Gr_Prices = 'gr_prices'
Gr_Availabilities = 'gr_availabilities'
Gr_Promos = 'gr_promos'
Gr_Stores = 'gr_stores'

css = """
.found_info span {font-size: 24px !important;}
.store_name span {font-size: 24px !important;
             font-style:italic;}

"""
# def style_store_name_from_url(url: str|None=None) -> str:
#     if url is None or url[:6]!='https:':
#         return 'Заповніть поле "Посилання на сторінку"'
#     else: 
#         return style_text(get_store_name_from_url(url))


def check_game_prices(game_name: str, *urls: str) -> tuple[str]:
    results, errors = fetch_game(game_name, urls)
    for res, url in zip(results, urls):
        validate_game_names(game_name, res[Field_name_in_store], url)
    if errors:
        for error in errors:
            gr.Warning(f'⚠️ Виникли помилки при перевірці гри "{game_name}". Перевірте логи для деталей. \n {error.__str__()}', duration=15)
    return (*[style_price(r[Field_Price]) for r in results], 
            *[style_availability(r[Field_Availability]) for r in results], 
            *[style_promo(r[Field_Promo]) for r in results])

def create_game_info_block(stores_info_blocks, game_name, i):
    """
    stores_info_blocks containes all valide stores (and only them) names and appropriate urls
    """
    gr_stores_game_info ={
                        Gr_Stores: [],
                        Gr_Urls: [],
                        Gr_Prices: [],
                        Gr_Availabilities: [],
                        Gr_Promos: [],
                    }

    with gr.Row(variant="compact", key=f"game_name_block_{i}"):
        gr_game_name = gr.Textbox(value=game_name, label=U_game_name, buttons=["copy"], scale=3, key=f"game_name_{i}")
        with gr.Column(variant="compact", scale=1, key=f"game_buttons_block_{i}"):
            btn_check = gr.Button("Перевірити", scale=1, variant='primary', size='md', key=f"chk_btn_{i}")
            btn_remove = gr.Button("Видалити", scale=1, variant='stop', size='md', key=f"rmv_btn_{i}")
        
    for store_info_block in stores_info_blocks: # stores_info_blocks is a list of dicts
        store_name = store_info_block[Field_Store]
        with gr.Row(variant="compact", key=f"store_block_{store_info_block}_{i}"):
            gr_stores_game_info[Gr_Stores].append(gr.Markdown(value=store_name, key=f"{store_name}_{i}", elem_classes="store_name", min_width=200))
            gr_stores_game_info[Gr_Prices].append(gr.Markdown(value=store_info_block[Field_Price], key=f"price_{store_name}_{i}", elem_classes="found_info"))
            gr_stores_game_info[Gr_Availabilities].append(gr.Markdown(value=store_info_block[Field_Availability], key=f"avlb_{store_name}_{i}", elem_classes="found_info")) 
            gr_stores_game_info[Gr_Promos].append(gr.Markdown(value=store_info_block[Field_Promo], key=f"promo_{store_name}_{i}", elem_classes="found_info"))

        btn_goto = gr.Button("☞", scale=1, variant="secondary", size="sm", min_width=20, key=f"goto_btn_{store_name}_{i}")
        gr_url_game_in_store = gr.Textbox(value=store_info_block[Field_Url], label="Посилання на сторінку з грою", interactive=True, buttons=["copy", btn_goto], key=f"url_{store_name}_{i}")
        gr_url_game_in_store.change(fn=get_store_name_from_url, inputs=gr_url_game_in_store, outputs=gr_stores_game_info[Gr_Stores][-1]) # change the store title Markdown

        btn_goto.click(inputs=gr_url_game_in_store, js="function(url) { window.open(url, '_blank') }")

        gr_stores_game_info[Gr_Urls].append(gr_url_game_in_store)

    btn_check.click(fn=check_game_prices, 
                    inputs=[gr_game_name, *gr_stores_game_info[Gr_Urls]], 
                    outputs=[*gr_stores_game_info[Gr_Prices], *gr_stores_game_info[Gr_Availabilities], *gr_stores_game_info[Gr_Promos]], 
                    show_progress="minimal",
                    show_progress_on=gr_game_name,
                    api_name="check_prices")
                    
    return gr_game_name,gr_stores_game_info

with gr.Blocks() as games_prices:

    gr_info_blocks = gr.State(loaded_urls)


    gr.Markdown("## Check game prices")
    @gr.render(inputs=gr_info_blocks)
    def render_game_blocks(info_blocks):
        gr_games_info ={} # to keep gradio componens used as input and output
        i=0
        num_info_blocks = len(info_blocks)
        game_names = list(info_blocks.keys())
        ###
        print(f'{list(info_blocks.keys())=}')
        while i < num_info_blocks:
            with gr.Row(key=f"game_block_row_{i}"):
                j = 0
                while j < 2:
                    with gr.Column(variant="default", scale=1, min_width=600, key=f"game_block_col_{i}_{j}"):
                        if i == num_info_blocks: # it is in the Column expression to make all columns be the same width
                            break
                        game_name = game_names[i]
                        gr_game_name, gr_stores_game_info = create_game_info_block(info_blocks[game_name], game_name, i)
                        gr_games_info[gr_game_name]=gr_stores_game_info
                    i += 1
                    j += 1
        
        # put all components to the corresponding lists to pass them the click listener
        gr_all_info ={
                Gr_Stores: [],
                Gr_Urls: [],
                Gr_Prices: [],
                Gr_Availabilities: [],
                Gr_Promos: [],
            }
        for gr_game_info in gr_games_info.values():
            for key in gr_all_info.keys():
                gr_all_info[key].extend(gr_game_info[key])  

        btn_add_info_block = gr.Button("Додати гру", key="btn_add")
        @btn_add_info_block.click(inputs={*gr_games_info.keys(), *gr_all_info[Gr_Stores], *gr_all_info[Gr_Urls], *gr_all_info[Gr_Prices], *gr_all_info[Gr_Availabilities], *gr_all_info[Gr_Promos]}, outputs=[gr_info_blocks])
        def add_game_block(inputs):
            game_names=[inputs[gr_game_name] for gr_game_name in gr_games_info.keys() if not inputs[gr_game_name]] # filter out empty game names
            ###
            game_availability=[inputs[a] for gr_stores_game_info in gr_games_info.values() for a in gr_stores_game_info[Gr_Availabilities]]
            print(f'{game_names=}')
            print(f'{game_availability=}')

            if game_names:
                gr.Warning(f'⚠️ Заповніть порежнє поле "Назва гри" ', duration=10)
                return info_blocks

            new_info_blocks = {}

            for gr_game_name, gr_stores_game_info in gr_games_info.items():
                game_info_blocks = []
                for gr_store, gr_url, gr_price, gr_availability, gr_promo in zip(
                                                            gr_stores_game_info[Gr_Stores],
                                                            gr_stores_game_info[Gr_Urls], 
                                                            gr_stores_game_info[Gr_Prices], 
                                                            gr_stores_game_info[Gr_Availabilities], 
                                                            gr_stores_game_info[Gr_Promos]):
            
                    game_info_blocks.append({Field_Store: inputs[gr_store],
                                             Field_Price: inputs[gr_price],
                                             Field_Availability: inputs[gr_availability],
                                             Field_Promo: inputs[gr_promo],
                                             Field_Url: inputs[gr_url],
                                            })      
                
                new_info_blocks[inputs[gr_game_name]]=game_info_blocks

            new_info_blocks[''] = [{Field_Store: store_name,
                                Field_Price: '', 
                                Field_Availability: None, 
                                Field_Promo: None,
                                Field_Url: '',
                                }for store_name in PARSERS.keys()]
            return new_info_blocks
        
        progress_place = gr.Textbox("  ", show_label=False, container=False, interactive=False, key="progress_place")



        @btn_check_all.click(inputs={*gr_games_info.keys(), *gr_all_info[Gr_Urls]}, 
                            outputs=[*gr_all_info[Gr_Prices], *gr_all_info[Gr_Availabilities], *gr_all_info[Gr_Promos]], 
                            show_progress_on=progress_place)        
        def check_all_games_prices(inputs):
            results = {}

            for gr_game_name, gr_stores_game_info in gr_games_info.items():
                for gr_url, gr_price, gr_availability, gr_promo in zip(
                                                                gr_stores_game_info[Gr_Urls], 
                                                                gr_stores_game_info[Gr_Prices], 
                                                                gr_stores_game_info[Gr_Availabilities], 
                                                                gr_stores_game_info[Gr_Promos]):
                    try:
                        game_info = fetch_game_from_store(game_name=inputs[gr_game_name], url=inputs[gr_url])
                        validate_game_names(inputs[gr_game_name], game_info[Field_name_in_store], inputs[gr_url])
                    except Exception as e:
                                gr.Warning(f"⚠️ Виникли помилки при перевірці гри за адресою'{inputs[gr_url]}'. Перевірте логи для деталей. \n {e}", duration=15)
                                game_info = {Field_Price: "Error",
                                            Field_Availability: None,
                                            Field_Promo: None} 
                                
                    results[gr_price] = style_price(game_info[Field_Price])
                    results[gr_availability] = style_availability(game_info[Field_Availability])
                    results[gr_promo] = style_promo(game_info[Field_Promo])
            return results
        
        @btn_save_urls.click(inputs={*gr_games_info.keys(), *gr_all_info[Gr_Urls]})        
        def save_games_and_urls(inputs): 
            urls = []
            for gr_game_name, gr_stores_game_info in gr_games_info.items():
                if not inputs[gr_game_name]:
                    continue
                game_urls = {}
                game_urls[U_game_name] = inputs[gr_game_name]
                for gr_url in gr_stores_game_info[Gr_Urls]:
                    if not inputs[gr_url]: 
                        continue
                    store_name = get_store_name_from_url(inputs[gr_url])
                    if store_name not in PARSERS:
                        raise gr.Error(f"⚠️ Магазин '{store_name}' не підтримується. Можливо помилка у посиланні на сторінку гри: {inputs[gr_url][:20]}... \nПідтримувані магазини: {list(PARSERS.keys())}\n")

                    if store_name_ukr[store_name] in game_urls:
                        gr.Warning(f"Виявлено декілька посилання на один магазин ({store_name_ukr[store_name]}), буде збережено лише останнє посилання", duration=15)

                    
                    game_urls[store_name_ukr[store_name]] = inputs[gr_url]
                urls.append(game_urls)
            save_to_csv(urls, fieldnames=[U_game_name, *store_name_ukr.values()], filename='games_.csv')
            gr.Info(f"Назви ігор та посилання збережено у файлі games.csv")

        @btn_save_info.click(inputs={*gr_games_info.keys(), *gr_all_info[Gr_Stores], *gr_all_info[Gr_Urls], *gr_all_info[Gr_Prices], *gr_all_info[Gr_Availabilities], *gr_all_info[Gr_Promos]})        
        def save_info(inputs): 
            games_info = []
            for gr_game_name, gr_stores_game_info in gr_games_info.items():
                if not inputs[gr_game_name]:
                    continue
                for gr_store, gr_url, gr_price, gr_availability, gr_promo in zip(
                                                            gr_stores_game_info[Gr_Stores],
                                                            gr_stores_game_info[Gr_Urls], 
                                                            gr_stores_game_info[Gr_Prices], 
                                                            gr_stores_game_info[Gr_Availabilities], 
                                                            gr_stores_game_info[Gr_Promos]):
                    cleen_tags = lambda s: BeautifulSoup(s, "html.parser").get_text()
                    cleen_marks = lambda s: s.replace('#','').replace('*','').strip()
                    
                    price = cleen_tags(inputs[gr_price])
                    try:                                         
                        price = float(price.split()[0])
                    except:
                        pass
                    game_info = {Field_Game: inputs[gr_game_name],
                                Field_Store: cleen_marks(inputs[gr_store]),
                                Field_Price: price,
                                Field_Availability: cleen_tags(inputs[gr_availability]),
                                Field_Promo: cleen_tags(inputs[gr_promo]),
                                Field_Url: inputs[gr_url],
                                }
            
                    games_info.append(game_info)
            if not games_info: 
                gr.Info(f"Немає інформації для збереження games.csv")
                return

            save_to_csv(games_info, fieldnames=games_info[0].keys(), filename='results.csv')
            gr.Info(f"Інформацію збережено у файлі results.csv")      

    btn_check_all = gr.Button("Перевірити все", key="btn_check_all", variant='primary', size='lg')
    btn_save_urls = gr.Button("Зберегти Назви ігор та посилання", key="btn_save_urls", variant='secondary', size='md')
    btn_save_info = gr.Button("Зберегти інформацію про ціни", key="btn_save_info", variant='secondary', size='md')

games_prices.launch(css=css)

