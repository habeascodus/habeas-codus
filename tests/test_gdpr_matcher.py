"""Offline verification tests for GDPR taxonomy, hybrid RRF matcher, and stdio MCP server."""

from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

from gdpr.matcher import check_fact_pattern, corpus_stats, get_case, lookup_article
from gdpr.store import DEFAULT_DB_PATH, DEFAULT_TRACKER_JSONL, ensure_db
from gdpr.taxonomy import decompose_fact_pattern, normalize_articles

ROOT = Path(__file__).resolve().parent.parent


class GdprPrecedentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        assert DEFAULT_TRACKER_JSONL.exists(), "Local EnforcementTracker JSONL snapshot must exist."
        ensure_db(DEFAULT_DB_PATH)

    def test_article_normalization_hierarchy(self) -> None:
        arts = normalize_articles("Art. 5 (1) a) GDPR, Art. 6 (1) GDPR, Art. 32 GDPR")
        self.assertIn("Art. 5(1)(a)", arts)
        self.assertIn("Art. 5(1)", arts)
        self.assertIn("Art. 5", arts)
        self.assertIn("Art. 6(1)", arts)
        self.assertIn("Art. 6", arts)
        self.assertIn("Art. 32", arts)

    def test_corpus_stats_populated(self) -> None:
        stats = corpus_stats(DEFAULT_DB_PATH)
        self.assertGreaterEqual(stats["total_decisions"], 3400)
        self.assertGreaterEqual(stats["fined_decisions"], 3000)
        self.assertGreaterEqual(stats["gdprhub_deep_cases"], 30)

    def test_ai_scraping_fact_pattern_hybrid_match(self) -> None:
        res = check_fact_pattern(
            "We want to scrape public LinkedIn profiles to train an AI hiring model without notifying individuals",
            db_path=DEFAULT_DB_PATH,
            top_k=5,
        )
        qa = res["query_analysis"]
        self.assertIn("ai_profiling_scraping", qa["conduct_tags"])
        self.assertIn("transparency_privacy_notice", qa["conduct_tags"])
        self.assertGreater(res["cohort_statistics"]["cohort_size"], 50)
        self.assertIsNotNone(res["cohort_statistics"]["median_fine_eur"])
        self.assertEqual(len(res["top_precedents"]), 5)
        controllers = " ".join(p["controller"] for p in res["top_precedents"])
        self.assertTrue(
            "Clearview" in controllers or "OpenAI" in controllers,
            f"Expected Clearview/OpenAI precedents in top 5, got: {controllers}",
        )

    def test_breach_and_health_fact_pattern(self) -> None:
        res = check_fact_pattern(
            "A ransomware attack exposed unencrypted customer passwords and health records and we notified the DPA 10 days later",
            db_path=DEFAULT_DB_PATH,
            top_k=5,
        )
        qa = res["query_analysis"]
        self.assertIn("data_breach_inadequate_security", qa["conduct_tags"])
        self.assertIn("biometric_health_special_category", qa["conduct_tags"])
        self.assertNotIn("processor_dpa_contract", qa["conduct_tags"])
        self.assertGreater(res["cohort_statistics"]["fined_count"], 100)

    def test_dsar_erasure_and_marketing_patterns(self) -> None:
        dsar = check_fact_pattern(
            "We ignored a customer's deletion request and access request for three months",
            db_path=DEFAULT_DB_PATH,
            top_k=5,
        )
        self.assertIn("dsar_rights_failure", dsar["query_analysis"]["conduct_tags"])
        self.assertGreater(dsar["cohort_statistics"]["cohort_size"], 100)

        mkt = check_fact_pattern(
            "Sending promotional marketing SMS and telemarketing calls after users opted out",
            db_path=DEFAULT_DB_PATH,
            top_k=5,
        )
        self.assertIn("marketing_without_consent", mkt["query_analysis"]["conduct_tags"])

    def test_article_and_case_lookup(self) -> None:
        art32 = lookup_article("Art. 32", db_path=DEFAULT_DB_PATH, top_k=5)
        self.assertGreater(art32["total_matching_decisions"], 500)
        self.assertIsNotNone(art32["median_fine_eur"])
        case = get_case("ETid-1", db_path=DEFAULT_DB_PATH)
        self.assertIsNotNone(case)
        self.assertEqual(case["country"], "Austria")

    def test_fts5_punctuation_safety(self) -> None:
        # Must not raise sqlite3.OperationalError on unbalanced quotes, colons, or FTS keywords
        res = check_fact_pattern(
            'Art. 6(1)(a): "consent" OR NOT AND (cookies/SDKs) * ?',
            db_path=DEFAULT_DB_PATH,
            top_k=3,
        )
        self.assertIn("cookie_adtech_tracking", res["query_analysis"]["conduct_tags"])

    def test_stdio_mcp_server_offline(self) -> None:
        python_bin = ROOT / ".venv" / "bin" / "python"
        requests = [
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "test-client", "version": "0.1.0"},
                },
            },
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "check_gdpr_fact_pattern",
                    "arguments": {
                        "query": "Deploying third-party adtech tracking cookies before user consent",
                        "top_k": 3,
                    },
                },
            },
        ]
        stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
        proc = subprocess.run(
            [str(python_bin), "-m", "gdpr.mcp_server"],
            cwd=str(ROOT),
            input=stdin_payload,
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        responses = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual(len(responses), 3)
        self.assertEqual(responses[0]["id"], 1)
        tool_names = [t["name"] for t in responses[1]["result"]["tools"]]
        self.assertIn("check_gdpr_fact_pattern", tool_names)
        payload = json.loads(responses[2]["result"]["content"][0]["text"])
        self.assertIn("cookie_adtech_tracking", payload["query_analysis"]["conduct_tags"])


if __name__ == "__main__":
    unittest.main()
