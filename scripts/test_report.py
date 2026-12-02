"""Run the tests and write an HTML report to reports/test-report.html.

Usage (from the project folder, with the virtual environment active):

    python scripts/test_report.py                       # all tests, UI on Chromium
    python scripts/test_report.py tests/api             # only the API tests
    python scripts/test_report.py -m unit               # only the unit tests
    python scripts/test_report.py tests/e2e --browser chromium --browser firefox --browser webkit
    python scripts/test_report.py --open                # open the report in the browser afterwards

Every argument except --open is passed straight to pytest. The script exits with pytest's
exit code, so it can also be used in CI. Uses only pytest's built-in JUnit XML output:
no extra packages needed.
"""

import html
import os
import re
import subprocess
import sys
import webbrowser
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_DIR / "reports"
XML_FILE = REPORTS_DIR / "junit.xml"
HTML_FILE = REPORTS_DIR / "test-report.html"

LAYERS = {"unit": "Unit tests", "api": "API tests", "e2e": "UI tests (Playwright)"}
BROWSER_NAMES = {"chromium": "Chromium", "firefox": "Firefox", "webkit": "WebKit"}
BROWSER_ID = re.compile(r"\[(chromium|firefox|webkit)(?:-([^\]]*))?\]$")


@dataclass(frozen=True)
class TestResult:
    layer: str
    file: str
    name: str
    browser: str
    status: str  # passed | failed | skipped
    seconds: float
    detail: str


# --- Running pytest --------------------------------------------------------------


def run_pytest(pytest_args: list[str]) -> int:
    REPORTS_DIR.mkdir(exist_ok=True)
    command = [sys.executable, "-m", "pytest", *pytest_args, f"--junitxml={XML_FILE}"]
    print("Running:", " ".join(command[1:]))
    return subprocess.call(command, cwd=PROJECT_DIR)


# --- Reading the results ---------------------------------------------------------


def read_results(xml_file: Path) -> tuple[list[TestResult], ET.Element]:
    root = ET.parse(xml_file).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    return [_to_result(case) for case in suite.iter("testcase")], suite


def _to_result(case: ET.Element) -> TestResult:
    module = case.get("classname", "")
    parts = module.split(".")
    layer = parts[1] if len(parts) > 1 and parts[0] == "tests" else "other"

    name, browser = case.get("name", ""), ""
    match = BROWSER_ID.search(name)
    if match:
        browser = match.group(1)
        name = name[: match.start()] + (f" [{match.group(2)}]" if match.group(2) else "")

    problem = case.find("failure")
    if problem is None:
        problem = case.find("error")
    if problem is not None:
        status = "failed"
        detail = f"{problem.get('message') or ''}\n{problem.text or ''}".strip()
    else:
        status = "skipped" if case.find("skipped") is not None else "passed"
        detail = ""

    return TestResult(
        layer=layer,
        file=parts[-1],
        name=name.removeprefix("test_").replace("_", " "),
        browser=browser,
        status=status,
        seconds=float(case.get("time", 0)),
        detail=detail,
    )


# --- Writing the HTML ------------------------------------------------------------


def render(results: list[TestResult], suite: ET.Element) -> str:
    counts = Counter(result.status for result in results)
    layers = [key for key in LAYERS if any(result.layer == key for result in results)]
    browsers = sorted({result.browser for result in results if result.browser})

    stamp = suite.get("timestamp", "")
    when = datetime.fromisoformat(stamp).strftime("%d %b %Y, %H:%M") if stamp else ""
    meta = [when, f"{len(results)} tests", f"{float(suite.get('time', 0)):.0f} s"]
    meta.append(f"database: {_database_engine()}")
    if browsers:
        meta.append("browsers: " + ", ".join(BROWSER_NAMES[browser] for browser in browsers))

    if counts["failed"]:
        banner = f'<div class="banner bad">✗ {counts["failed"]} of {len(results)} tests failed</div>'
    else:
        banner = f'<div class="banner ok">✓ All {len(results)} tests passed</div>'

    cards = "".join(_card(key, [r for r in results if r.layer == key]) for key in layers)
    sections = "".join(_section(key, [r for r in results if r.layer == key]) for key in layers)

    return PAGE.format(meta=" · ".join(meta), banner=banner, cards=cards, sections=sections)


def _database_engine() -> str:
    """Same rule as config/settings.py: the environment wins, then .env, then MySQL."""
    engine = os.environ.get("DB_ENGINE") or dotenv_values(PROJECT_DIR / ".env").get("DB_ENGINE") or "mysql"
    return {"mysql": "MySQL", "sqlite": "SQLite"}.get(engine.lower(), engine)


