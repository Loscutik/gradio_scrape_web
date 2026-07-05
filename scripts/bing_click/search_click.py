import selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import click
from pathlib import Path

@click.command()
@click.argument('n_promts', default=0)
def create_searches(n_promts):
    if not n_promts:
        n_promts = input("Please specify the number of promts: ")
        n_promts = int(n_promts)
    # options = get_default_chrome_options()
    options = webdriver.ChromeOptions()
    # options = webdriver.SafariOptions()
    # options = webdriver.EdgeOptions()
    sleeptime = 500
    options.timeouts = { 'implicit': sleeptime }
    options.window_types = ['tab']
    options.unhandled_prompt_behavior = 'ignore'
    driver = webdriver.Chrome(options=options)
    # driver = webdriver.Safari(options=options)
    # driver = webdriver.Edge(options=options)

    url = "https://www.google.com/search?q=bing+search+engine&rlz=1C1GCEU_enUS832US832&oq=bing+search+engine&aqs=chrome..69i57j0i512l9.1222j0j7&sourceid=chrome&ie=UTF-8"

    # driver.implicitly_wait(sleeptime)
    script_dir = Path(__file__).resolve().parent
    wait = WebDriverWait(driver, timeout=10)
    with open(script_dir / "prompts.txt", "r", encoding='utf8') as f:
        prompts = f.readlines()
        driver.get(url)
        wait.until(EC.visibility_of_element_located((By.LINK_TEXT, "Search - Microsoft Bing")))
        # driver.find_element(By.CLASS_NAME, "YacQv").find_element(By.TAG_NAME, "span").send_keys('Bing', Keys.ENTER)
    for i in range(n_promts):
        driver.find_element(By.LINK_TEXT, "Search - Microsoft Bing").click()
        driver.find_element(By.ID, "id_s").click()
        prompt = prompts[i]
        print(f'#{i+1}: {prompt}')
        try:
            wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "medal-animation-container")))
        except:
            wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "sb_form_ic")))
        driver.find_element(By.ID, "sb_form_q").send_keys(prompt, Keys.ENTER)
        # lis = driver.find_elements(By.TAG_NAME, "li")
        try:
            wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "medal-animation-container")))
        except:
            wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "medal")))
        try:
            prompts_suggestions = driver.find_elements(By.CLASS_NAME, "b_suggestionText")[5:9] # first 6(ish) is empty
            for p_s in prompts_suggestions:
                txt = p_s.text.strip()+'\n'
                print('::::', txt, end=' ')
                if (txt != '\n') and ('ы' not in txt) and ('ъ' not in txt) and (txt not in prompts): 
                    prompts.append(txt)
                    print(f"- Added", end=' ')
                print()
        except:
            print(f"No suggestions for '{prompt}'")
        print('-----------------------')
    with open("prompts.txt", "w", encoding='utf8') as f:
        f.writelines(prompts[n_promts:])

    driver.quit()

if __name__ == '__main__':
    create_searches()