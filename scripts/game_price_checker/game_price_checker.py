# Use scrape.do API to fetch the page content. Check liimigs at https://dashboard.scrape.do/overview (4pidpysok)
# TODO : CHANGE all buttons functions to work with the new structure (strat with check all, then check_game)
## додавати нові поля
### іншу структуру для зберігання блоків інтерфейсу, подібно до зберігання завантаженої інформації. 
## видаляти блоки
### використати класи замість створення рядків з HTML чи markdown

### для кнопок  видалення та додавання - на початку збирати інформацію з блоків та зберігати її в статусі. 

from pathlib import Path
import gradio as gr

from parsers import PARSERS # parsers for each shop
from parsers import get_store_name_from_url, fetch_game_from_store, fetch_game
from input_output import load_urls, save_to_csv, Style_Methods
from consts import *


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
Output_Fields = [Field_Price, Field_Availability, Field_Promo] 
for store_blocks in loaded_urls.values():
    for store_block in store_blocks:
        for key in Output_Fields:
            store_block[key] = Style_Methods[key](store_block[key])

loaded_urls = {k: v for k,v  in list(loaded_urls.items())[:3]} ### temporary
Supported_Store_Names = PARSERS.keys()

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


def create_game_info_block(stores_info_blocks, game_name, i):
    """
    stores_info_blocks containes all valide stores (and only them) names and appropriate urls

    return 
     - gr_game_name - gradio object with the game's name
     - gr_stores_info - list of dicts with info about the game for each store:
        {
        Field_Store: <store name>
        Field_Price: <price in the store>
        Field_Availability: <availability in the store>
        Field_Promo: <promo in the store>
        Field_Url: <url of the game's page in the store>
        }
    """
    gr_stores_info_blocks =[]

    with gr.Row(variant="compact", key=f"game_name_block_{i}"):
        gr_game_name = gr.Textbox(value=game_name, label=U_game_name, buttons=["copy"], scale=3, key=f"game_name_{i}")
        with gr.Column(variant="compact", scale=1, key=f"game_buttons_block_{i}"):
            btn_check = gr.Button("Перевірити", scale=1, variant='primary', size='md', key=f"chk_btn_{i}")
            btn_remove = gr.Button("Видалити", scale=1, variant='stop', size='md', key=f"rmv_btn_{i}")
        
    for store_info_block in stores_info_blocks: # stores_info_blocks is a list of dicts
        gr_store_info_block = {}
        store_name = store_info_block[Field_Store]
        with gr.Row(variant="compact", key=f"store_block_{store_info_block}_{i}"):
            gr_store_info_block[Field_Store] = gr.Markdown(value=store_name, key=f"{store_name}_{i}", elem_classes="store_name", min_width=200)
            for key in Output_Fields:
                gr_store_info_block[key] = gr.Markdown(value=store_info_block[key], key=f"{key}_{store_name}_{i}", elem_classes="found_info")
            # ці 3 рядки тепер в циклі gr_store_info_block[Field_Price] = gr.Markdown(value=store_info_block[Field_Price], key=f"price_{store_name}_{i}", elem_classes="found_info")
            # gr_store_info_block[Field_Availability] = gr.Markdown(value=store_info_block[Field_Availability], key=f"avlb_{store_name}_{i}", elem_classes="found_info")
            # gr_store_info_block[Field_Promo] = gr.Markdown(value=store_info_block[Field_Promo], key=f"promo_{store_name}_{i}", elem_classes="found_info")

        btn_goto = gr.Button("☞", scale=1, variant="secondary", size="sm", min_width=20, key=f"goto_btn_{store_name}_{i}")
        gr_url_game_in_store = gr.Textbox(value=store_info_block[Field_Url], label="Посилання на сторінку з грою", interactive=True, buttons=["copy", btn_goto], key=f"url_{store_name}_{i}")
        gr_url_game_in_store.change(fn=get_store_name_from_url, inputs=gr_url_game_in_store, outputs=gr_store_info_block[Field_Store]) # change the store title Markdown

        btn_goto.click(inputs=gr_url_game_in_store, js="function(url) { window.open(url, '_blank') }")

        gr_store_info_block[Field_Url] = gr_url_game_in_store

        gr_stores_info_blocks.append(gr_store_info_block)

    @btn_check.click(inputs={gr_game_name, *[blk[Field_Url] for blk in gr_stores_info_blocks]}, 
                    outputs=[blk[key] for blk in gr_stores_info_blocks for key in Output_Fields], 
                    show_progress="minimal",
                    show_progress_on=gr_game_name,
                    api_name="check_prices")
    def check_game_prices(inputs: dict) -> dict:
        results = {}

        for gr_info_block in gr_stores_info_blocks: 
            game_name = inputs[gr_game_name]
            url = inputs[gr_info_block[Field_Url]]
            try:
                game_info = fetch_game_from_store(game_name=game_name, url=url)
                validate_game_names(game_name, game_info[Field_name_in_store], url)
            except Exception as e:
                        gr.Warning(f"⚠️ Виникли помилки при перевірці гри за адресою'{url}'. Перевірте логи для деталей. \n {e}", duration=15)
                        game_info = {Field_Price: "Error",
                                    Field_Availability: None,
                                    Field_Promo: None} 

            for key in Output_Fields:            
                results[gr_info_block[key]] = Style_Methods[key](game_info[key])
        return results

    return gr_game_name,gr_stores_info_blocks


