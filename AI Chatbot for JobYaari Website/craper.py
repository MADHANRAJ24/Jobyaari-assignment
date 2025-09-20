import requests
from bs4 import BeautifulSoup
import pandas as pd

BASE_URL = "https://www.jobyaari.com" # The actual URL
CATEGORIES = ["engineering-jobs", "science-jobs", "commerce-jobs", "education-jobs"] # Example URL slugs

def scrape_jobyaari():
    all_jobs = []
    for category in CATEGORIES:
        # NOTE: The actual URL structure and HTML tags/classes will need to be inspected
        # on the live website. The values below are placeholders.
        url = f"{BASE_URL}/category/{category}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all job posting containers (e.g., <div class="job-card">)
            job_cards = soup.find_all('div', class_='job-listing-card') # This class is an example
            
            for card in job_cards:
                job_data = {
                    "category": category.replace('-jobs', '').capitalize(),
                    "organization": card.find('h3', class_='org-name').text.strip(),
                    "vacancies": card.find('span', class_='vacancy-count').text.strip(),
                    "salary": card.find('span', class_='salary-info').text.strip(),
                    # ... extract other fields like age, experience, qualification 
                }
                all_jobs.append(job_data)
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            
    # Create a structured dataset [cite: 115]
    df = pd.DataFrame(all_jobs)
    df.to_csv('jobyaari_knowledge_base.csv', index=False)
    print("Scraping complete. Knowledge base saved to jobyaari_knowledge_base.csv")

if __name__ == "__main__":
    scrape_jobyaari()