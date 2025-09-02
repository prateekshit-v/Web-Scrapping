from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from datetime import datetime
import time

# Initialize dictionaries to store Eid dates
EID_AL_ADHA_DATES = {}
EID_AL_FITR_DATES = {}

# Years to scrape
years = range(2012, 2026)

# Function to convert month abbreviation to uppercase
def format_month(month):
    return month[:3].upper()

# Set up Selenium WebDriver
options = webdriver.ChromeOptions()
options.add_argument('--headless')  # Run in headless mode
options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# Scrape data for each year
for year in years:
    url = f"https://www.timeanddate.com/holidays/rwanda/{year}"
    try:
        # Load page with Selenium
        driver.get(url)
        
        # Wait for the holidays table to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "holidays-table"))
        )
        
        # Parse HTML content
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Find the holidays table
        table = soup.find('table', id='holidays-table')
        if not table:
            print(f"No holidays table found for {year}")
            continue
            
        # Find all rows in the table body
        rows = table.find('tbody').find_all('tr')
        if not rows:
            print(f"No holiday rows found for {year}")
            continue
        
        found_holidays = False
        print(f"\nHolidays found for {year}:")
        for row in rows:
            cells = row.find_all('td')
            if len(cells) < 3:  # Ensure enough cells
                continue
                
            # Get holiday name and date
            holiday_name = cells[1].text.strip()  # Holiday name in second cell
            date_str = row.find('th', class_='nw').text.strip()
            print(f"  - {holiday_name} ({date_str})")  # Debug: log holiday names
            
            # Skip "observed" holidays and non-public holidays
            if "observed" in holiday_name.lower() or "season" in holiday_name.lower():
                continue
                
            # Parse date
            try:
                date_obj = datetime.strptime(f"{date_str} {year}", "%d %b %Y")
                month = format_month(date_obj.strftime("%B"))
                day = date_obj.day
                
                # Flexible matching for Eid holidays
                holiday_name_lower = holiday_name.lower().replace('-', ' ').replace('_', ' ')
                if "eid" in holiday_name_lower and "adha" in holiday_name_lower:
                    EID_AL_ADHA_DATES[year] = (month, day)
                    found_holidays = True
                    print(f"    Added Eid al-Adha: {month} {day}")
                elif "eid" in holiday_name_lower and "fitr" in holiday_name_lower:
                    EID_AL_FITR_DATES[year] = (month, day)
                    found_holidays = True
                    print(f"    Added Eid al-Fitr: {month} {day}")
                    
            except ValueError as e:
                print(f"Error parsing date '{date_str}' for {holiday_name} in {year}: {e}")
                continue
                
        if not found_holidays:
            print(f"No Eid holidays found for {year}")
                
    except Exception as e:
        print(f"Error fetching data for {year}: {e}")
        continue

# Close the WebDriver
driver.quit()

# Print the dictionaries in the required format
print("\nEID_AL_ADHA_DATES = {")
for year, (month, day) in sorted(EID_AL_ADHA_DATES.items()):
    print(f"    {year}: (\"{month}\", {day}),")
print("}")

print("\nEID_AL_FITR_DATES = {")
for year, (month, day) in sorted(EID_AL_FITR_DATES.items()):
    print(f"    {year}: (\"{month}\", {day}),")
print("}")