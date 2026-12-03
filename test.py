import re
import requests
from bs4 import BeautifulSoup
import pandas as pd

# Load your full leads CSV dataset
csv_path = "/Users/abisheekkj/Documents/own/automation/active_whatsapp_leads.csv"
df = pd.read_csv(csv_path)

emails = []
headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}
email_regex = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

print(f"Scanning {len(df)} leads for email addresses...")

for index, row in df.iterrows():
    # Check if 'Website' column exists and has a valid URL
    website = row.get("Website", None)
    
    if pd.isna(website) or not str(website).startswith("http"):
        emails.append("N/A")
        continue
        
    try:
        response = requests.get(website, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find all email patterns in the website text
        found_emails = set(re.findall(email_regex, soup.text))
        
        # Filter out junk file extensions
        valid_emails = [
            e for e in found_emails 
            if not any(ext in e.lower() for ext in ['.png', '.jpg', '.gif', '.css', '.js', '.svg'])
        ]
        
        if valid_emails:
            emails.append(valid_emails[0])
            print(f"[{index+1}/{len(df)}] Found: {valid_emails[0]} for {row.get('Business Name', 'Unknown')}")
        else:
            emails.append("N/A")
            
    except Exception:
        emails.append("N/A")

# Safely assign back since lengths now match 1:1
df['Extracted Email'] = emails

# Save to a new updated file
output_path = "/Users/abisheekkj/Documents/own/automation/leads_with_emails.csv"
df.to_csv(output_path, index=False)
print(f"\nExtraction complete! Saved updated dataset to: {output_path}")