with gr.Blocks() as games_prices:

    gr_stat_info_blocks = gr.State(loaded_urls)


    gr.Markdown("## Check game prices")
    @gr.render(inputs=gr_stat_info_blocks)
    def render_game_blocks(stat_info_blocks):
        gr_games_info ={} # to keep gradio componens used as input and output
        i=0
        num_info_blocks = len(stat_info_blocks)
        game_names = list(stat_info_blocks.keys())
        ###
        print(f'{list(stat_info_blocks.keys())=}')
        while i < num_info_blocks:
            with gr.Row(key=f"game_block_row_{i}"):
                j = 0
                while j < 2:
                    with gr.Column(variant="default", scale=1, min_width=600, key=f"game_block_col_{i}_{j}"):
                        if i == num_info_blocks: # it is in the Column expression to make all columns be the same width
                            break
                        game_name = game_names[i]
                        gr_game_name, gr_stores_game_info = create_game_info_block(stat_info_blocks[game_name], game_name, i)
                        gr_games_info[gr_game_name]=gr_stores_game_info
                    i += 1
                    j += 1
        
        # put all components to the corresponding lists to pass them the click listener
        gr_all_info = {gr_item for gr_stores_info_blocks in gr_games_info.values() for gr_store_info_block in gr_stores_info_blocks for gr_item in gr_store_info_block.values()}
        gr_all_info.update({*gr_games_info.keys()})

        btn_add_info_block = gr.Button("Додати гру", key="btn_add")
        @btn_add_info_block.click(inputs=gr_all_info, outputs=[gr_stat_info_blocks])
        def add_game_block(inputs):
            game_names=[inputs[gr_game_name] for gr_game_name in gr_games_info.keys() if not inputs[gr_game_name]] # filter out empty game names
            ###
            # game_availability=[inputs[blk[Field_Availability]] for gr_stores_game_info in gr_games_info.values() for blk in gr_stores_game_info]
            # print(f'{game_names=}')
            # print(f'{game_availability=}')

            if game_names:
                gr.Warning(f'⚠️ Заповніть порежнє поле "Назва гри" ', duration=10)
                return stat_info_blocks

            new_stat_info_blocks = {}

            for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                new_stat_info_blocks[inputs[gr_game_name]] = [{key: inputs[gr_item] for key, gr_item in gr_info_block.items()} 
                                                              for gr_info_block in gr_stores_info_blocks]

            # add a new empty game info block
            new_stat_info_blocks[''] = [
                                            {
                                            Field_Store: store_name,
                                            Field_Price: '', 
                                            Field_Availability: None, 
                                            Field_Promo: None,
                                            Field_Url: '',
                                            } 
                                        for store_name in PARSERS.keys()
                                        ]
            return new_stat_info_blocks
        
        progress_place = gr.Textbox("  ", show_label=False, container=False, interactive=False, key="progress_place")

        @btn_check_all.click(inputs=gr_all_info, 
                             outputs=[gr_block[key] for gr_stores_blocks in gr_games_info.values() for gr_block in gr_stores_blocks for key in Output_Fields],
                             show_progress_on=progress_place)        
        def check_all_games_prices(inputs):
            results = {}

            for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                for gr_info_block in gr_stores_info_blocks: 
                    try:
                        game_info = fetch_game_from_store(game_name=inputs[gr_game_name], url=inputs[gr_info_block[Field_Url]])
                        validate_game_names(inputs[gr_game_name], game_info[Field_name_in_store], inputs[gr_info_block[Field_Url]])
                    except Exception as e:
                                gr.Warning(f"⚠️ Виникли помилки при перевірці гри за адресою'{inputs[gr_info_block[Field_Url]]}'. Перевірте логи для деталей. \n {e}", duration=15)
                                game_info = {Field_Price: "Error",
                                            Field_Availability: None,
                                            Field_Promo: None} 


                    for key in Output_Fields:            
                        results[gr_info_block[key]] = Style_Methods[key](game_info[key])
                    # results[gr_store_info_block[Field_Availability]] = style_availability(game_info[Field_Availability])
                    # results[gr_store_info_block[Field_Promo]] = style_promo(game_info[Field_Promo])
            return results
        
        @btn_save_urls.click(inputs=gr_all_info)        
        def save_games_and_urls(inputs): 
            urls = []
            for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                if not inputs[gr_game_name]:
                    continue
                game_urls = {}
                game_urls[U_game_name] = inputs[gr_game_name]
                for gr_info_block in gr_stores_info_blocks:
                    url = inputs[gr_info_block[Field_Url]]
                    if not url: 
                        continue
                    store_name = get_store_name_from_url(url)
                    if store_name not in PARSERS:
                        raise gr.Error(f"⚠️ Магазин '{store_name}' не підтримується. Можливо помилка у посиланні на сторінку гри: {url[:20]}... \nПідтримувані магазини: {list(PARSERS.keys())}\n")

                    if U_stores_names[store_name] in game_urls:
                        gr.Warning(f"Виявлено декілька посилання на один магазин ({U_stores_names[store_name]}), буде збережено лише останнє посилання", duration=15)

                    
                    game_urls[U_stores_names[store_name]] = url
                urls.append(game_urls)

            filename='games_.csv'
            save_to_csv(urls, fieldnames=[U_game_name, *U_stores_names.values()], filename=filename)
            gr.Info(f"Назви ігор та посилання збережено у файлі {filename}")

        @btn_save_info.click(inputs=gr_all_info)        
        def save_info(inputs): 
            games_info = []
            for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                if not inputs[gr_game_name]:
                    continue
                for gr_info_block in gr_stores_info_blocks: 
                    game_info = {Field_Game: inputs[gr_game_name]}
                    for key, gr_item in gr_info_block.items():
                        game_info[key] = inputs[gr_item]
                                
                    try: # to get the price as a number                                         
                        inputs[gr_info_block[Field_Price]] = float(inputs[gr_info_block[Field_Price]].split()[0])
                    except:
                        pass
            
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

