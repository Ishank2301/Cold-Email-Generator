import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from app.portfolio import Portfolio
from app.review import careers_text, draft, validate_jobs
from fastapi.testclient import TestClient
from hosted import main


class ReviewTests(unittest.TestCase):
    def test_default_snapshot(self):
        portfolio = Portfolio(client=MagicMock())
        portfolio.load_portfolio()
        self.assertTrue(portfolio.rows)
        portfolio.collection.upsert.assert_called_once()

    def test_reimport(self):
        client = MagicMock()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "portfolio.csv"
            def load(rows):
                path.write_text("Techstack,Links\n" + rows)
                result = Portfolio(path, client)
                result.load_portfolio()
                return result
            first = load("Python,https://example.org/1\n")
            second = load("Python,https://example.org/2\nGo,https://example.org/g")
            third = load("Go,https://example.org/g")
            self.assertEqual(len({x.version for x in (first, second, third)}), 3)
            second.collection.query.return_value = {"ids": [list(first.rows)]}
            self.assertEqual(second.query_links(["Python"]), ["https://example.org/2"])
            self.assertEqual(third.query_links(["Python"]), [])
            for invalid in ("", "a,b", "Python,http://example.org"):
                with self.assertRaises(ValueError):
                    load(invalid)

    def test_model_fields(self):
        self.assertEqual(validate_jobs([None, {}, {"role": "https://example.org"}]), [])
        job = validate_jobs({"role": "Engineer", "skills": "Python", "description": "Use https://wrong.example"})[0]
        message = draft(job, ["https://approved.example"], "Studio")
        self.assertTrue(message.endswith("Studio"))
        self.assertIn("https://approved.example", message)
        self.assertNotIn("wrong", message)

    @patch("app.review.requests.get")
    def test_page_bounds(self, get):
        for url in ("http://jobs.nike.com/", "https://unlisted.example/"):
            with self.assertRaises(ValueError):
                careers_text(url)
        get.assert_not_called()
        response = get.return_value.__enter__.return_value
        response.headers = {"Content-Type": "text/html"}
        response.status_code = 302
        with self.assertRaises(ValueError):
            careers_text("https://jobs.nike.com/")
        self.assertFalse(get.call_args.kwargs["allow_redirects"])
        response.status_code = 200
        response.iter_content.return_value = [b"a" * 1000001]
        with self.assertRaises(ValueError):
            careers_text("https://jobs.nike.com/")

    @patch.object(main, "record")
    def test_hosted_sender(self, record):
        data = dict(company="Studio", role="Developer", brief="Go", projects="App | Go", sender=" \n")
        client = TestClient(main.app)
        self.assertEqual(client.post("/api/draft", json=data).status_code, 422)
        record.assert_not_called()
        data["sender"] = "Team"
        self.assertTrue(client.post("/api/draft", json=data).json()["message"].endswith("Team"))
