from playwright.sync_api import sync_playwright

def scrape_profile(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        data = page.content()
        browser.close()
    return data