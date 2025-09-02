import requests
from bs4 import BeautifulSoup
import re

# Month mapping including all possible month names from the errors
MONTH_MAP = {
    'January': 'JAN', 'February': 'FEB', 'March': 'MAR', 'April': 'APR', 'May': 'MAY', 'June': 'JUN',
    'July': 'JUL', 'August': 'AUG', 'September': 'SEP', 'October': 'OCT', 'November': 'NOV', 'December': 'DEC',
    'Jan': 'JAN', 'Feb': 'FEB', 'Mar': 'MAR', 'Apr': 'APR', 'May': 'MAY', 'Jun': 'JUN',
    'Jul': 'JUL', 'Aug': 'AUG', 'Sep': 'SEP', 'Oct': 'OCT', 'Nov': 'NOV', 'Dec': 'DEC',
    'Kanun ath-Thani': 'JAN', 'Shubat': 'FEB', 'Adar': 'MAR', 'Naysan': 'APR', 'Ayyar': 'MAY',
    'Haziran': 'JUN', 'Tammuz': 'JUL', 'Ab': 'AUG', 'Aylul': 'SEP', 'Tishrin al-Awwal': 'OCT',
    'Tishrin ath-Thani': 'NOV', 'Kanun al-Awwal': 'DEC'
}

# Initialize dictionaries to store the dates
EID_AL_FITR_DATES = {}
EID_AL_ADHA_DATES = {}

# Loop through the years 2011 to 2025
for year in range(2011, 2026):
    # Check two Hijri years to account for holidays spanning Gregorian years
    for hijri_offset in [0, 1]:
        hijri_year = 1448 - (2026 - year) - hijri_offset
        url = f"https://www.hijria.com/en/hijri-gregorian-calendar/south_sudan/{hijri_year}/"
        
        # Send request to the website
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                print(f"Failed to fetch data for {year} (Hijri {hijri_year}): HTTP {response.status_code}")
                continue
        except requests.RequestException as e:
            print(f"Request error for {year} (Hijri {hijri_year}): {e}")
            continue
        
        # Parse the HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the Islamic Events table
        table = soup.find('table', class_='table table-hover table-sm table-striped')
        if not table:
            print(f"No table found for {year} (Hijri {hijri_year})")
            continue
        
        # Iterate through table rows
        for row in table.find('tbody').find_all('tr'):
            cells = row.find_all('td')
            if len(cells) < 5:
                print(f"Invalid table row for {year} (Hijri {hijri_year})")
                continue
                
            holiday_name = cells[1].text.strip()
            gregorian_date = cells[4].text.strip()
            
            # Parse the Gregorian date (format: DD Month (Alternate Month) YYYY)
            try:
                # Regex to match "DD Month (Alternate Month) YYYY"
                date_match = re.match(r'(\d{1,2})\s+([A-Za-z\s-]+)\s+\([^)]+\)\s+(\d{4})', gregorian_date)
                if not date_match:
                    print(f"Error parsing date for {holiday_name} in {year} (Hijri {hijri_year}): {gregorian_date}")
                    continue
                    
                day = int(date_match.group(1))
                month = date_match.group(2).strip()  # Use the standard month name (e.g., November)
                greg_year = int(date_match.group(3))
                
                # Map the month to the standard abbreviation
                month = MONTH_MAP.get(month, None)
                if not month:
                    print(f"Unknown month for {holiday_name} in {year} (Hijri {hijri_year}): {gregorian_date}")
                    continue
                
                # Store the dates only if they fall within the target Gregorian year
                if greg_year == year and holiday_name in ['Eid al-Fitr', 'Eid al-Adha']:
                    if holiday_name == 'Eid al-Fitr':
                        EID_AL_FITR_DATES[greg_year] = (month, day)
                    elif holiday_name == 'Eid al-Adha':
                        EID_AL_ADHA_DATES[greg_year] = (month, day)
            except (ValueError, IndexError) as e:
                print(f"Error parsing date for {holiday_name} in {year} (Hijri {hijri_year}): {gregorian_date} ({e})")
                continue

# Output the results in the requested format
print("\nEID_AL_FITR_DATES = {")
for year, (month, day) in sorted(EID_AL_FITR_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")

print("\nEID_AL_ADHA_DATES = {")
for year, (month, day) in sorted(EID_AL_ADHA_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")