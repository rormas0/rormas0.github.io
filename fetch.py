import os, json, datetime, urllib.request, urllib.parse
import xml.etree.ElementTree as ET

REGION = "11680"   # ← 내 동네 지역코드로 바꾸기
MONTHS = 72         # 최근 몇 달 치를 볼지

KEY = urllib.parse.unquote(os.environ["API_KEY"].strip())
URL = "https://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev"

def months_back(n):
    d = datetime.date.today().replace(day=1)
    out = []
    for _ in range(n):
        out.append(d.strftime("%Y%m"))
        d = (d - datetime.timedelta(days=1)).replace(day=1)
    return out

def t(it, tag):
    return (it.findtext(tag) or "").strip()

apts = {}
for ym in months_back(MONTHS):
    page = 1
    while True:
        q = urllib.parse.urlencode({"serviceKey": KEY, "LAWD_CD": REGION,
                                    "DEAL_YMD": ym, "numOfRows": 1000, "pageNo": page})
        raw = urllib.request.urlopen(URL + "?" + q, timeout=30).read()
        root = ET.fromstring(raw)
        if root.findtext(".//resultCode") not in ("000", "00"):
            raise SystemExit("API 오류: " + raw.decode("utf-8", "ignore")[:300])
        for it in root.findall(".//item"):
            if t(it, "cdealType") == "O":   # 취소된 거래는 빼기
                continue
            name = t(it, "aptNm")
            price = int(t(it, "dealAmount").replace(",", "") or 0)
            date = f'{t(it,"dealYear")}-{int(t(it,"dealMonth")):02d}-{int(t(it,"dealDay")):02d}'
            deal = {"price": price, "date": date,
                    "area": t(it, "excluUseAr"), "floor": t(it, "floor")}
            a = apts.setdefault(name, {"name": name, "dong": t(it, "umdNm"),
                                       "count": 0, "max": None, "min": None})
            a["count"] += 1
            if a["max"] is None or price > a["max"]["price"]: a["max"] = deal
            if a["min"] is None or price < a["min"]["price"]: a["min"] = deal
        total = int(root.findtext(".//totalCount") or 0)
        if page * 1000 >= total:
            break
        page += 1

kst = datetime.timezone(datetime.timedelta(hours=9))
data = {"updated": datetime.datetime.now(kst).strftime("%Y-%m-%d %H:%M"),
        "months": MONTHS,
        "apts": sorted(apts.values(), key=lambda a: -a["max"]["price"])}
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print(len(apts), "개 단지 저장 완료")
