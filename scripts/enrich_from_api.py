#!/usr/bin/env python3
"""Preenche foto oficial, preço e avaliação dos produtos da vitrine pela Shopee Affiliate Open API.

Uso: python3 -I scripts/enrich_from_api.py products.json
Requer SHOPEE_APP_ID/SHOPEE_APP_SECRET no ambiente (nunca em arquivo).
Regras: só toca produtos Shopee com item_id; imagem vem do campo imageUrl da API
(imagem_fonte = "shopee_open_api"), preço = priceMin com data de hoje (a vitrine
esconde preço com mais de N dias). Não ativa produto nem troca link: isso é da Biblioteca.
"""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shopee_affiliate as api

Q = """query($i:Int64,$s:Int64){productOfferV2(itemId:$i,shopId:$s,limit:1){
  nodes{itemId shopId productName priceMin imageUrl ratingStar sales commissionRate}}}"""

path = sys.argv[1]
site = json.load(open(path))
hoje = datetime.date.today().isoformat()
for p in site['produtos']:
    if p.get('plataforma') != 'Shopee' or not p.get('item_id'):
        continue
    v = {"i": int(p['item_id'])}
    if p.get('loja_id'):
        v["s"] = int(p['loja_id'])
    nodes = api.call(Q, v)["productOfferV2"]["nodes"]
    if not nodes:
        print(p['id'], 'sem oferta na API'); continue
    n = nodes[0]
    if n.get('imageUrl', '').startswith('https://'):
        p['imagem'], p['imagem_fonte'] = n['imageUrl'], 'shopee_open_api'
    if n.get('priceMin'):
        p['preco'] = 'R$ ' + f"{float(n['priceMin']):.2f}".replace('.', ',')
        p['preco_validado_em'] = hoje
    p['avaliacao'], p['vendas'] = n.get('ratingStar'), n.get('sales')
    print(p['id'], 'ok', p['preco'], n.get('ratingStar'), n.get('sales'))
site['atualizado_em'] = hoje
json.dump(site, open(path, 'w'), ensure_ascii=False, indent=2)
