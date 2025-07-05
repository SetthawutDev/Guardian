import os
from urllib.parse import urlparse
import json

# Get current folder (Extract Flagged Domain)
current_dir = os.path.dirname(__file__)

# Output file
output_path = os.path.join(current_dir, "flagged_domains_from_error.json")

# Input file: ../results_error.json
input_path = os.path.join(current_dir, "../results_error.json")

# Load error results
with open(input_path, "r", encoding="utf-8") as f:
    error_data = json.load(f)

domains = set()
skipped = 0

for entry in error_data:
    url = entry.get("url")
    if not url or not isinstance(url, str):
        skipped += 1
        continue

    try:
        domain = urlparse(url).netloc.lower()
        if domain:
            domains.add(domain)
    except:
        skipped += 1

# Save result
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(sorted(domains), f, indent=2)

print(f"✅ Saved {len(domains)} domains to: {output_path}")
if skipped > 0:
    print(f"⚠️ Skipped {skipped} invalid entries")
