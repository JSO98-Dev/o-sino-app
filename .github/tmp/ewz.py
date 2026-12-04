import urllib.request, json
u="https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols=EWZ&requestMethod=itv&noform=1&partnerId=2&fund=1&exthrs=1&output=json"
r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20)
q=json.load(r)["FormattedQuoteResult"]["FormattedQuote"][0]
print({k:v for k,v in q.items() if k in("last","last_time","last_timedate","change_pct","previous_day_closing","curmktstatus","ExtendedMktQuote")})
