import urllib.request, json
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36","Accept":"*/*"}
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20) as r: return r.status, r.read()[:3000].decode('utf-8','replace')
    except Exception as e: return 'ERR', str(e)
syms="@SP.1|@ND.1|.STOXX|.GDAXI|.N225|.HSI|.SSEC|@LCO.1|@GC.1|US10Y|BRL=|EWZ"
print("CNBC", *get("https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols="+urllib.request.quote(syms)+"&requestMethod=itv&noform=1&partnerId=2&fund=1&exthrs=1&output=json"))
print("STOOQ", *get("https://stooq.com/q/l/?s=es.f+nq.f+^dax+^nkx+^hsi+^shc+cb.f+gc.f+10usy.b+usdbrl+ewz.us&f=sd2t2ohlcp&h&e=csv"))
print("YQ2", *get("https://query2.finance.yahoo.com/v8/finance/chart/EWZ?range=1d&interval=5m&includePrePost=true")[:1])
