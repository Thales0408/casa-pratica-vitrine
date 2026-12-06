# Casa Prática Lab — vitrine

Página estática da bio do Instagram (@casapraticalab_), publicada pelo GitHub Pages (branch gh-pages). URL fixa: https://thales0408.github.io/casa-pratica-vitrine/

- `products.json`: produtos exibidos. Só entram itens com status ATIVO na Biblioteca de Links de Afiliado e link de afiliado validado.
- Foto: só aparece se `imagem_fonte` for `shopee_open_api` (imageUrl oficial da API de afiliados) ou `propria`. Sem isso, a vitrine usa ilustração própria.
- Preço: só aparece se `preco_validado_em` tiver até `regras.preco_validade_dias` dias.
- Categorias: só aparecem com 2+ categorias que tenham `regras.categorias_min_produtos` produtos cada.
- `scripts/sync_from_library.py`: desativa itens que não estejam ATIVO ou tenham link inválido na Biblioteca.
- `scripts/enrich_from_api.py`: com a Open API liberada, preenche foto oficial, preço do dia e avaliação.
- Sem cookies, sem rastreamento próprio; cliques medidos pelo sub ID do programa de afiliados.
- Não colocar credenciais, dados pessoais ou relatórios de comissão neste repositório.
