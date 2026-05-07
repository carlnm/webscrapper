import requests
import json
import csv
import time
from bs4 import BeautifulSoup

def scrape_reddit() -> list[dict]:
    subreddits = [
        "https://www.reddit.com/r/Philippines"
    ]

    all_data = []
    for url in subreddits:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        subreddit_name = url.split("/")[-1]
        print(f"Scraping for {subreddit_name}") # Corrected "Scrapping"

        try:
            response = requests.get(url, headers=headers, timeout=10) # Corrected "response.get" to "requests.get"
            response.raise_for_status() # Corrected "rate_for_status" to "raise_for_status"

            soup = BeautifulSoup(response.content, "html.parser")

            subreddit_data = {
                "Subreddit_name" : subreddit_name,
                "url" : url,
                "title": soup.title.string if soup.title else "no title",
                "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S") # Corrected "scrapped_at"
            }

            topics = []

            for heading in soup.find_all(["h1","h2","h3","h4"]): # Corrected find_all to use a list []
                text = heading.get_text(strip = True)

                if text and len(text) > 3 :
                    if any(keyword in text.lower() for keyword in ["civil","flood control","transportation"]):
                        topics.append({
                            "title" : text,
                            "type": "ph_topic"
                        })
                
            discussion = []
            seen_url = set() # Corrected [] to set() so .add works

            for link in soup.find_all("a", href = True):
                text = link.get_text(strip=True)
                href = link["href"]

                if text and len(text) > 1 and "/comments/" in href and href not in seen_url:
                    seen_url.add(href)
                    discussion.append({
                        "title": text[:100] +"..." if len(text) >100 else text,
                        "url": href,
                        "type": "discussion"
                    })
            subreddit_data["ph_topic"] = topics
            subreddit_data["discussions"] = discussion
            all_data.append(subreddit_data)
            time.sleep(2)

        except Exception as e:
            print(f"error: {e}") # Corrected "erro"

    return all_data