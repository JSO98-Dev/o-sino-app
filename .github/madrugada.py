#!/usr/bin/env python3
"""Cotações da madrugada (Yahoo Finance) -> dados/madrugada.json"""
import json, os, time, urllib.request
from datetime import datetime, timezone, timedelta

BRT = timezone(timedelta(hours=-3))
ATIVOS = [
    ("S&P 500 futuro", "ES=F", "pts"),
    ("Nasdaq 100 futuro", "NQ=F", "pts"),
    ("Stoxx 600", "^STOXX", "pts"),
    ("DAX", "^GDAXI", "pts"),
    ("Nikkei 225", "^N225", "pts"),
    ("Hang Seng", "^HSI", "pts"),
    ("Xangai", "000001.SS", "pts"),
    ("Brent", "BZ=F", "US$"),
    ("Ouro", "GC=F", "US$"),
    ("Treasury 10 anos", "^TNX", "%"),
    ("Dólar/Real", "BRL=X", "R$"),
    ("EWZ", "EWZ", "US$"),
]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}


def br(v, casas=2):
    s = f"{v:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def sinal(v, casas=2, suf="%"):
    return ("+" if v > 0 else "−" if v < 0 else "") + br(abs(v), casas) + suf


def cotacao(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(sym)}?range=1d&interval=5m&includePrePost=true"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        j = json.load(r)["chart"]["result"][0]
    m = j["meta"]
    ts = j.get("timestamp") or []
    closes = ((j.get("indicators") or {}).get("quote") or [{}])[0].get("close") or []
    ult = [(t, c) for t, c in zip(ts, closes) if c is not None]
    t, preco = ult[-1] if ult else (m.get("regularMarketTime"), m.get("regularMarketPrice"))
    if ult and m.get("regularMarketTime") and t > m["regularMarketTime"] + 300:
        ant = m.get("regularMarketPrice")  # pré-mercado: compara com o último fechamento
    else:
        ant = m.get("chartPreviousClose") or m.get("previousClose")
    return preco, ant, t


def main():
    agora = datetime.now(BRT)
    itens = []
    for nome, sym, un in ATIVOS:
        try:
            p, a, t = cotacao(sym)
            dt = datetime.fromtimestamp(t, BRT)
            velho = (agora - dt) > timedelta(hours=14)
            var = (p / a - 1) * 100 if a else None
            if un == "%":
                valor, v = f"{br(p, 3)}%", (sinal((p - a) * 100, 1, " bps") if a else "n/d")
            else:
                casas = 4 if un == "R$" else 2
                valor = (f"{un} " if un != "pts" else "") + br(p, casas) + (" pts" if un == "pts" else "")
                v = sinal(var) if var is not None else "n/d"
            itens.append({"ativo": nome, "simbolo": sym, "valor": valor, "var": v,
                          "hora": "fech." if velho else dt.strftime("%Hh%M"),
                          "data_hora": dt.isoformat(), "preco": p, "anterior": a,
                          "fonte": "Yahoo Finance", "url": f"https://finance.yahoo.com/quote/{urllib.request.quote(sym)}"})
        except Exception as e:
            itens.append({"ativo": nome, "simbolo": sym, "erro": str(e)[:120]})
        time.sleep(0.5)
    os.makedirs("dados", exist_ok=True)
    json.dump({"gerado_em": agora.isoformat(timespec="seconds"), "itens": itens},
              open("dados/madrugada.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for i in itens:
        print(i.get("ativo"), i.get("valor"), i.get("var"), i.get("hora"), i.get("erro", ""))


if __name__ == "__main__":
    main()
