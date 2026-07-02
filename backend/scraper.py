import requests
from bs4 import BeautifulSoup
import json
import os

class FundScraper:
    def __init__(self):
        # We disguise our script as a standard web browser to avoid getting blocked
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        # Path to save our local database
        self.data_file = "data/holdings.json"

    def fetch_fund_holdings(self, fund_name: str, portfolio_url: str):
        """Scrapes the top holdings and their weights from a given fund URL."""
        print(f"Fetching data for {fund_name}...")
        
        try:
            response = requests.get(portfolio_url, headers=self.headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'lxml')
            
            holdings = {}
            
            # --- CRITICAL SCRAPING LOGIC ---
            # You must inspect the target website to find the exact table ID or Class.
            # For this example, we assume the website uses a standard HTML table.
            table = soup.find('table') 
            
            if not table:
                print(f"  ✗ Could not find a data table on the page for {fund_name}.")
                return None
                
            # Iterate through all rows in the table
            rows = table.find_all('tr')
            for row in rows:
                cols = row.find_all('td')
                
                # We expect at least 2 columns: Stock Name and % Weight
                if len(cols) >= 2:
                    stock_name = cols[0].text.strip().upper()
                    weight_text = cols[1].text.strip().replace('%', '').strip()
                    
                    try:
                        weight = float(weight_text)
                        # Filter out tiny holdings to keep the dataset clean
                        if weight > 0.1: 
                            holdings[stock_name] = weight
                    except ValueError:
                        continue # Skip rows that don't contain valid numbers (like headers)
                        
            print(f"  ✓ Successfully scraped {len(holdings)} stocks for {fund_name}.")
            return holdings

        except Exception as e:
            print(f"  ✗ Failed to fetch {fund_name}: {str(e)}")
            return None

    def build_database(self, url_mapping: dict):
        """Iterates through a dictionary of funds and URLs to build a master JSON database."""
        master_data = {}
        
        # Ensure the data directory exists
        os.makedirs("data", exist_ok=True)

        for fund_name, url in url_mapping.items():
            data = self.fetch_fund_holdings(fund_name, url)
            if data:
                master_data[fund_name] = data
                
        # Save to our local JSON "database"
        with open(self.data_file, 'w') as f:
            json.dump(master_data, f, indent=4)
            
        print(f"\nDatabase successfully built and saved to {self.data_file}")
        return master_data

# --- TEST THE SCRAPER ---
if __name__ == "__main__":
    # To make this live, you will replace these URLs with actual portfolio links
    # from a site like generic-finance-site.com/funds/hdfc-top-100/portfolio
    TEST_URLS = {
        "HDFC Top 100": "https://en.wikipedia.org/wiki/List_of_companies_of_India", # Using Wikipedia just as a safe, static test URL
        # "Mirae Asset Large Cap": "YOUR_ACTUAL_URL_HERE" 
    }
    
    scraper = FundScraper()
    scraper.build_database(TEST_URLS)