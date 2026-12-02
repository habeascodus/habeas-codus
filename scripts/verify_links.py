#!/usr/bin/env python3
"""Verify internal file links and external HTTP(S) URLs across repository Markdown & JSON files."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
RAW_URL_RE = re.compile(r"https?://[^\s<>\"'`\)\]]+")

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

# Domains known to deploy Cloudflare/Akamai bot challenges to automated HTTP clients
# even when pages are live in browsers; treat HTTP 403/429 on these as bot-challenge
# warnings rather than broken 404s, while strictly failing any 404/410/5xx or DNS error.
BOT_CHALLENGE_DOMAINS = {
    "www.uber.com",
    "uber.com",
    "openai.com",
    "www.openai.com",
    "platform.claude.com",
    "www.courtlistener.com",
    "www.sec.gov",
    "ironcladapp.com",
}


def iter_repo_files(root: Path) -> Iterable[Path]:
    for ext in ("*.md", "*.json"):
        for path in sorted(root.rglob(ext)):
            rel = path.relative_to(root)
            if any(part.startswith(".") for part in rel.parts):
                continue
            if rel.parts[0] in {"node_modules", ".venv", "dist", "build"}:
                continue
            yield path


def extract_links(root: Path) -> tuple[list[tuple[Path, str]], set[str]]:
    internal_links: list[tuple[Path, str]] = []
    external_urls: set[str] = set()

    for path in iter_repo_files(root):
        text = path.read_text(encoding="utf-8")
        for match in MD_LINK_RE.finditer(text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://")):
                external_urls.add(target.rstrip(".,;:"))
            elif target.startswith("#") or target.startswith("mailto:"):
                continue
            else:
                clean_target = target.split("#", 1)[0]
                if clean_target:
                    internal_links.append((path, clean_target))
        for match in RAW_URL_RE.finditer(text):
            url = match.group(0).rstrip(".,;:")
            external_urls.add(url)

    return internal_links, external_urls


def check_internal(root: Path, links: list[tuple[Path, str]]) -> list[str]:
    failures: list[str] = []
    for source_file, rel_target in links:
        if rel_target.startswith("file://"):
            resolved = Path(rel_target.removeprefix("file://"))
        else:
            resolved = (source_file.parent / rel_target).resolve()
        if not resolved.exists():
            failures.append(f"MISSING INTERNAL: {source_file.relative_to(root)} -> {rel_target}")
    return failures


def check_one_url(url: str, timeout: float = 12.0) -> tuple[str, int | str, str]:
    req = urllib.request.Request(
        url,
        method="GET",
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return url, resp.status, "OK"
    except urllib.error.HTTPError as exc:
        host = urllib.request.urlparse(url).netloc.lower()
        if exc.code in (403, 429) and host in BOT_CHALLENGE_DOMAINS:
            return url, exc.code, "WARN_BOT_CHALLENGE"
        return url, exc.code, f"HTTP_ERROR: {exc.reason}"
    except Exception as exc:  # noqa: BLE001
        return url, "ERR", str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify internal and external links in habeas-codus.")
    parser.add_argument("--check-internal", action="store_true", help="Check relative file links.")
    parser.add_argument("--check-external", action="store_true", help="Check external http(s) URLs.")
    parser.add_argument("--max-workers", type=int, default=10, help="Concurrent HTTP requests.")
    args = parser.parse_args()

    if not args.check_internal and not args.check_external:
        args.check_internal = True
        args.check_external = True

    internal_links, external_urls = extract_links(ROOT)
    exit_code = 0

    if args.check_internal:
        internal_failures = check_internal(ROOT, internal_links)
        print(f"Internal links checked: {len(internal_links)} | failures: {len(internal_failures)}")
        for item in internal_failures:
            print(f"  [FAIL] {item}")
        if internal_failures:
            exit_code = 1

    if args.check_external:
        forbidden = [u for u in external_urls if "vertexaisearch.cloud.google.com" in u]
        if forbidden:
            print(f"  [FAIL] Found forbidden search redirect URLs: {forbidden}")
            exit_code = 1

        results: list[tuple[str, int | str, str]] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.max_workers) as pool:
            for res in pool.map(check_one_url, sorted(external_urls)):
                results.append(res)

        failures = [r for r in results if r[2] not in ("OK", "WARN_BOT_CHALLENGE")]
        warnings = [r for r in results if r[2] == "WARN_BOT_CHALLENGE"]
        print(
            f"External URLs checked: {len(results)} | ok: {len(results) - len(failures) - len(warnings)} "
            f"| bot-challenge warnings: {len(warnings)} | failures: {len(failures)}"
        )
        for url, code, status in warnings:
            print(f"  [WARN] ({code}) {url}")
        for url, code, status in failures:
            print(f"  [FAIL] ({code}) {url} -> {status}")
        if failures:
            exit_code = 1

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
