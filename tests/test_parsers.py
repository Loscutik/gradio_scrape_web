import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from gradio_scrape_web.consts import Fields
from gradio_scrape_web.parsers import (
    extract_price,
    fetch_all,
    fetch_game,
    fetch_game_from_store,
    get_store_name_from_url,
    parse_gavial,
    parse_hobymonster,
    parse_lelekan,
    parse_octopus,
    parse_desktopgames,
)


class FakeResponse:
    def __init__(self, text: str):
        self.text = text


class TestParsers(unittest.TestCase):
    def test_get_store_name_from_url(self):
        self.assertEqual(
            get_store_name_from_url("https://www.lelekan.com/product/123"),
            "lelekan",
        )
        self.assertEqual(
            get_store_name_from_url("https://octopus.ua/game/456"),
            "octopus",
        )

    def test_extract_price(self):
        self.assertEqual(extract_price("1 234 грн"), 1234.0)
        self.assertEqual(extract_price("-1 234 грн"), -1234.0)
        self.assertEqual(extract_price("9.99 грн"), 9.99)
        self.assertIsNone(extract_price(None))
        self.assertEqual(extract_price("поки що немає ціни"), "поки що немає ціни")

    @patch("gradio_scrape_web.parsers.request_and_validate")
    def test_parse_lelekan(self, mock_request):
        html = """
        <div class="barb-card-product">
            <h1>Test Game</h1>
            <div class="product-info">
                <li class="price"><h2>1 234 грн</h2></li>
                <li class="outstock">Готовий до відправлення</li>
                <div class="special_profit">Акція</div>
            </div>
        </div>
        """
        mock_request.return_value = FakeResponse(html)

        result = parse_lelekan("https://lelekan.com/product/123")

        self.assertEqual(result, ("Test Game", 1234.0, True, True))

    @patch("gradio_scrape_web.parsers.request_and_validate")
    def test_parse_gavial(self, mock_request):
        html = """
        <div class="j-product-right-column">
            <h1 class="product-title">Gavial Game</h1>
            <div class="product-price__item">699 грн</div>
            <div class="product-header__availability">Є в наявності</div>
            <div class="product-price__old-price">799 грн</div>
        </div>
        """
        mock_request.return_value = FakeResponse(html)

        result = parse_gavial("https://gavial.ua/product/123")

        self.assertEqual(result, ("Gavial Game", 699.0, True, True))

    @patch("gradio_scrape_web.parsers.request_and_validate")
    def test_parse_hobymonster(self, mock_request):
        html = """
        <div class="j-product-right-column">
            <h1 class="product-title">HobyMonster Game</h1>
            <div class="product-price__item">1 299 грн</div>
            <div class="product-header__availability">Немає в наявності</div>
            <div class="product-price__old-price">1 499 грн</div>
        </div>
        """
        mock_request.return_value = FakeResponse(html)

        result = parse_hobymonster("https://hobymonster.ua/product/123")

        self.assertEqual(result, ("HobyMonster Game", 1299.0, False, True))

    @patch("gradio_scrape_web.parsers.request_and_validate")
    def test_parse_octopus_with_promo(self, mock_request):
        html = """
        <h1 class="cathead">Octopus Game</h1>
        <div class="stock_status ">Є в наявності</div>
        <div class="pricedisc">15%</div>
        <span class="normalprice">1 099 грн</span>
        <span class="oldprice">1 299 грн</span>
        """
        mock_request.return_value = FakeResponse(html)

        result = parse_octopus("https://octopus.ua/product/123")

        self.assertEqual(result, ("Octopus Game", 1099.0, True, True))

    @patch("gradio_scrape_web.parsers.request_and_validate")
    def test_parse_octopus_without_promo(self, mock_request):
        html = """
        <h1 class="cathead">Octopus Game</h1>
        <div class="stock_status ">Немає в наявності</div>
        <span class="oldprice">899 грн</span>
        """
        mock_request.return_value = FakeResponse(html)

        result = parse_octopus("https://octopus.ua/product/123")

        self.assertEqual(result, ("Octopus Game", 899.0, False, False))


    def test_parse_descktopgames_without_promo(self):
        url = "https://desktopgames.com.ua/ua/land-vs-sea-ua.html"

        result = parse_desktopgames(url)

        self.assertEqual(result, ("Суша Проти Моря (Land vs Sea)", 1249.0, True, False))

    def test_parse_descktopgames_with_promo(self):
        url = "https://desktopgames.com.ua/ua/hungry-monkey-ua-geekach.html"

        result = parse_desktopgames(url)

        self.assertEqual(result, ("Голодна Мавпа (Hungry Monkey)", 347.0, True, True))

    def test_parse_descktopgames_no_available(self):
        url = "https://desktopgames.com.ua/ua/muza.html"

        result = parse_desktopgames(url)

        self.assertEqual(result, ("Муза (Muse)", 0.0, False, False))

    @patch("gradio_scrape_web.parsers.parse_lelekan")
    def test_fetch_game_from_store_uses_parser(self, mock_parse):
        mock_parse.return_value = ("Parsed Game", 999.0, True, False)
        with patch.dict("gradio_scrape_web.parsers.PARSERS", {"lelekan": mock_parse}):
            result = fetch_game_from_store("My Game", "https://lelekan.com/product/321")

        self.assertEqual(result, {
            Fields.GAME: "My Game",
            Fields.STORE: "lelekan",
            Fields.NAME_IN_STORE: "Parsed Game",
            Fields.PRICE: 999.0,
            Fields.AVAILABILITY: True,
            Fields.PROMO: False,
            Fields.URL: "https://lelekan.com/product/321",
        })
        mock_parse.assert_called_once_with("https://lelekan.com/product/321")

    def test_fetch_game_from_store_without_url_returns_defaults(self):
        result = fetch_game_from_store("My Game", None)
        self.assertEqual(result[Fields.GAME], "My Game")
        self.assertIsNone(result[Fields.STORE])
        self.assertIsNone(result[Fields.NAME_IN_STORE])
        self.assertIsNone(result[Fields.PRICE])
        self.assertIsNone(result[Fields.AVAILABILITY])
        self.assertIsNone(result[Fields.PROMO])
        self.assertIsNone(result[Fields.URL])

    def test_fetch_game_from_store_invalid_store_raises(self):
        with self.assertRaises(ValueError):
            fetch_game_from_store("My Game", "https://unknown.store/product/1")

    @patch("gradio_scrape_web.parsers.fetch_game_from_store")
    def test_fetch_game_returns_results_and_errors(self, mock_fetch_game):
        mock_fetch_game.side_effect = [
            {
                Fields.GAME: "My Game",
                Fields.STORE: "lelekan",
                Fields.NAME_IN_STORE: "Parsed Game",
                Fields.PRICE: 999.0,
                Fields.AVAILABILITY: True,
                Fields.PROMO: False,
                Fields.URL: "https://lelekan.com/product/321",
            },
            ValueError("Fail to fetch"),
        ]

        results, errors = fetch_game(
            "My Game",
            ["https://lelekan.com/product/321", "https://unknown.store/product/1"],
        )

        self.assertEqual(len(results), 2)
        self.assertEqual(len(errors), 1)
        self.assertEqual(results[0][Fields.STORE], "lelekan")
        self.assertEqual(results[1][Fields.STORE], "Error")
        self.assertIsInstance(errors[0], ValueError)

    @patch("gradio_scrape_web.parsers.fetch_game")
    def test_fetch_all_aggregates_results(self, mock_fetch_game):
        mock_fetch_game.return_value = (
            [
                {
                    Fields.GAME: "My Game",
                    Fields.STORE: "lelekan",
                    Fields.NAME_IN_STORE: "Parsed Game",
                    Fields.PRICE: 999.0,
                    Fields.AVAILABILITY: True,
                    Fields.PROMO: False,
                    Fields.URL: "https://lelekan.com/product/321",
                }
            ],
            [],
        )

        references = {"My Game": ["https://lelekan.com/product/321"]}
        results, errors = fetch_all(references)

        self.assertEqual(len(results), 1)
        self.assertEqual(len(errors), 0)
        self.assertEqual(results[0][Fields.GAME], "My Game")
        mock_fetch_game.assert_called_once_with("My Game", ["https://lelekan.com/product/321"])


if __name__ == "__main__":
    unittest.main()
