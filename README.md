# Game Price Checker
v 1.0.0

A small pet project that combines web scraping with a simple Gradio interface. It collects price information for board games from four stores, scrapes the relevant product pages, and displays the results in a clean, interactive UI.

## Overview

This project helps you compare game prices across multiple online stores without manually opening each page. You can enter a game name, provide store links, and check prices, availability, and promo status directly from the app.

## Features

- Gradio-based web interface
- scraping of store product pages
- price, availability, and promo detection
- support for checking one game or all games at once
- CSV export for game names, links, and results

## Supported stores

- Lelekan
- Gavial
- Hobymonster
- Octopus

## Installation and usage

Install the required dependencies:

```bash
pip install gradio requests beautifulsoup4
```
From the project directory, run:

```bash
python game_price_checker.py
```
Or to install it to your python site-packages directory, from the project directory, run: 

```bash
pip install .
```
and run from you bin directory:
```bash
game_price_checker
```

## Usage

From the project directory, run:

```bash
python game_price_checker.py
```

This launches the local Gradio app in your browser.

## Project structure

- game_price_checker.py — main Gradio application
- parsers.py — store-specific scraping logic
- input_output.py — CSV loading and saving helpers
- consts.py — store names and field constants

## Notes

The scraper relies on store-specific page selectors, so it may need updates if a store changes the structure of its product pages.

