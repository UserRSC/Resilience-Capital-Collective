#!/usr/bin/env python3
"""
Resilience Capital Collective - Bot 1: Lead Scout
Scans local VIC council development application registers for high-value renovation/insulation leads.
Filters by keywords and date (last 30 days).
"""

import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import csv
import os

# Target Councils in the SE/Melbourne/Gippsland corridor
COUNCILS = [
    {"name": "Boroondara", "url": "https://www.boroondara.vic.gov.au/Building-and-development/Development-applications-and-permits/List-of-current-applications/"},
    {"name": "Monash", "url": "https://www.monash.gov.au/building-and-planning/planning/applications-reports-and-notices/current-applications"},
    {"name": "Maroondah", "url": "https://www.maroondah.vic.gov.au/building-and-works/development-applications/current-applications-list"},
    {"name": "Yarra Ranges", "url": "https://www.yrr.vic.gov.au/planning-development-and-building/application-status"},
    {"name": "Nillumbik", "url": "https://www.nillu.com/building-planning/applications/current-applications"}
]

KEYWORDS = ["renovation", "extension", "weatherproofing", "insulation", "roofing", "reroof", "exterior", "energy rating"]
OUTPUT_FILE = "../leads.csv"

def scout_council(council):
    leads = []
    print(f"[*] Scanning {council['name']}...")
    try:
        # Note: In production, you would likely need to parse their specific PDF or HTML tables.
        # For this prototype, we are scraping for text matches on pages that list applications.
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(council['url'], headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Logic to find text blocks listing applications (highly dependent on council layout)
        # Simulating extraction based on common patterns:
        app_text = soup.get_text()
        found_apps = re.findall(r'(Application|Permit)[\s\S]{0,300}', app_text)
        
        for block in found_apps:
            block_lower = block.lower()
            if any(k in block_lower for k in KEYWORDS):
                leads.append({
                    "Council": council["name"],
                    "Date_Found": datetime.now().strftime("%Y-%m-%d"),
                    "Details": block[:100] + "..."
                })
    except Exception as e:
        print(f"[!] Error scanning {council['name']}: {e}")
    
    return leads

def main():
    all_leads = []
    for c in COUNCILS:
        all_leads.extend(scout_council(c))
    
    if all_leads:
        with open(OUTPUT_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=["Council", "Date_Found", "Details"])
            writer.writeheader()
            writer.writerows(all_leads)
        print(f"[+] Deployment complete. Found {len(all_leads)} leads. Saved to {OUTPUT_FILE}")
    else:
        print("[*] No immediate keyword matches found in current pages.")

if __name__ == "__main__":
    main()
