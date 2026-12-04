"""Configuration regressions without local secrets, database writes, or HTTP."""
import importlib.util
import os
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
TEST_SECRET = "test-only-flask-signing-secret-at-least-32-bytes"


def load_app(environment):
    spec = importlib.util.spec_from_file_location("watchlist_config_test", APP_PATH)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(os.environ, environment, clear=True), \
            patch("dotenv.load_dotenv"), \
            patch.dict("sys.modules", {"database": MagicMock()}):
        spec.loader.exec_module(module)
    return module


class ConfigurationTests(unittest.TestCase):
    def test_missing_signing_secret_refuses_startup(self):
        with self.assertRaisesRegex(RuntimeError, "FLASK_SECRET_KEY"):
            load_app({})

    def test_weak_or_blank_signing_secret_refuses_startup(self):
        for value in ("short", " " * 40):
            with self.subTest(value=value), \
                    self.assertRaisesRegex(RuntimeError, "FLASK_SECRET_KEY"):
                load_app({"FLASK_SECRET_KEY": value})

    def test_missing_omdb_key_skips_optional_request(self):
        module = load_app({"FLASK_SECRET_KEY": TEST_SECRET})
        self.assertEqual(module.OMDB_KEY, "")
        with patch.object(module, "_tmdb_get", return_value={
            "id": 1, "external_ids": {"imdb_id": "tt123"}
        }), patch.object(module.requests, "get") as get:
            response = module.app.test_client().get("/api/detail/movie/1")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json["imdb_rating"])
        get.assert_not_called()
        self.assertFalse(module.app.debug)

    def test_configured_omdb_key_is_used_over_https(self):
        module = load_app({"FLASK_SECRET_KEY": TEST_SECRET,
                           "OMDB_API_KEY": "test-only-omdb-key"})
        self.assertEqual(module.app.secret_key, TEST_SECRET)
        with patch.object(module, "_tmdb_get", return_value={
            "id": 1, "external_ids": {"imdb_id": "tt123"}
        }), patch.object(module.requests, "get") as get:
            get.return_value.json.return_value = {"Response": "True", "imdbRating": "8.0"}
            response = module.app.test_client().get("/api/detail/movie/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["imdb_rating"], "8.0")
        self.assertEqual(get.call_args.args[0], "https://www.omdbapi.com/")
        self.assertEqual(get.call_args.kwargs["params"]["apikey"], "test-only-omdb-key")


if __name__ == "__main__":
    unittest.main()
