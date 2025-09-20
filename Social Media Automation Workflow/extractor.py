import pandas as pd
from pytrends.request import TrendReq
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import time

# gspread setup
SCOPE = ['https://www.googleapis.com/auth/spreadsheets', "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
CREDS = ServiceAccountCredentials.from_json_keyfile_name('service_account.json', SCOPE) 
CLIENT = gspread.authorize(CREDS)
SHEET_NAME = "AI Social Media Automation" 
sheet = CLIENT.open(SHEET_NAME).sheet1

# Keywords to search for in Google Trends
KEYWORDS = ["job notification", "admit card", "sarkari result", "exam results"]

# --- SCRIPT ---
def get_trending_data():
    """Fetches trending data from Google Trends for a list of keywords."""
    pytrends = TrendReq(hl='en-US', tz=330)
    
    # Using 'related_queries' which gives rising search terms
    all_trends = set()
    for keyword in KEYWORDS:
        pytrends.build_payload([keyword], cat=0, timeframe='now 1-d', geo='IN', gprop='')
        related_queries = pytrends.related_queries()
        rising_queries = related_queries[keyword]['rising']
        if rising_queries is not None:
            for index, row in rising_queries.iterrows():
                all_trends.add(row['query'])
        time.sleep(2) # To avoid rate limiting
        
    return list(all_trends)

def update_google_sheet(trends):
    """Updates the Google Sheet with new, non-duplicate trends."""
    # Get existing topics to avoid duplicates [cite: 48]
    existing_topics = set(sheet.col_values(1)[1:]) # Assuming 'Topic' is in column 1
    
    new_rows = []
    for topic in trends:
        if topic not in existing_topics:
            # Add new topic with a default status for categorization
            new_rows.append([topic, "", "Pending Categorization"])
            
    if new_rows:
        sheet.append_rows(new_rows, value_input_option='USER_ENTERED')
        print(f"Added {len(new_rows)} new topics to the sheet.")
    else:
        print("No new topics found.")

if __name__ == "__main__":
    print("Fetching trending job topics...")
    trending_topics = get_trending_data()
    print(f"Found {len(trending_topics)} potential topics.")
    update_google_sheet(trending_topics)