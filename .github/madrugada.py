#!/usr/bin/env python3
"""Cotações da madrugada (CNBC) -> dados/madrugada.json"""
import json, os, urllib.request
from datetime import datetime, timezone, timedelta

BRT = timezone(timedelta(hours=-3))
ATIVOS = [
    ("S&P 500 futuro", "@SP.1", "pts"),
    ("Nasdaq 100 futuro", "@ND.1", "pts"),
    ("Stoxx 600", ".STOXX", "pts"),
    ("DAX", ".GDAXI", "pts"),
    ("Nikkei 225", ".N225", "pts"),
    ("Hang Seng", ".HSI", "pts"),
    ("Xangai", ".SSEC", "pts"),
    ("Brent", "@LCO.1", "US$"),
    ("Ouro", "@GC.1", "US$"),
    ("Treasury 10 anos", "US10Y", "%"),
    ("Dólar/Real", "BRL=", "R$"),
    ("EWZ", "EWZ", "US$"),
]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
URL = ("https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols={}"
       "&requestMethod=itv&noform=1&partnerId=2&fund=1&exthrs=1&output=json")


def num(s):
    return float(str(s).replace(",", "").replace("%", "").replace("+", "")) if s not in (None, "", "UNCH") else 0.0


def br(v, casas=2):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def sinal(v, casas=2, suf="%"):
    return ("+" if v > 0 else "−" if v < 0 else "") + br(abs(v), casas) + suf


def hora(iso):
    if len(iso) == 10:  # só a data: fechamento daquele dia (18h de Brasília)
        return datetime.strptime(iso, "%Y-%m-%d").replace(hour=18, tzinfo=BRT)
    return datetime.strptime(iso[:19] + iso[-5:], "%Y-%m-%dT%H:%M:%S%z").astimezone(BRT)


def main():
    agora = datetime.now(BRT)
    syms = "|".join(s for _, s, _ in ATIVOS)
    req = urllib.request.Request(URL.format(urllib.request.quote(syms)), headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        dados = {q["symbol"]: q for q in json.load(r)["FormattedQuoteResult"]["FormattedQuote"]}
    itens = []
    for nome, sym, un in ATIVOS:
        q = dados.get(sym)
        try:
            ext = q.get("ExtendedMktQuote") or {}
            usa_ext = bool(ext.get("last") and ext.get("last_time") and hora(ext["last_time"]) > hora(q["last_time"]))
            base = ext if usa_ext else q
            dt = hora(base["last_time"])
            p = num(base["last"])
            if un == "%":
                valor = f"{br(p, 3)}%"
                var = sinal(num(base.get("change")) * 100, 1, " bps")
            else:
                casas = 4 if un == "R$" else 2
                valor = (f"{un} " if un != "pts" else "") + br(p, casas) + (" pts" if un == "pts" else "")
                var = sinal(num(base.get("change_pct")))
            velho = (agora - dt) > timedelta(hours=14)
            itens.append({"ativo": nome, "simbolo": sym, "valor": valor, "var": var,
                          "hora": "fech." if velho else dt.strftime("%Hh%M"),
                          "data_hora": dt.isoformat(timespec="minutes"),
                          "sessao": "pré-mercado" if usa_ext else ("fechamento" if velho else "agora"),
                          "fech_anterior": q.get("previous_day_closing"),
                          "fonte": "CNBC" + (" (pré-mercado)" if usa_ext else ""),
                          "url": f"https://www.cnbc.com/quotes/{urllib.request.quote(sym)}"})
        except Exception as e:
            itens.append({"ativo": nome, "simbolo": sym, "erro": str(e)[:120]})
    os.makedirs("dados", exist_ok=True)
    json.dump({"gerado_em": agora.isoformat(timespec="seconds"), "itens": itens},
              open("dados/madrugada.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for i in itens:
        print(i.get("ativo"), "|", i.get("valor"), "|", i.get("var"), "|", i.get("hora"), "|", i.get("fonte", ""), i.get("erro", ""))


if __name__ == "__main__":
    main()
