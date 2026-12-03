import pandas as pd
import time
import random
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# ==========================================
# CONFIGURATION & SETTINGS
# ==========================================
CSV_FILE_PATH = "/Users/abisheekkj/Documents/own/automation/active_whatsapp_leads.csv"
BATCH_LIMIT = 15          # Number of messages to send in this test batch
QR_CODE_WAIT_TIME = 30    # Seconds allowed to scan the QR code

# Your exact pitch message layout with WizApp Team sign-off
PITCH_MESSAGE = (
    "Vanakkam {business_name} team! 👋\n"
    "I’m from WizApp. I came across your business profile on Google Maps and wanted to connect.\n\n"
    "We help local businesses grow online with two simple solutions:\n"
    "1. WhatsApp Automation: Set up 24/7 automated replies so you never miss customer inquiries about pricing, sizes, or availability after hours.\n"
    "2. Simple Business Websites: Build fast, clean websites to showcase your products and bring in more local customers.\n\n"
    "Would you be open to seeing a quick 1-minute demo of how this works for your business?\n\n"
    "Best regards,\n"
    "WizApp Team"
)

# ==========================================
# LOAD LEADS DATASET
# ==========================================
try:
    leads_dataframe = pd.read_csv(CSV_FILE_PATH)
    print(f"-> Successfully loaded {len(leads_dataframe)} leads from CSV.")
except Exception as e:
    print(f"[ERROR] Could not load CSV file: {e}")
    exit()

# ==========================================
# BROWSER INITIALIZATION
# ==========================================
print("-> Initializing Chrome WebDriver...")
chrome_options = webdriver.ChromeOptions()
# chrome_options.add_argument("--start-maximized")  # Uncomment if you want maximized window

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=chrome_options
)

# ==========================================
# WHATSAPP WEB AUTHENTICATION (QR CODE)
# ==========================================
print("-> Opening WhatsApp Web...")
driver.get("https://web.whatsapp.com")

print("=" * 58)
print(" ACTION REQUIRED: Please scan the QR code on WhatsApp Web.")
print(f" You have {QR_CODE_WAIT_TIME} seconds before automation starts...")
print("=" * 58)

time.sleep(QR_CODE_WAIT_TIME)

# ==========================================
# AUTOMATED OUTREACH LOOP
# ==========================================
successful_sends = 0
print(f"\n-> Starting automated batch of up to {BATCH_LIMIT} messages...")

for index, row in leads_dataframe.head(BATCH_LIMIT).iterrows():
    business_name = row["Business Name"]
    
    # Clean phone number from dataset
    raw_phone = str(row["Formatted Phone"]).replace("+", "").strip()
    
    # Format the customized message properly aligned for this specific business
    formatted_message = PITCH_MESSAGE.format(business_name=business_name)
    encoded_message = urllib.parse.quote(formatted_message)
    
    # Build direct click-to-chat WhatsApp Web URL with the aligned message
    whatsapp_link = f"https://wa.me/{raw_phone}?text={encoded_message}"
    
    current_step = index + 1
    print(f"\n[{current_step}/{BATCH_LIMIT}] Target: {business_name} ({raw_phone})")
    
    # Open the pre-filled link in Chrome
    driver.get(whatsapp_link)
    
    # Allow WhatsApp Web enough time to load the chat window and message preview (~9 seconds)
    time.sleep(9)
    
    try:
        # Target the main document body and simulate pressing 'ENTER' to send
        page_body = driver.find_element(By.TAG_NAME, "body")
        page_body.send_keys(Keys.ENTER)
        
        print(f"   [SUCCESS] Message dispatched to {business_name}")
        successful_sends += 1
        
        # ANTI-BAN DELAY: Random pause between 15 to 25 seconds to mimic human behavior
        cooldown_duration = random.randint(15, 25)
        print(f"   [WAIT] Pausing for {cooldown_duration} seconds before next lead...")
        time.sleep(cooldown_duration)
        
    except Exception as error_message:
        print(f"   [ERROR] Failed to send message to {business_name}. Details: {error_message}")
        time.sleep(5)

# ==========================================
# CLEANUP & COMPLETION
# ==========================================
print(f"\n-> Batch execution finished!")
print(f"-> Total messages successfully sent: {successful_sends}/{BATCH_LIMIT}")
print("-> Closing browser in 10 seconds...")

time.sleep(10)
driver.quit()