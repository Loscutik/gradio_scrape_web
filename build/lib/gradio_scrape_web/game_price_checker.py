import logging
import sys
from pathlib import Path

if __package__ in {None, ""}:
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    from gradio_scrape_web.ui_gradio import run_gradio_app
else:
    from .ui_gradio import run_gradio_app

logging.basicConfig(level=logging.INFO)


def main() -> None:
    print("Starting game price checker...")
    run_gradio_app()


if __name__ == "__main__":
    main()
