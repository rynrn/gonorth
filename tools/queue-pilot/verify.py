"""Run local regressions and optionally probe the public homepage."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def health():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel="msedge") as browser:
            page = browser.new_page(java_script_enabled=False, service_workers="block")
            url = "https://gonorth.co.il/"
            page.route("**/*", lambda route: route.continue_() if
                       route.request.url == url and route.request.method == "GET"
                       else route.abort())
            response = page.goto(url, wait_until="domcontentloaded", timeout=20000)
            return response.status if response else None


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--public-health", action="store_true")
    args = parser.parse_args()
    tests = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(Path(__file__).parent), "-v"])
    report = {"regression_exit": tests.returncode}
    code = tests.returncode
    if args.public_health:
        try:
            status = health()
            report["public_http_status"] = status
            if status != 200:
                code = 1
        except Exception as exc:
            report["health_environment_or_transport_error"] = type(exc).__name__
            code = 2
    print(json.dumps(report))
    sys.exit(code)
