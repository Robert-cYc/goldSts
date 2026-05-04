import requests
from bs4 import BeautifulSoup
import re

class GoldScraper:
    def __init__(self):
        self.url = "https://www.gck99.com.tw/gold.php"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def fetch_data(self):
        try:
            response = requests.get(self.url, headers=self.headers, timeout=10)
            response.raise_for_status()
            # Ensure correct encoding (the site uses UTF-8)
            response.encoding = 'utf-8'
            return self.parse_html(response.text)
        except Exception as e:
            print(f"Error fetching data: {e}")
            return None

    def parse_html(self, html):
        soup = BeautifulSoup(html, 'lxml')
        data = {
            "update_time": "Unknown",
            "expan_gold": {
                "bar_recall": "N/A",      # 條塊回收
                "jewelry_recall": "N/A",  # 飾金回收
                "platinum_recall": "N/A" # 白金回收
            },
            "official_gold": {
                "sell": "N/A",
                "sell_change": "0",
                "buy": "N/A",
                "buy_change": "0"
            },
            "official_platinum": {
                "sell": "N/A",
                "sell_change": "0",
                "buy": "N/A",
                "buy_change": "0"
            },
            "history": [] # Last 3 days history
        }

        # Helper to extract text and change
        def get_change(td):
            text = td.get_text(strip=True)
            # Check if there is an icon indicating direction
            if td.find('font', class_='green') or td.find('i', class_='fa-arrow-down'):
                return f"▼{text}"
            elif td.find('font', class_='red') or td.find('i', class_='fa-arrow-up'):
                return f"▲{text}"
            return text

        # 1. 展寬今日優質金價 (Expan Gold Price Today)
        expan_table = None
        for table in soup.find_all('table'):
            if "展寬今日優質金價" in table.get_text():
                expan_table = table
                break
        
        if expan_table:
            rows = expan_table.find_all('tr')
            if len(rows) >= 3:
                values = [td.get_text(strip=True) for td in rows[2].find_all('td')]
                if len(values) >= 3:
                    data["expan_gold"]["bar_recall"] = values[0].strip()
                    data["expan_gold"]["jewelry_recall"] = values[1].strip()
                    data["expan_gold"]["platinum_recall"] = values[2].strip()

        # 2. 黃金/白金牌價 (Official Price) + History
        # Find the table with the most valid price rows to ensure we get the history table
        best_table_rows = []
        for table in soup.find_all('table'):
            if "黃金牌價" in table.get_text() and "賣出" in table.get_text():
                current_table_rows = []
                rows = table.find_all('tr')
                for row in rows:
                    tds = row.find_all('td')
                    if tds and re.search(r'\d{4}-\d{2}-\d{2}', tds[0].get_text()):
                        current_table_rows.append(tds)
                
                if len(current_table_rows) > len(best_table_rows):
                    best_table_rows = current_table_rows

        if best_table_rows:
            count = 0
            for tds in best_table_rows:
                date_str = tds[0].get_text(strip=True).replace('\xa0', ' ')
                
                if len(tds) >= 9:
                    entry = {
                        "date": date_str,
                        "gold_sell": tds[1].get_text(strip=True),
                        "gold_sell_change": get_change(tds[2]),
                        "gold_buy": tds[3].get_text(strip=True),
                        "gold_buy_change": get_change(tds[4])
                    }
                    
                    # First row is "today"
                    if count == 0:
                        data["update_time"] = date_str
                        data["official_gold"] = {
                            "sell": entry["gold_sell"],
                            "sell_change": entry["gold_sell_change"],
                            "buy": entry["gold_buy"],
                            "buy_change": entry["gold_buy_change"]
                        }
                        data["official_platinum"] = {
                            "sell": tds[5].get_text(strip=True),
                            "sell_change": get_change(tds[6]),
                            "buy": tds[7].get_text(strip=True),
                            "buy_change": get_change(tds[8])
                        }
                    
                    # Keep first 4 entries (Today + last 3)
                    if count < 4:
                        data["history"].append(entry)
                    
                    count += 1

        return data

if __name__ == "__main__":
    scraper = GoldScraper()
    print(scraper.fetch_data())
