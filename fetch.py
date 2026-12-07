import os, json, time, datetime, urllib.request, urllib.parse
import xml.etree.ElementTree as ET

MONTHS = 12   # 최근 12개월 치 저장

# 보고 싶은 지역 (이름: 지역코드)
REGIONS = {
  "서울특별시": {
    "강남구":"11680","강동구":"11740","강북구":"11305","강서구":"11500",
    "관악구":"11620","광진구":"11215","구로구":"11530","금천구":"11545",
    "노원구":"11350","도봉구":"11320","동대문구":"11230","동작구":"11590",
    "마포구":"11440","서대문구":"11410","서초구":"11650","성동구":"11200",
    "성북구":"11290","송파구":"11710","양천구":"11470","영등포구":"11560",
    "용산구":"11170","은평구":"11380","종로구":"11110","중구":"11140",
    "중랑구":"11260"
  },
}

KEY = urllib.parse.unquote(os.environ["API_KEY"].strip())
URL = "http://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev"

def months_back(n):
    d = datetime.date.today().replace(day=1)
    out = []
    for _ in range(n):
        out.append(d.strftime("%Y%m"))
        d = (d - datetime.timedelta(days=1)).replace(day=1)
    return out

def t(it, tag):
    return (it.findtext(tag) or "").strip()

def num(s, f=int):
    try: return f(s.replace(",", ""))
    except: return 0

def fetch(code, ym):
    rows, page = [], 1
    while True:
        q = urllib.parse.urlencode({"serviceKey": KEY, "LAWD_CD": code,
                                    "DEAL_YMD": ym, "numOfRows": 1000, "pageNo": page})
        raw = None
        for _ in range(5):
            try:
                raw = urllib.request.urlopen(URL + "?" + q, timeout=60).read()
                break
            except Exception:
                time.sleep(3)
        if raw is None:
            raise RuntimeError("연결 실패")
        root = ET.fromstring(raw)
        if root.findtext(".//resultCode") not in ("000", "00"):
            raise RuntimeError(raw.decode("utf-8", "ignore")[:200])
        for it in root.findall(".//item"):
            if t(it, "cdealType") == "O":   # 취소된 거래 빼기
                continue
            rows.append([t(it, "aptNm"), t(it, "umdNm"),
                         num(t(it, "excluUseAr"), float), num(t(it, "floor")),
                         num(t(it, "dealAmount")),
                         f'{t(it,"dealYear")}{num(t(it,"dealMonth")):02d}{num(t(it,"dealDay")):02d}',
                         num(t(it, "buildYear"))])
