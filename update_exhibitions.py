
import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html import unescape
import re

# 國內外展覽資訊搜尋分類
SEARCHES = [
    ("國內", "輔具", "輔具 展覽 OR 輔具展 OR 復健科技展"),
    ("國內", "長照", "長照 展覽 OR 長期照顧 展覽"),
    ("國內", "遠距醫療", "遠距醫療 展覽 OR 遠距醫療展"),
    ("國內", "智慧醫療", "智慧醫療 展覽 OR 醫療科技展"),
    ("國外", "輔具", "assistive technology exhibition OR rehabilitation technology expo"),
    ("國外", "長照", "elderly care exhibition OR long term care expo"),
    ("國外", "遠距醫療", "telemedicine exhibition OR digital health expo"),
    ("國外", "智慧醫療", "smart healthcare exhibition OR medical technology expo"),
]

def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return unescape(re.sub(r"\s+", " ", text)).strip()

def get_feed(region, category, keyword):
    if region == "國內":
        settings = {
            "hl": "zh-TW",
            "gl": "TW",
            "ceid": "TW:zh-Hant"
        }
    else:
        settings = {
            "hl": "en-US",
            "gl": "US",
            "ceid": "US:en"
        }

    params = urllib.parse.urlencode({
        "q": keyword + " 展覽",
        **settings
    })

    url = "https://news.google.com/rss/search?" + params

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read()

    root = ET.fromstring(data)
    results = []

    for item in root.findall(".//item"):
        title = clean_text(item.findtext("title"))
        link = item.findtext("link", "")
        description = clean_text(item.findtext("description"))
        published = item.findtext("pubDate", "")

        if not title or not link:
            continue

        results.append({
            "title": title,
            "region": region,
            "categories": [category],
            "date": "展覽日期請查看原始公告",
            "location": "請查看原始公告",
            "description": description[:300],
            "url": link,
            "published": published
        })

    return results

def main():
    exhibitions = {}
    
    for region, category, keyword in SEARCHES:
        try:
            results = get_feed(region, category, keyword)

            for item in results:
                key = item["url"]

                if key in exhibitions:
                    if category not in exhibitions[key]["categories"]:
                        exhibitions[key]["categories"].append(category)
                else:
                    exhibitions[key] = item

            print("完成：", region, category, len(results))

        except Exception as error:
            print("搜尋失敗：", region, category, error)

    data = list(exhibitions.values())

    with open("exhibitions.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    print("更新完成，共蒐集", len(data), "筆資訊")
    print("更新時間：", datetime.now(timezone.utc).isoformat())

if __name__ == "__main__":
    main()
