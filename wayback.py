import waybackpy
import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import re
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime
from requests.exceptions import RequestException, ConnectionError

def get_wayback_snapshots(url, start_year, end_year):
    """Retrieve available Wayback Machine snapshots using CDX API."""
    snapshots = []
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    # Initialize session with retries
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[429, 503])
    session.mount('https://', HTTPAdapter(max_retries=retries))
    
    # CDX API URL with reduced limit
    from_date = f"{start_year}0101"
    to_date = f"{end_year}1231"
    cdx_url = (
        f"https://web.archive.org/cdx/search/cdx?from={from_date}&to={to_date}"
        f"&gzip=false&url={url}&showResumeKey=true&limit=1000"
    )
    
    try:
        response = session.get(cdx_url, headers={"User-Agent": user_agent}, timeout=10)
        response.raise_for_status()
        
        # Parse CDX response (each line is a snapshot)
        for line in response.text.splitlines():
            if line.strip():  # Ignore empty lines
                fields = line.split()
                if len(fields) >= 2:
                    timestamp_str = fields[1]  # Timestamp like "20200622221912"
                    try:
                        timestamp = datetime.strptime(timestamp_str, "%Y%m%d%H%M%S")
                        if start_year <= timestamp.year <= end_year:
                            # Construct archive URL
                            archive_url = f"https://web.archive.org/web/{timestamp_str}/{url}"
                            snapshots.append((archive_url, timestamp))
                            print(f"Found snapshot for {timestamp.year}: {archive_url}")
                    except ValueError as e:
                        print(f"Invalid timestamp format: {timestamp_str}, error: {e}")
    except requests.exceptions.RequestException as e:
        print(f"Error retrieving snapshots: {e}")
    finally:
        session.close()
    
    return snapshots

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from requests.exceptions import RequestException, ConnectionError
from bs4 import BeautifulSoup
import requests
from datetime import datetime
import re
import time

def parse_holidays_from_page(url):
    """Parse holiday data from a Wayback Machine archived page."""
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=2, status_forcelist=[429, 503], connect=5, read=5)
    session.mount('https://', HTTPAdapter(max_retries=retries))
    
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    holidays = []
    
    try:
        while url:  # Handle pagination
            print(f"Fetching page: {url}")
            response = session.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Find all holiday containers
            holiday_containers = soup.find_all("div", class_="card_events")
            print(f"Found {len(holiday_containers)} holiday containers")
            
            for container in holiday_containers:
                try:
                    # Extract date components from div.event_date
                    date_div = container.find("div", class_="event_date")
                    if not date_div:
                        print(f"No event_date div found in container: {container.get_text(strip=True)}")
                        continue
                    
                    # Get day, month, year from p tags
                    date_elements = date_div.find_all("p")
                    if len(date_elements) < 3:
                        print(f"Incomplete date elements in container: {container.get_text(strip=True)}")
                        continue
                    
                    day = date_elements[0].get_text(strip=True)
                    month = date_elements[1].get_text(strip=True)
                    year = date_elements[2].get_text(strip=True)
                    
                    # Validate day and year
                    if not re.match(r"^\d{2}$", day) or not re.match(r"^\d{4}$", year):
                        print(f"Invalid day ({day}) or year ({year}) in container: {container.get_text(strip=True)}")
                        continue
                    
                    # Extract holiday name from h3.hol_title
                    holiday_name_elem = container.find("h3", class_="hol_title")
                    if not holiday_name_elem:
                        print(f"No holiday name found in container: {container.get_text(strip=True)}")
                        continue
                    holiday_name = holiday_name_elem.get_text(strip=True)
                    
                    # Construct and parse date
                    date_str = f"{day} {month} {year}"
                    for date_format in ["%d %B %Y", "%d %b %Y"]:
                        try:
                            parsed_date = datetime.strptime(date_str, date_format)
                            formatted_date = parsed_date.strftime("%Y-%m-%d")
                            holidays.append((formatted_date, holiday_name))
                            print(f"Parsed holiday: {formatted_date} - {holiday_name}")
                            break
                        except ValueError:
                            continue
                    else:
                        print(f"Could not parse date: {date_str} in {url}")
                except Exception as e:
                    print(f"Error parsing container in {url}: {e}")
            
            # Check for pagination "Next" link
            next_link = soup.find("a", string="Next")
            if next_link and next_link.get("href"):
                next_url = f"https://web.archive.org{next_link['href']}"
                print(f"Following pagination to {next_url}")
                url = next_url
                time.sleep(2)  # Avoid rate-limiting
            else:
                url = None
            
        if not holidays:
            print(f"No holidays parsed from {url}")
        return holidays
    except (RequestException, ConnectionError) as e:
        print(f"Error fetching page {url}: {e}")
        return []
    finally:
        session.close()

def main():
    target_url = "http://www.gov.rw/holidays"
    start_year = 2019
    end_year = 2025
    output_file = "holidays.json"

    # For testing, limit to the 2020 snapshot
    # snapshots = [("https://web.archive.org/web/20200622221912/http://www.gov.rw/holidays", datetime(2020, 6, 22))]
    # Uncomment to process all snapshots
    snapshots = get_wayback_snapshots(target_url, start_year, end_year)
    
    if not snapshots:
        print("No snapshots retrieved. Check network or API status.")
        return

    all_holidays = {}
    for archive_url, timestamp in snapshots:
        year = timestamp.year
        print(f"Processing snapshot for year {year}: {archive_url}")
        holidays = parse_holidays_from_page(archive_url)
        
        for date, name in holidays:
            all_holidays[date] = name
        
        time.sleep(2)  # Avoid rate-limiting

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_holidays, f, indent=4, sort_keys=True)
    
    print(f"Holidays saved to {output_file}. Total holidays: {len(all_holidays)}")

if __name__ == "__main__":
    main()