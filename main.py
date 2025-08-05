from fastapi import FastAPI
from pydantic import BaseModel
import subprocess
import os
import json
from urllib.parse import urlparse

app = FastAPI()

class URLRequest(BaseModel):
    url: str

# @app.post("/scrape-email")
# def scrape_email(request: URLRequest):
#     # Remove old file
#     if os.path.exists("email_scraper\emails.json"):
#         os.remove("email_scraper\emails.json")
    
#     rurl = request.url
#     parsed_url = urlparse(rurl)
#     domain = parsed_url.netloc.replace("www.", "")
#     print(f"Domain to scrape: {domain}")
#     print(f"URL to scrape: {rurl}")

#     # Execute spider with given URL
#     result = subprocess.run(
#     ["scrapy", "crawl", "email_spider"],
#     cwd="email_scraper",  # <-- Set working directory to project root
#     capture_output=True,
#     text=True
# )

#     # Parse the JSON result
#     if os.path.exists("email_scraper\emails.json"):
#         with open("email_scraper\emails.json", "r") as f:
#             data = json.load(f)
#             emails = data.get("emails", [])
#             return {"email": emails[0] if emails else "NONE"}
    
#     return {"email": "NONE"}


@app.post("/scrape-email")
def scrape_email(request: URLRequest):
    if os.path.exists("email_scraper/emails.json"):
        os.remove("email_scraper/emails.json")

    rurl = request.url
    parsed_url = urlparse(rurl)
    domain = parsed_url.netloc.replace("www.", "")

    # Run scrapy spider with arguments using -a flag
    result = subprocess.run(
        ["scrapy", "crawl", "email_spider", "-a", f"start_url={rurl}", "-a", f"domain={domain}"],
        cwd="email_scraper",
        capture_output=True,
        text=True
    )

    # Optional: Log result output to console
    print(result.stdout)
    print(result.stderr)

    if os.path.exists("email_scraper/emails.json"):
        with open("email_scraper/emails.json", "r") as f:
            data = json.load(f)
            emails = data.get("emails", [])
            return {"email": emails[0] if emails else "NONE"}

    return {"email": "NONE"}

