# Use scrape.do API to fetch the page content. Check liimigs at https://dashboard.scrape.do/overview (4pidpysok)

import re

import gradio as gr

from .parsers import PARSERS, get_store_from_url, fetch_game_from_store
from .input_output import load_urls, save_to_csv, Style_Methods
from .consts import (
    U_GAME_NAME,
    U_STORES_NAMES,
    STORE_URLS,
    Fields
)


def split_string_on_delimiters(text: str) -> list[str]:
    """Split text on whitespace and punctuation delimiters."""
    return [token for token in re.split(r"[^\w]+", text, flags=re.UNICODE) if len(token)>2]


def validate_game_names(checking_name: str, gotten_name: str | None, url: str) -> None:
    if not gotten_name:
        return
    squeeze_checking_name = ''.join(split_string_on_delimiters(checking_name)).lower()
    squeeze_cgotten_name = ''.join(split_string_on_delimiters(gotten_name)).lower()
    if not  squeeze_checking_name in squeeze_cgotten_name: 
        gr.Warning(
            f'⚠️ Назва гри за посиланням "{url}" не відповідає назві, що перевіряється \n\n'
            f"Назва за посиланням: \n\n {gotten_name} \n\n Перевіряється: \n\n {checking_name}",
            duration=15,
        )
    # from difflib import SequenceMatcher

    # ratio = SequenceMatcher(None, checking_name.lower(), gotten_name.lower()).ratio()
    # if ratio < 0.3:
    #     gr.Warning(...)


