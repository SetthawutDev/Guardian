import json
from playwright.sync_api import sync_playwright
from urllib.parse import urljoin, urlparse
from datetime import datetime
import os
import time  # put this at the top of the script

# 🎯 Keywords to flag
KEYWORDS = [
    "สล็อต",
    "เดิมพัน",
    "พนัน",
    "คาสิโน",
    "bet",
    "แทงบอล",
    "slot",
    "บาคาร่า",
    "โบนัส",
    "casino",
    "แทงบอลออนไลน์",
    "รูเล็ต",
    "หวย",
    "โป๊กเกอร์",
    "บ่อนพนัน",
    "jackpot",
    "poker",
    "เสี่ยงโชค",
    "ฟรีสปิน",
    "ล็อตเตอรี่",
    "เกมส์พนัน",
    "gambling",
    "roulette",
    "lottery",
    "free spin",
    "ยูฟ่าเบท",
    "UFABET",
    "ฝากถอน",
    "ไม่มีขั้นต่ำ",
    "เว็บตรง",
    "ไม่ผ่านเอเย่นต์",
    "คืนยอดเสีย",
    "ระบบออโต้",
    "สมัครสมาชิก",
    "บอลสเต็ป",
    "บอลเดี่ยว",
    "บอลสด",
    "สูงต่ำ",
    "เสือมังกร",
    "ยิงปลา",
    "อีสปอร์ต",
    "แทงปลา",
    "HUNSA99",
    "Jaosua789",
    "redkong89",
    "bonus",
    "เว็บพนัน",
    "เว็บแทงบอล",
    "เครดิตฟรี",
    "ทำเทิร์น",
]

SAFE_DOMAINS = [
    "ajax.googleapis.com",
    "cdnjs.cloudflare.com",
    "www.google-analytics.com",
    "x.com",
    "feeds.feedburner.com",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "googleads.g.doubleclick.net",
    "pagead2.googlesyndication.com",
    "www.googletagmanager.com",
    "www.facebook.com",
    "www.google.co.th",
    "image.cdend.com",
]

REDIRECT_DOMAINS = [
    "bit.ly",
    "ibit.ly",
    "tinyurl.com",
    "shorturl.at",
    "is.gd",
    "t.co",
    "rebrand.ly",
    "buff.ly",
    "shorte.st",
    "adf.ly",
]


def log_scan_completion(base_url, filename="scan_log.txt"):
    with open(filename, "a", encoding="utf-8") as log_file:
        log_file.write(base_url + "\n")


def log_daily_summary(
    base_url, clean_count, flagged_count, error_count, duration, folder="scan_summaries"
):
    os.makedirs(folder, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")
    filename = os.path.join(folder, f"summary_{today}.log")

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"[{now}] {base_url}\n")
        f.write(f"  ✅ Clean:   {clean_count}\n")
        f.write(f"  🔴 Flagged: {flagged_count}\n")
        f.write(f"  ⚠️ Error:   {error_count}\n")
        f.write(f"  ⏱ Duration: {duration} seconds\n")
        f.write("-" * 45 + "\n")


""" 
def log_daily_summary(
    base_url, clean_count, flagged_count, error_count, filename="scan_summary.log"
):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"[{now}] {base_url}\n")
        f.write(f"  ✅ Clean:   {clean_count}\n")
        f.write(f"  🔴 Flagged: {flagged_count}\n")
        f.write(f"  ⚠️ Error:   {error_count}\n")
        f.write("-" * 45 + "\n")
 """


