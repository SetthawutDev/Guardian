from playwright.sync_api import sync_playwright
from urllib.parse import urljoin, urlparse
import json


def find_target_urls(seed_url):
    found_urls = set()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print(f"🌐 Crawling seed: {seed_url}")
        page.goto(seed_url, timeout=10000, wait_until="domcontentloaded")

        links = page.locator("a").all()
        base_domain = urlparse(seed_url).netloc

        for link in links:
            href = link.get_attribute("href")
            if href:
                full_url = urljoin(seed_url, href)
                parsed = urlparse(full_url)
                # Filter for same domain only
                if parsed.scheme.startswith("http") and parsed.netloc == base_domain:
                    found_urls.add(full_url)

        browser.close()

    # Save to file
    with open("target_urls.json", "w", encoding="utf-8") as f:
        json.dump(sorted(found_urls), f, indent=2, ensure_ascii=False)
    print(f"✅ Saved {len(found_urls)} target URLs to target_urls.json")


# 👇 Replace with any seed site you trust
find_target_urls("https://www.037hd-movies.com/")
