import requests
import json
from bs4 import BeautifulSoup
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
outputFile = BASE_DIR.parent / "js" / "prices.json"

# Hleður inn gögnin frá gsm bensín
urls = [
    "https://www.gsmbensin.is/web-city-is",
    "https://www.gsmbensin.is/web-sv-is",
    "https://www.gsmbensin.is/web-s-is",
    "https://www.gsmbensin.is/web-a-is",
    "https://www.gsmbensin.is/web-n-is",
    "https://www.gsmbensin.is/web-vf-is",
    "https://www.gsmbensin.is/web-v-is"
]

soups = []

for url in urls:
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html5lib")
    soups.append(soup)

stations = {}

for soup in soups:
    fuelTypes = [
        ("okt95", "bensinPrice"),
        ("diesel", "dieselPrice")
    ]

    for div_id, price_key in fuelTypes:
        section = soup.find("div", {"id": div_id})
        if not section:
            continue

        for tr in section.find_all("tr"):
            tds = tr.find_all("td")

            if len(tds) >= 3:
                station = tds[0].get_text(strip=True)
                address = tds[1].get_text(strip=True)
                price = tds[2].get_text(strip=True)

                uniqueId = station + address

                if uniqueId not in stations:
                    stations[uniqueId] = {
                        "station": station, "address": address,
                        "bensinPrice": None,
                        "dieselPrice": None,
                        "id": uniqueId
                    }

                stations[uniqueId][price_key] = price

n1URL = "https://icelandroads.com/fuel/n1"

response = requests.get(n1URL)
n1soup = BeautifulSoup(response.text, "html5lib")

rows = n1soup.find("tbody").find_all("tr")

tdList = []

for row in rows:
    cells = row.find_all("td")
    stationAddress = cells[0].find_all(string=True, recursive=False)
    gasPrice = cells[1].get_text(strip=True).split(" kr")
    dieselPrice = cells[2].get_text(strip=True).split(" kr")
    station = "N1"
    stationName = stationAddress[0].replace(" ", "")
    uniqueId = station + stationName
    tdList.append({
        "station": station, "address": stationAddress[0], 
        "bensinPrice": float(gasPrice[0]), 
        "dieselPrice": float(dieselPrice[0]), 
        "id": uniqueId})

for item in tdList:
    if item["id"] not in stations:
        stations[item["id"]] = item

data = list(stations.values())

with open(outputFile, "w") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)