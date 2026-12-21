"""Снимки интерфейса и каталога файлов на временном стенде."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

Path("shots").mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    context = browser.new_context(viewport={"width": 1390, "height": 900},
        http_credentials={"username": "admin", "password": os.environ["ART_PASSWORD"], "origin": "http://localhost:8081"})
    page = context.new_page()
    page.goto("http://localhost:8081/artifactory/maven-central-cache/junit/junit/4.13.2/")
    page.wait_for_timeout(2000)
    page.screenshot(path="shots/files.png")
    url = "http://localhost:8082/ui/repos/tree/General/maven-central-cache/junit/junit/4.13.2/junit-4.13.2.jar"
    page.goto(url)
    page.wait_for_timeout(6500)
    if page.locator("input[type=password]").count():
        page.locator("input:not([type=password]):visible").first.fill("admin")
        page.locator("input[type=password]").first.fill(os.environ["ART_PASSWORD"])
        page.locator("input[type=password]").first.press("Enter")
        page.wait_for_timeout(6000)
    page.goto(url)
    page.wait_for_timeout(7000)
    if not page.locator("input[type=password]:visible").count():
        page.screenshot(path="shots/tree.png")
    browser.close()