def load_previously_scanned_urls(*files):
    scanned = set()
    for file in files:
        if os.path.exists(file):
            with open(file, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    for entry in data:
                        scanned.add(entry.get("url"))
                except json.JSONDecodeError:
                    pass
    return scanned


# 🔎 Extract all external links from tags
def extract_external_links(page, base_url):
    elements = page.locator("a, iframe, script, img")
    links = set()
    base_domain = urlparse(base_url).netloc

    for el in elements.all():
        src = el.get_attribute("src")
        href = el.get_attribute("href")
        raw_url = src or href
        if not raw_url:
            continue

        full_url = urljoin(base_url, raw_url)
        parsed = urlparse(full_url)

        if parsed.scheme in ["http", "https"] and parsed.netloc != base_domain:
            links.add(full_url)

    return list(links)


# ✅ Scan and classify URLs
def scan_links(page, urls, keywords):
    clean, flagged, error = [], [], []

    for url in urls:
        result = {"url": url, "status": "", "found_keywords": [], "error": ""}

        parsed = urlparse(url)
        ALREADY_SCANNED = load_previously_scanned_urls(
            "results_clean.json", "results_flagged.json", "results_error.json"
        )
        if url in ALREADY_SCANNED:
            print(f"⏩ Skipping already scanned: {url}")
            continue

        # ✅ Skip known safe domains
        if any(parsed.netloc.endswith(d) for d in SAFE_DOMAINS):
            print(f"⏭️ Skipping safe domain: {url}")
            continue

        # 🚨 Flag known redirector domains
        if any(parsed.netloc.endswith(d) for d in REDIRECT_DOMAINS):
            result["status"] = "flagged"
            result["found_keywords"] = ["redirector"]
            flagged.append(result)
            print(f"🚨 FLAGGED: Redirector domain matched → {url}")
            continue

        success = False
        max_attempts = 2  # 🔁 Retry once

        for attempt in range(max_attempts):
            try:
                print(f"🔎 Attempt {attempt+1}: {url}")
                page.goto(url, timeout=5000, wait_until="networkidle")
                content = page.content().lower()
                found = [kw for kw in keywords if kw in content]

                if found:
                    result["status"] = "flagged"
                    result["found_keywords"] = found
                    flagged.append(result)
                    print(f"  🚨 FOUND: {found}")
                else:
                    result["status"] = "clean"
                    clean.append(result)
                    print("  ✅ CLEAN")
                success = True
                break  # ✅ Done, no need to retry
            except Exception as e:
                err_text = str(e)
                if "interrupted by another navigation" in err_text:
                    result["error"] = "Redirected before page finished loading"
                elif "net::ERR_NAME_NOT_RESOLVED" in err_text:
                    result["error"] = "Domain not found or DNS failure"
                else:
                    result["error"] = err_text[:300]
                print(f"  ⚠️ ERROR: {result['error']} (attempt {attempt+1})")

        if not success:
            result["status"] = "error"
            error.append(result)

    return clean, flagged, error


def save_json_merged(new_data, filename):
    # Load old data if file exists
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            try:
                old_data = json.load(f)
            except json.JSONDecodeError:
                old_data = []
    else:
        old_data = []

    # Combine and remove duplicates by URL
    all_data = old_data + new_data
    unique_data = {entry["url"]: entry for entry in all_data}.values()

    # Save cleaned result
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(list(unique_data), f, indent=2, ensure_ascii=False)

    print(f"💾 Appended to {filename} ({len(unique_data)} unique entries)")


# 🚀 Main runner
def run_scan(base_url):
    start_time = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"\n🌐 Scanning: {base_url}")
        page.goto(base_url, timeout=15000, wait_until="domcontentloaded")

        links = extract_external_links(page, base_url)
        print(f"\n🔗 Found {len(links)} external links to scan...\n")

        clean, flagged, error = scan_links(page, links, KEYWORDS)

        # Save separate files
        save_json_merged(clean, "results_clean.json")
        save_json_merged(flagged, "results_flagged.json")
        save_json_merged(error, "results_error.json")

        # Summary
        print(f"\n✅ Scan complete:")
        print(f"  🟢 Clean:   {len(clean)}")
        print(f"  🔴 Flagged: {len(flagged)}")
        print(f"  ⚠️ Error:   {len(error)}")
        log_scan_completion(base_url)
        duration = round(time.time() - start_time, 2)  # seconds
        log_daily_summary(base_url, len(clean), len(flagged), len(error), duration)
        browser.close()


""" with open("../target_urls.json", "r", encoding="utf-8") as f:
    TARGET_URLS = json.load(f)

for url in TARGET_URLS:
    try:
        run_scan(url)
    except Exception as e:
        print(f"❌ Failed to scan {url}: {e}")
 """

run_scan(
    "https://www.037hd-movies.com/2025/07/03/heads-of-state-2025-%e0%b8%9c%e0%b8%b9%e0%b9%89%e0%b8%99%e0%b8%b3%e0%b8%aa%e0%b8%b2%e0%b8%a2%e0%b8%9a%e0%b8%b9%e0%b9%8a%e0%b8%81%e0%b8%b9%e0%b9%89%e0%b8%a7%e0%b8%b4%e0%b8%81%e0%b8%a4%e0%b8%95/"
)
