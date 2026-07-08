# Game Price Checker

A small pet project that combines web scraping with a simple Gradio interface. It is designed to collect price information for a board game from four stores, scrape the relevant product pages, and display the results in a clean, interactive UI.

## What it does

- accepts a game name and store page links
- scrapes each store page for:
  - price
  - availability
  - promo status
- shows the results in a web interface with actions to check an individual game or all games at once
- saves game names, store links, and scraped results to CSV files

## Supported stores

- Lelekan
- Gavial
- Hobymonster
- Octopus

## Features

- Gradio-based web interface
- lightweight scraping logic with requests and BeautifulSoup
- separate parsers for each store
- CSV export for URLs and results

## Requirements

Install the required packages:

```bash
pip install gradio requests beautifulsoup4
```

## Run locally

From the project directory, start the app with:

```bash
python game_price_checker.py
```

This will launch a local Gradio page in your browser.

## Project structure

- game_price_checker.py — main Gradio application
- parsers.py — store-specific scraping logic
- input_output.py — CSV loading and saving helpers
- consts.py — store names and field constants

## Notes

The project uses site-specific selectors, so it may need updates if a store changes the structure of its product pages.

