import logging

from gradio_scrape_web.ui_gradio import run_gradio_app

logging.basicConfig(level=logging.INFO)


def main() -> None:
    print("Starting game price checker...")
    run_gradio_app()


if __name__ == "__main__":
    main()
