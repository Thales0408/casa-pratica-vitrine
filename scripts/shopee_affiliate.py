#!/usr/bin/env python3
"""Cliente mínimo da Shopee Affiliate Open API (Brasil) — somente leitura + geração de link.

Credenciais: lidas SOMENTE das variáveis de ambiente SHOPEE_APP_ID e SHOPEE_APP_SECRET
(configuradas pelo titular no ambiente da nuvem). Nunca gravar em arquivo, planilha ou log.

Uso:
  python3 -I shopee_affiliate.py check                       # testa autenticação
  python3 -I shopee_affiliate.py conversions 2026-12-01 2026-12-07
  python3 -I shopee_affiliate.py offers "organizador cozinha" [limite]
  python3 -I shopee_affiliate.py shortlink <url_produto> <subId1> [subId2 ...]
"""
import hashlib, json, os, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

ENDPOINT = "https://open-api.affiliate.shopee.com.br/graphql"
BRT = timezone(timedelta(hours=-3))


def _creds():
    app_id, secret = os.environ.get("SHOPEE_APP_ID"), os.environ.get("SHOPEE_APP_SECRET")
    if not app_id or not secret:
        sys.exit("ERRO: SHOPEE_APP_ID/SHOPEE_APP_SECRET ausentes no ambiente (aguardando liberação da API).")
    return app_id, secret


def call(query, variables=None):
    app_id, secret = _creds()
    payload = json.dumps({"query": query, "variables": variables or {}}, separators=(",", ":"))
    ts = str(int(time.time()))
    sig = hashlib.sha256((app_id + ts + payload + secret).encode()).hexdigest()
    req = urllib.request.Request(ENDPOINT, data=payload.encode(), method="POST", headers={
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={app_id}, Timestamp={ts}, Signature={sig}",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    if data.get("errors"):
        sys.exit("ERRO API: " + json.dumps(data["errors"], ensure_ascii=False)[:800])
    return data["data"]


def _epoch(d, end=False):
    dt = datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=BRT)
    if end:
        dt += timedelta(days=1, seconds=-1)
    return int(dt.timestamp())


def conversions(start, end):
    q = """query($s:Int64!,$e:Int64!,$c:String){conversionReport(purchaseTimeStart:$s,purchaseTimeEnd:$e,limit:500,scrollId:$c){
      nodes{purchaseTime conversionId totalCommission netCommission utmContent
        orders{orderId orderStatus items{itemId itemName itemPrice qty itemTotalCommission displayItemStatus}}}
      pageInfo{hasNextPage scrollId}}}"""
    out, cursor = [], None
    while True:
        d = call(q, {"s": _epoch(start), "e": _epoch(end, True), "c": cursor})["conversionReport"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cursor = d["pageInfo"]["scrollId"]


def offers(keyword, limit=20):
    q = """query($k:String,$l:Int){productOfferV2(keyword:$k,sortType:5,limit:$l){
      nodes{itemId shopId productName priceMin commissionRate sellerCommissionRate shopeeCommissionRate sales ratingStar offerLink periodEndTime}}}"""
    return call(q, {"k": keyword, "l": int(limit)})["productOfferV2"]["nodes"]


def shortlink(url, sub_ids):
    q = """mutation($u:String!,$s:[String]){generateShortLink(input:{originUrl:$u,subIds:$s}){shortLink}}"""
    return call(q, {"u": url, "s": sub_ids[:5]})["generateShortLink"]["shortLink"]


if __name__ == "__main__":
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else "check"), sys.argv[2:]
    if cmd == "check":
        r = offers("organizador", 1)
        print("OK: autenticação válida;", len(r), "oferta(s) lida(s)")
    elif cmd == "conversions":
        print(json.dumps(conversions(args[0], args[1]), ensure_ascii=False, indent=1))
    elif cmd == "offers":
        print(json.dumps(offers(args[0], args[1] if len(args) > 1 else 20), ensure_ascii=False, indent=1))
    elif cmd == "shortlink":
        print(shortlink(args[0], args[1:]))
    else:
        sys.exit(__doc__)