def _card(layer: str, results: list[TestResult]) -> str:
    passed = sum(result.status == "passed" for result in results)
    per_browser = defaultdict(lambda: [0, 0])
    for result in results:
        if result.browser:
            per_browser[result.browser][0] += result.status == "passed"
            per_browser[result.browser][1] += 1
    extra = "".join(f'<div class="sub">{b}: {p}/{t}</div>' for b, (p, t) in sorted(per_browser.items()))
    return (
        f'<div class="card"><div class="label">{LAYERS[layer]}</div>'
        f'<div class="big">{passed}/{len(results)}</div>{extra}</div>'
    )


def _section(layer: str, results: list[TestResult]) -> str:
    show_browser = any(result.browser for result in results)
    rows = []
    for result in results:
        detail = f"<pre>{html.escape(result.detail)}</pre>" if result.detail else ""
        browser_cell = f"<td>{result.browser}</td>" if show_browser else ""
        rows.append(
            f"<tr><td>{html.escape(result.file)}</td><td>{html.escape(result.name)}{detail}</td>"
            f'{browser_cell}<td><span class="badge {result.status}">{result.status}</span></td>'
            f'<td class="num">{result.seconds:.2f}s</td></tr>'
        )
    browser_head = "<th>Browser</th>" if show_browser else ""
    return (
        f"<h2>{LAYERS[layer]} <small>{len(results)}</small></h2><table><thead><tr><th>File</th>"
        f'<th>Test</th>{browser_head}<th>Result</th><th class="num">Time</th></tr></thead>'
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Morning Cafe test report</title>
<style>
  :root {{ --bg: #f7f2ec; --card: #fff; --text: #2b1d14; --muted: #7a6656;
          --ok: #2f7d4f; --bad: #b03a2e; --line: #eadfd4; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, "Segoe UI", sans-serif;
         background: var(--bg); color: var(--text); }}
  main {{ max-width: 1100px; margin: 0 auto; padding: 2rem 1rem 3rem; }}
  h1 {{ margin: 0 0 .25rem; }}
  .meta {{ color: var(--muted); margin: 0 0 1.5rem; }}
  .banner {{ padding: 1rem 1.25rem; border-radius: 14px; color: #fff; font-weight: 700;
            font-size: 1.2rem; margin-bottom: 1.25rem; }}
  .banner.ok {{ background: var(--ok); }}
  .banner.bad {{ background: var(--bad); }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px;
          padding: 1rem 1.2rem; }}
  .label, .sub {{ color: var(--muted); }}
  .label {{ font-size: .9rem; }}
  .sub {{ font-size: .85rem; }}
  .big {{ font-size: 2rem; font-weight: 800; }}
  h2 {{ margin: 2rem 0 .6rem; }}
  h2 small {{ color: var(--muted); font-weight: 500; font-size: 1rem; }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--line);
          font-size: .92rem; }}
  th, td {{ padding: .55rem .8rem; border-bottom: 1px solid var(--line);
           text-align: left; vertical-align: top; }}
  th {{ background: #fbf6f0; font-weight: 600; }}
  .num {{ text-align: right; white-space: nowrap; }}
  .badge {{ display: inline-block; padding: .1rem .6rem; border-radius: 999px; font-size: .8rem;
           font-weight: 700; color: #fff; }}
  .badge.passed {{ background: var(--ok); }}
  .badge.failed {{ background: var(--bad); }}
  .badge.skipped {{ background: #999; }}
  pre {{ white-space: pre-wrap; background: #fdecea; padding: .6rem; border-radius: 8px; font-size: .8rem; }}
</style>
</head>
<body>
<main>
  <h1>Morning Cafe · test report</h1>
  <p class="meta">{meta}</p>
  {banner}
  <div class="cards">{cards}</div>
  {sections}
</main>
</body>
</html>
"""


# --- Main ------------------------------------------------------------------------


def main(argv: list[str]) -> int:
    open_report = "--open" in argv
    pytest_args = [arg for arg in argv if arg != "--open"]

    exit_code = run_pytest(pytest_args)
    if not XML_FILE.exists():
        print("No results were written (pytest could not start). See the output above.")
        return exit_code or 1

    results, suite = read_results(XML_FILE)
    HTML_FILE.write_text(render(results, suite), encoding="utf-8")
    print(f"\nReport: {HTML_FILE.as_uri()}")
    if open_report:
        webbrowser.open(HTML_FILE.as_uri())
    return exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
