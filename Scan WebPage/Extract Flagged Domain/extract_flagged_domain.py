import os
from urllib.parse import urlparse
import json

# ✅ Get the current directory of this script
current_dir = os.path.dirname(__file__)
output_path = os.path.join(current_dir, "flagged_domains.json")

# Load flagged results
with open(
    os.path.join(current_dir, "../results_flagged.json"), "r", encoding="utf-8"
) as f:
    flagged_data = json.load(f)

# Extract domains
domains = set()
for entry in flagged_data:
    url = entry.get("url", "")
    if url:
        domain = urlparse(url).netloc.lower()
        domains.add(domain)

# ✅ Save to Extract Flagged Domain/flagged_domains.json
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(sorted(domains), f, indent=2)

print(f"✅ Saved to: {output_path}")
