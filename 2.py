import requests
from bs4 import BeautifulSoup
import re
import time

# Month mapping including all possible month names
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
MAWLID_DATES = {}
ISRA_AND_MIRAJ_DATES = {}
ISLAMIC_NEW_YEAR_DATES = {}
ASHURA_DATES = {}

# Generate unique Hijri years (1379–1447 for 1959–2025)
hijri_years = set(range(1379, 1448))

for hijri_year in hijri_years:
    url = f"https://www.hijria.com/en/hijri-gregorian-calendar/somalia/{hijri_year}/"
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        print(f"Fetching URL: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        time.sleep(3)  # Increased delay to avoid rate limiting
        if response.status_code != 200:
            print(f"Failed to fetch data for Hijri {hijri_year}: HTTP {response.status_code}")
            continue
    except requests.RequestException as e:
        print(f"Request error for Hijri {hijri_year}: {e}")
        continue
    
    # Parse the HTML content
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Find the Islamic Events table
    table = soup.find('table', class_='table table-hover table-sm table-striped')
    if not table:
        print(f"No table found for Hijri {hijri_year}")
        continue
    
    # Iterate through table rows
    for row in table.find('tbody').find_all('tr'):
        cells = row.find_all('td')
        if len(cells) < 5:
            print(f"Invalid table row for Hijri {hijri_year}: {cells}")
            continue
            
        holiday_name = cells[1].text.strip()
        gregorian_date = cells[4].text.strip()
        
        # Parse the Gregorian date (format: DD Month (Alternate Month) YYYY)
        try:
            date_match = re.match(r'(\d{1,2})\s+([A-Za-z\s-]+)\s+\([^)]+\)\s+(\d{4})', gregorian_date)
            if not date_match:
                print(f"Error parsing date for {holiday_name} in Hijri {hijri_year}: {gregorian_date}")
                continue
                
            day = int(date_match.group(1))
            month = date_match.group(2).strip()
            greg_year = int(date_match.group(3))
            
            # Map the month to the standard abbreviation
            month = MONTH_MAP.get(month, None)
            if not month:
                print(f"Unknown month for {holiday_name} in Hijri {hijri_year}: {gregorian_date}")
                continue
            
            # Store the dates only if they fall within 1960–2025
            if 1960 <= greg_year <= 2025:
                if holiday_name == 'Eid al-Fitr':
                    EID_AL_FITR_DATES[greg_year] = (month, day)
                elif holiday_name == 'Eid al-Adha':
                    EID_AL_ADHA_DATES[greg_year] = (month, day)
                elif holiday_name in ['Mawlid al-Nabi', 'Prophet\'s Birthday']:
                    MAWLID_DATES[greg_year] = (month, day)
                elif holiday_name in ['Isra and Mi\'raj', 'Israa and Meraaj']:
                    ISRA_AND_MIRAJ_DATES[greg_year] = (month, day)
                elif holiday_name == 'Islamic New Year':
                    ISLAMIC_NEW_YEAR_DATES[greg_year] = (month, day)
                elif holiday_name == 'Ashura':
                    ASHURA_DATES[greg_year] = (month, day)
        except (ValueError, IndexError) as e:
            print(f"Error parsing date for {holiday_name} in Hijri {hijri_year}: {gregorian_date} ({e})")
            continue

# Merge with provided dictionaries
EID_AL_FITR_DATES.update({
    2000: ('DEC', 27), 2001: ('DEC', 16), 2002: ('DEC', 5), 2003: ('NOV', 25), 2004: ('NOV', 14),
    2005: ('NOV', 3), 2006: ('OCT', 23), 2007: ('OCT', 13), 2008: ('OCT', 1), 2009: ('SEP', 20),
    2010: ('SEP', 10), 2011: ('AUG', 30), 2012: ('AUG', 19), 2013: ('AUG', 8), 2014: ('JUL', 28),
    2015: ('JUL', 17), 2016: ('JUL', 6), 2017: ('JUN', 25), 2018: ('JUN', 15), 2019: ('JUN', 4),
    2020: ('MAY', 24), 2021: ('MAY', 13), 2022: ('MAY', 2), 2023: ('APR', 21), 2024: ('APR', 10),
    2025: ('MAR', 30)
})
EID_AL_ADHA_DATES.update({
    2006: ('DEC', 31), 2007: ('DEC', 20), 2008: ('DEC', 8), 2009: ('NOV', 27), 2010: ('NOV', 16),
    2011: ('NOV', 6), 2012: ('OCT', 26), 2013: ('OCT', 15), 2014: ('OCT', 4), 2015: ('SEP', 23),
    2016: ('SEP', 11), 2017: ('SEP', 1), 2018: ('AUG', 21), 2019: ('AUG', 11), 2020: ('JUL', 31),
    2021: ('JUL', 20), 2022: ('JUL', 9), 2023: ('JUN', 28), 2024: ('JUN', 16), 2025: ('JUN', 6)
})
MAWLID_DATES.update({
    1982: ('DEC', 27), 1983: ('DEC', 16), 1984: ('DEC', 4), 1985: ('NOV', 24), 1986: ('NOV', 14),
    1987: ('NOV', 3), 1988: ('OCT', 22), 1989: ('OCT', 11), 1990: ('OCT', 1), 1991: ('SEP', 20),
    1992: ('SEP', 9), 1993: ('AUG', 29), 1994: ('AUG', 19), 1995: ('AUG', 8), 1996: ('JUL', 27),
    1997: ('JUL', 16), 1998: ('JUL', 6), 1999: ('JUN', 26), 2000: ('JUN', 14), 2001: ('JUN', 4),
    2002: ('MAY', 24), 2003: ('MAY', 13), 2004: ('MAY', 1), 2005: ('APR', 21), 2006: ('APR', 10),
    2007: ('MAR', 31), 2008: ('MAR', 20), 2009: ('MAR', 9), 2010: ('FEB', 26), 2011: ('FEB', 15),
    2012: ('FEB', 4), 2013: ('JAN', 24), 2014: ('JAN', 13), 2015: ('JAN', 3), 2016: ('DEC', 11),
    2017: ('NOV', 30), 2018: ('NOV', 20), 2019: ('NOV', 9), 2020: ('OCT', 29), 2021: ('OCT', 18),
    2022: ('OCT', 8), 2023: ('SEP', 27), 2024: ('SEP', 15), 2025: ('SEP', 4)
})
ISRA_AND_MIRAJ_DATES.update({
    1994: ('DEC', 29), 1995: ('DEC', 19), 1996: ('DEC', 8), 1997: ('NOV', 27), 1998: ('NOV', 16),
    1999: ('NOV', 5), 2000: ('OCT', 24), 2001: ('OCT', 14), 2002: ('OCT', 4), 2003: ('SEP', 24),
    2004: ('SEP', 12), 2005: ('SEP', 1), 2006: ('AUG', 21), 2007: ('AUG', 10), 2008: ('JUL', 30),
    2009: ('JUL', 20), 2010: ('JUL', 9), 2011: ('JUN', 29), 2012: ('JUN', 17), 2013: ('JUN', 6),
    2014: ('MAY', 26), 2015: ('MAY', 16), 2016: ('MAY', 4), 2017: ('APR', 24), 2018: ('APR', 13),
    2019: ('APR', 3), 2020: ('MAR', 22), 2021: ('MAR', 11), 2022: ('FEB', 28), 2023: ('FEB', 18),
    2024: ('FEB', 8), 2025: ('JAN', 27)
})
ISLAMIC_NEW_YEAR_DATES.update({
    1976: ('DEC', 22), 1977: ('DEC', 11), 1978: ('DEC', 1), 1979: ('NOV', 20), 1980: ('NOV', 8),
    1981: ('OCT', 28), 1982: ('OCT', 18), 1983: ('OCT', 7), 1984: ('SEP', 26), 1985: ('SEP', 15),
    1986: ('SEP', 5), 1987: ('AUG', 25), 1988: ('AUG', 13), 1989: ('AUG', 2), 1990: ('JUL', 23),
    1991: ('JUL', 12), 1992: ('JUL', 1), 1993: ('JUN', 21), 1994: ('JUN', 10), 1995: ('MAY', 30),
    1996: ('MAY', 18), 1997: ('MAY', 7), 1998: ('APR', 27), 1999: ('APR', 17), 2000: ('APR', 6),
    2001: ('MAR', 26), 2002: ('MAR', 15), 2003: ('MAR', 4), 2004: ('FEB', 21), 2005: ('FEB', 10),
    2006: ('JAN', 31), 2007: ('JAN', 20), 2008: ('JAN', 10), 2009: ('DEC', 18), 2010: ('DEC', 7),
    2011: ('NOV', 26), 2012: ('NOV', 15), 2013: ('NOV', 4), 2014: ('OCT', 25), 2015: ('OCT', 14),
    2016: ('OCT', 2), 2017: ('SEP', 21), 2018: ('SEP', 11), 2019: ('AUG', 31), 2020: ('AUG', 20),
    2021: ('AUG', 9), 2022: ('JUL', 30), 2023: ('JUL', 19), 2024: ('JUL', 7), 2025: ('JUN', 26)
})
ASHURA_DATES.update({
    1976: ('DEC', 31), 1977: ('DEC', 20), 1978: ('DEC', 10), 1979: ('NOV', 29), 1980: ('NOV', 17),
    1981: ('NOV', 6), 1982: ('OCT', 27), 1983: ('OCT', 16), 1984: ('OCT', 5), 1985: ('SEP', 24),
    1986: ('SEP', 14), 1987: ('SEP', 3), 1988: ('AUG', 22), 1989: ('AUG', 11), 1990: ('AUG', 1),
    1991: ('JUL', 21), 1992: ('JUL', 10), 1993: ('JUN', 30), 1994: ('JUN', 19), 1995: ('JUN', 8),
    1996: ('MAY', 27), 1997: ('MAY', 16), 1998: ('MAY', 6), 1999: ('APR', 26), 2000: ('APR', 15),
    2001: ('APR', 4), 2002: ('MAR', 24), 2003: ('MAR', 13), 2004: ('MAR', 1), 2005: ('FEB', 19),
    2006: ('FEB', 9), 2007: ('JAN', 29), 2008: ('JAN', 19), 2009: ('JAN', 7), 2010: ('DEC', 16),
    2011: ('DEC', 5), 2012: ('NOV', 24), 2013: ('NOV', 13), 2014: ('NOV', 3), 2015: ('OCT', 23),
    2016: ('OCT', 11), 2017: ('SEP', 30), 2018: ('SEP', 20), 2019: ('SEP', 9), 2020: ('AUG', 29),
    2021: ('AUG', 18), 2022: ('AUG', 8), 2023: ('JUL', 28), 2024: ('JUL', 16), 2025: ('JUL', 5)
})

# Output the results
print("\nEID_AL_FITR_DATES = {")
for year, (month, day) in sorted(EID_AL_FITR_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")

print("\nEID_AL_ADHA_DATES = {")
for year, (month, day) in sorted(EID_AL_ADHA_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")

print("\nMAWLID_DATES = {")
for year, (month, day) in sorted(MAWLID_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")

print("\nISRA_AND_MIRAJ_DATES = {")
for year, (month, day) in sorted(ISRA_AND_MIRAJ_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")

print("\nISLAMIC_NEW_YEAR_DATES = {")
for year, (month, day) in sorted(ISLAMIC_NEW_YEAR_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")

print("\nASHURA_DATES = {")
for year, (month, day) in sorted(ASHURA_DATES.items()):
    print(f"    {year}: ('{month}', {day}),")
print("}")