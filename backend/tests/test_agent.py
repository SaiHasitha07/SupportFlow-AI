"""Run from backend with python -m unittest discover -s tests -v.
Install httpx for FastAPI's TestClient. No model downloads are required.
"""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import requests
from fastapi.testclient import TestClient

from app import agent_logic as logic
from app.kb_manager import KBManager
from app.main import app
from app.models import KBArticle


class ChatTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Path(folder.name) / "features.log"
        self.replace(logic, "FEATURE_LOG_FILE", self.log)
        self.post = self.replace(logic.requests, "post", side_effect=requests.Timeout())
        self.search = self.replace(logic.kb_manager, "search_kb", return_value=None)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def replace(self, *args, **kwargs):
        change = patch.object(*args, **kwargs)
        self.addCleanup(change.stop)
        return change.start()

    def chat(self, query):
        response = self.client.post("/chat", json={"query": query})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_health_is_local(self):
        self.assertEqual(self.client.get("/health").json()["status"], "ok")
        self.post.assert_not_called()
        self.search.assert_not_called()

    def test_invalid_input_rejected_before_inference(self):
        for payload in [{}, {"query": "  "}, {"query": "a" * 4001},
                        {"query": "hello", "extra": True}]:
            with self.subTest(payload_keys=list(payload)):
                self.assertEqual(self.client.post("/chat", json=payload).status_code, 422)
        self.post.assert_not_called()

    def test_model_sentiment_triggers_review(self):
        self.post.side_effect = None
        decision = dict(intent="Technical Support", sentiment="Very Negative", urgent=False)
        self.post.return_value.json.return_value = {"message": {"content": json.dumps(decision)}}
        result = self.chat("This is the fifth time.")
        self.assertEqual(result["debug_info"]["classifier"], "ollama")
        self.assertTrue(result["escalate"])
        self.assertEqual(result["debug_info"]["sentiment"], "Very Negative")
        self.search.assert_not_called()

    def test_invalid_model_output_uses_rules(self):
        self.post.side_effect = None
        self.post.return_value.json.return_value = {"message": {"content": "invalid"}}
        result = self.chat("Hello")
        self.assertEqual(result["debug_info"]["classifier"], "rules")
        self.assertFalse(result["escalate"])

    def test_timeout_preserves_article_answer(self):
        self.search.return_value = KBArticle(id="kb001", topic="Reset",
                                             answer="Choose Forgot password.", score=0.89)
        result = self.chat("I forgot my password")
        self.assertEqual(result["intent"], "Technical Support")
        self.assertEqual(result["message"], self.search.return_value.answer)
        self.assertEqual(result["kb_article_found"]["score"], 0.89)
        self.assertFalse(result["escalate"])

    def test_missing_article(self):
        result = self.chat("What is your office address?")
        self.assertEqual(result["intent"], "General Inquiry")
        self.assertTrue(result["escalate"])
        self.assertIsNone(result["kb_article_found"])

    def test_search_failure_hides_internal_error(self):
        self.search.side_effect = RuntimeError("private details")
        result = self.chat("Login failed")
        self.assertTrue(result["escalate"])
        self.assertNotIn("private details", str(result))

    def test_urgent_overrides_feature_logging(self):
        result = self.chat("Urgent outage, please add a status page")
        self.assertTrue(result["debug_info"]["urgent"])
        self.assertTrue(result["escalate"])
        self.assertFalse(self.log.exists())

    def test_explicit_human_request(self):
        self.assertTrue(self.chat("I need a human agent")["escalate"])
        self.search.assert_not_called()

    def test_sales_follow_up(self):
        result = self.chat("Can I get a quote for 25 seats?")
        self.assertEqual(result["intent"], "Sales Lead")
        self.assertTrue(result["escalate"])

    def test_feature_log_redacts_email(self):
        result = self.chat("Please add dark mode for demo@example.org")
        self.assertEqual(result["intent"], "Product Feature Request")
        self.assertFalse(result["escalate"])
        record = json.loads(self.log.read_text(encoding="utf-8"))
        self.assertIn("dark mode", record["suggestion"])
        self.assertNotIn("demo@example.org", str(record))

    def test_log_failure_requires_review(self):
        self.replace(logic, "log_feature_request", side_effect=OSError())
        result = self.chat("Please add calendar sync")
        self.assertTrue(result["escalate"])
        self.assertIn("could not save", result["message"])


class FakeEncoder:
    """Give each distinct text an orthogonal vector for deterministic FAISS tests."""

    def __init__(self):
        self.ids = {}

    def encode(self, texts, convert_to_numpy=True):
        keys = [self.ids.setdefault(text, len(self.ids)) for text in texts]
        return np.eye(256, dtype=np.float32)[keys]


class KnowledgeTests(unittest.TestCase):
    def test_all_article_mappings(self):
        kb = KBManager(model=FakeEncoder())
        kb.initialize()
        self.assertGreaterEqual(len(kb.entries), 20)
        for entry in kb.entries:
            for text in [entry.topic, *entry.question_variants]:
                with self.subTest(article=entry.id, text=text):
                    self.assertEqual(kb.search_kb(text).id, entry.id)

    def test_unrelated_vector_below_threshold(self):
        kb = KBManager(model=FakeEncoder())
        self.assertIsNone(kb.search_kb("unmatched synthetic vector"))

    def test_duplicate_ids_rejected(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "kb.json"
            row = dict(id="abc", topic="Setup", answer="Open settings.")
            path.write_text(json.dumps([row, row]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unique"):
                KBManager(path, FakeEncoder()).initialize()


if __name__ == "__main__":
    unittest.main()