def run_gradio_app() -> None:
    loaded_urls = load_urls()

    for store_blocks in loaded_urls.values():
        for store_block in store_blocks:
            for key in Fields.financial_fields():
                store_block[key] = Style_Methods[key](store_block[key])

    css = """
    .found_info span {font-size: 24px !important;}
    .found_info p {color: sienna;}
    .store_name span {font-size: 24px !important;
                    font-style:italic;}
    .store_name p    {color: sienna;}
    .game_name       {background-color: sandybrown;}
    .store_line      {background-color: transparent;}

    """

    # loaded_urls = {k: v for k,v  in list(loaded_urls.items())[:3]} ### temporary

    def create_game_info_block(stores_info_blocks: list[dict[str,str|bool]], game_name:str)->tuple[gr.Component, list[gr.Component], gr.Component]:
        """
        stores_info_blocks containes all valide stores (and only them) names and appropriate urls

        return 
        - gr_game_name - gradio object with the game's name
        - gr_stores_info - list of dicts with info about the game for each store:
            {
            Fields.STORE: <store name>
            Fields.PRICE: <price in the store>
            Fields.AVAILABILITY: <availability in the store>
            Fields.PROMO: <promo in the store>
            Fields.URL: <url of the game's page in the store>
            }
        """
        gr_stores_info_blocks =[]

        with gr.Row(variant="compact"):
            gr_game_name = gr.Textbox(value=game_name, label=U_GAME_NAME, buttons=["copy"], scale=3, interactive=True, elem_classes='game_name')
            with gr.Column(variant="compact", scale=1):
                btn_check = gr.Button("Перевірити", scale=1, variant='primary', size='md')
                btn_remove_game = gr.Button("Видалити", scale=1, variant='stop', size='md')
            
        for store_info_block in stores_info_blocks: # stores_info_blocks is a list of dicts
            gr_store_info_block = {}
            store_name = store_info_block[Fields.STORE]
            with gr.Row(variant="compact", elem_classes='store_line'):
                gr_store = gr.Markdown(value=store_name, elem_classes="store_name", min_width=200)
                gr_store_info_block[Fields.STORE] = gr_store
                gr_store_url = gr.Markdown(value=f"https://{STORE_URLS[store_name]}", visible=False)
                for key in Fields.financial_fields():
                    gr_store_info_block[key] = gr.Markdown(value=store_info_block[key], elem_classes="found_info")

            btn_goto = gr.Button("☞", scale=1, variant="secondary", size="sm", min_width=20)
            gr_url_game_in_store = gr.Textbox(value=store_info_block[Fields.URL], label="Посилання на сторінку з грою", interactive=True, buttons=["copy", btn_goto])
            @gr_url_game_in_store.change( inputs=[gr_url_game_in_store, gr_store, gr_store_url], outputs=[gr_store, gr_store_url]) # change the store title Markdown
            def url_to_store_name(url, store_name, store_url):
                name_from_url, store_url_from_url = get_store_from_url(url)
                if name_from_url and name_from_url != store_name:
                    return name_from_url, store_url_from_url
                else:
                    return store_name, store_url
            btn_goto.click(inputs=[gr_url_game_in_store, gr_store_url], 
                           js="function(url, main_url) {if (url=='') {url=main_url;} window.open(url, '_blank') }"
                           )

            gr_store_info_block[Fields.URL] = gr_url_game_in_store

            gr_stores_info_blocks.append(gr_store_info_block)


        @btn_check.click(inputs={gr_game_name, *[blk[Fields.URL] for blk in gr_stores_info_blocks]}, 
                        outputs=[blk[key] for blk in gr_stores_info_blocks for key in Fields.financial_fields()], 
                        show_progress="minimal", show_progress_on=gr_game_name)
        def check_game_prices(inputs: dict) -> dict:
            results = {}

            for gr_info_block in gr_stores_info_blocks: 
                game_name = inputs[gr_game_name]
                url = inputs[gr_info_block[Fields.URL]]
                try:
                    game_info = fetch_game_from_store(game_name=game_name, url=url)
                    validate_game_names(game_name, game_info[Fields.NAME_IN_STORE], url)
                except Exception as e:
                            gr.Warning(f"⚠️ Виникли помилки при перевірці гри за адресою'{url}'. Перевірте логи для деталей. \n {e}", duration=15)
                            game_info = {Fields.PRICE: "Error",
                                        Fields.AVAILABILITY: None,
                                        Fields.PROMO: None} 

                for key in Fields.financial_fields():            
                    results[gr_info_block[key]] = Style_Methods[key](game_info[key])
            return results

        
        return gr_game_name, gr_stores_info_blocks, btn_remove_game


    with gr.Blocks() as games_prices:

        gr_stat_info_blocks = gr.State(loaded_urls)

        gr.Markdown("## Check game prices")
        @gr.render(inputs=gr_stat_info_blocks)
        def render_game_blocks(stat_info_blocks):
            gr_games_info = {} # to keep gradio componens used as input and output
            remove_buttons = []
            num_info_blocks = len(stat_info_blocks)
            
            game_names = list(stat_info_blocks.keys())
            i=0
            while i < num_info_blocks:
                with gr.Row(key=f"game_block_row_{i}"):
                    j = 0
                    while j < 2:
                        with gr.Column(variant="default", scale=1, min_width=600):
                            if i == num_info_blocks: # it is in the Column expression to make all columns be the same width
                                break
                            
                            game_name = game_names[i]
                            gr_game_name, gr_stores_game_info, btn_remove_game = create_game_info_block(stat_info_blocks[game_name], game_name)
                            
                            gr_games_info[gr_game_name]=gr_stores_game_info
                            remove_buttons.append((btn_remove_game, gr_game_name))

                        i += 1
                        j += 1
            
            # put all components to a set to pass them to click listeners
            gr_all_info = {gr_item for gr_stores_info_blocks in gr_games_info.values() for gr_store_info_block in gr_stores_info_blocks for gr_item in gr_store_info_block.values()}
            gr_all_info.update({*gr_games_info.keys()})
            
            for btn_remove_game, gr_game_name_remove in remove_buttons:
                @btn_remove_game.click(inputs=gr_all_info, outputs=gr_stat_info_blocks)
                def remove_game_block(inputs, gr_remove=gr_game_name_remove):
                                new_stat_info_blocks = {}
                                for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                                    if gr_game_name == gr_remove:
                                        continue
                                    
                                    if inputs[gr_game_name] in new_stat_info_blocks:
                                        raise gr.Error("Помилка при спробі видалити гру. Не можу сформувати список список ігор: виявлено 2 гри з однаковими назвами. ")

                                    new_stat_info_blocks[inputs[gr_game_name]] = [{key: inputs[gr_item] for key, gr_item in gr_info_block.items()} 
                                                                                    for gr_info_block in gr_stores_info_blocks]

                                return new_stat_info_blocks
            

            @btn_add_info_block.click(inputs=gr_all_info, outputs=gr_stat_info_blocks)
            def add_game_block(inputs):
                game_names=[inputs[gr_game_name] for gr_game_name in gr_games_info.keys() if not inputs[gr_game_name]] # filter out empty game names
                if game_names:
                    gr.Warning(f'⚠️ щоб додати нову гру, заповніть існуюче порожнє поле "Назва гри"', duration=10)
                    return stat_info_blocks

                new_stat_info_blocks = {}

                for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                    if inputs[gr_game_name] in new_stat_info_blocks:
                        raise gr.Error("Помилка при спробі додати нову гру. Не можу сформувати список список ігор: виявлено 2 гри з однаковими назвами. ")
                    new_stat_info_blocks[inputs[gr_game_name]] = [{key: inputs[gr_item] for key, gr_item in gr_info_block.items()} 
                                                                for gr_info_block in gr_stores_info_blocks]

                # add a new empty game info block
                new_stat_info_blocks[''] = [
                                                {
                                                Fields.STORE: store_name,
                                                Fields.PRICE: '', 
                                                Fields.AVAILABILITY: None, 
                                                Fields.PROMO: None,
                                                Fields.URL: '',
                                                } 
                                            for store_name in PARSERS.keys()
                                            ]
                return new_stat_info_blocks
            
            @btn_check_all.click(inputs=gr_all_info, 
                                outputs=[gr_block[key] for gr_stores_blocks in gr_games_info.values() for gr_block in gr_stores_blocks for key in Fields.financial_fields()],
                                show_progress_on=progress_place)        
            def check_all_games_prices(inputs):
                results = {}

                for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                    for gr_info_block in gr_stores_info_blocks: 
                        try:
                            game_info = fetch_game_from_store(game_name=inputs[gr_game_name], url=inputs[gr_info_block[Fields.URL]])
                            validate_game_names(inputs[gr_game_name], game_info[Fields.NAME_IN_STORE], inputs[gr_info_block[Fields.URL]])
                        except Exception as e:
                                    gr.Warning(f"⚠️ Виникли помилки при перевірці гри за адресою'{inputs[gr_info_block[Fields.URL]]}'. Перевірте логи для деталей. \n {e}", duration=15)
                                    game_info = {Fields.PRICE: "Error",
                                                Fields.AVAILABILITY: None,
                                                Fields.PROMO: None} 


                        for key in Fields.financial_fields():            
                            results[gr_info_block[key]] = Style_Methods[key](game_info[key])
                return results
            
            @btn_save_urls.click(inputs=gr_all_info)        
            def save_games_and_urls(inputs) -> None: 
                urls = []
                for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                    if not inputs[gr_game_name]:
                        continue
                    game_urls = {}
                    game_urls[U_GAME_NAME] = inputs[gr_game_name]
                    for gr_info_block in gr_stores_info_blocks:
                        url = inputs[gr_info_block[Fields.URL]]
                        if not url: 
                            continue
                        store_name = get_store_from_url(url)
                        if store_name not in PARSERS:
                            raise gr.Error(f"⚠️ Магазин '{store_name}' не підтримується. Можливо помилка у посиланні на сторінку гри: {url[:20]}... \nПідтримувані магазини: {list(PARSERS.keys())}\n")

                        if U_STORES_NAMES[store_name] in game_urls:
                            gr.Warning(f"Виявлено декілька посилання на один магазин ({U_STORES_NAMES[store_name]}), буде збережено лише останнє посилання", duration=15)

                        
                        game_urls[U_STORES_NAMES[store_name]] = url
                    urls.append(game_urls)

                filename='games.csv'
                save_to_csv(urls, fieldnames=[U_GAME_NAME, *U_STORES_NAMES.values()], filename=filename, download=True)
                gr.Info(f"Назви ігор та посилання збережено у файлі {filename}")

            @btn_save_info.click(inputs=gr_all_info)        
            def save_info(inputs) -> None: 
                games_info = []
                for gr_game_name, gr_stores_info_blocks in gr_games_info.items():
                    if not inputs[gr_game_name]:
                        continue
                    for gr_info_block in gr_stores_info_blocks: 
                        game_info = {Fields.GAME: inputs[gr_game_name]}
                        for key, gr_item in gr_info_block.items():
                            game_info[key] = inputs[gr_item]
                                    
                        try: # to get the price as a number                                         
                            inputs[gr_info_block[Fields.PRICE]] = float(inputs[gr_info_block[Fields.PRICE]].split()[0])
                        except:
                            pass
                
                        games_info.append(game_info)
                if not games_info: 
                    gr.Info(f"Немає інформації для збереження games.csv")
                    return

                save_to_csv(games_info, fieldnames=games_info[0].keys(), filename='results.csv', download=True)
                gr.Info(f"Інформацію збережено у файлі results.csv")      


        btn_add_info_block = gr.Button("Додати гру", key="btn_add")
        progress_place = gr.Textbox("  ", show_label=False, container=False, interactive=False, key="progress_place")
        btn_check_all = gr.Button("Перевірити все", key="btn_check_all", variant='primary', size='lg')
        btn_save_urls = gr.Button("Зберегти Назви ігор та посилання", key="btn_save_urls", variant='secondary', size='md')
        btn_save_info = gr.Button("Зберегти інформацію про ціни", key="btn_save_info", variant='secondary', size='md')

    games_prices.launch(css=css)

