#!/usr/bin/env python3
"""Sincroniza site/products.json com a Biblioteca de Links (Google Sheets).

Uso: python3 sync_from_library.py linhas.json site/products.json
linhas.json = saída de get_values (lista de linhas, 1ª é o cabeçalho).
Regras: produto só fica ativo se a linha da biblioteca tiver status começando
com "ATIVO" e link_afiliado de domínio de afiliado permitido. Não cria produtos
novos (texto e categoria são curados à mão); só desativa/reativa e atualiza link.
"""
import json, re, sys, datetime
OK = re.compile(r'^https://(s\.shopee\.com\.br|shope\.ee|meli\.la|mercadolivre\.com/sec)/')
# Produtos cuja linha original na Biblioteca é de outro canal (SHP-0001 = MetaAds, A03):
# só podem usar a linha Vitrine (sufixo V). Sem ela ou com ela suspensa, ficam inativos
# sem trocar nem apagar o link (A28 + trava CPL-A28 da Lume, 10/12).
EXIGE_V = {'SHP-0001'}
rows = json.load(open(sys.argv[1]))
rows = rows.get('values', rows) if isinstance(rows, dict) else rows
head, *data = rows
lib = {r[0]: dict(zip(head, r + [''] * (len(head) - len(r)))) for r in data if r}
path = sys.argv[2]
site = json.load(open(path))
mud = []
for p in site['produtos']:
    # A28: a versão Vitrine (sufixo V, sub_id2=Vitrine) prevalece sobre a linha original
    l = lib.get(p['id'] + 'V') if p['id'] in EXIGE_V else (lib.get(p['id'] + 'V') or lib.get(p['id']))
    novo = bool(l) and l['status'].upper().startswith('ATIVO') and bool(OK.match(l['link_afiliado'].strip()))
    if l and novo and l['link_afiliado'].strip() != p['link']:
        p['link'] = l['link_afiliado'].strip(); mud.append(f"{p['id']}: link atualizado")
    if p.get('ativo') != novo:
        p['ativo'] = novo; mud.append(f"{p['id']}: ativo={novo}")
if mud:
    site['atualizado_em'] = datetime.date.today().isoformat()
    json.dump(site, open(path, 'w'), ensure_ascii=False, indent=2)
print('\n'.join(mud) or 'sem mudanças')
