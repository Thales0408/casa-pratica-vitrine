# Estúdio de vídeo (gratuito, roda na nuvem)

Gera vídeos verticais **1080x1920, 9:16, 30 fps, H.264 + AAC** com a identidade da Casa Prática Lab.

1. `bash estudio/setup.sh` (uma vez por sessão): instala a narração Piper e a voz pt_BR faber (dataset CC0).
2. Escreva `estudio/roteiros/<ID>.json` (modelo em `render.py`): gancho → problema → solução → benefícios → CTA.
   - `midia`: somente vídeo/foto **própria ou autorizada** (filmagem do Thales, imagem oficial da API de afiliados). Nunca baixar imagens de lojas.
   - `tags`: "Publicidade" quando houver link/produto de afiliado; "Voz gerada por IA" quando houver narração.
3. `python3 estudio/render.py estudio/roteiros/<ID>.json estudio/saida/<ID>.mp4` (~20 s por vídeo de 15 s).
4. Confira quadros e áudio. Publique o arquivo em `m/<ID>.mp4` no branch `gh-pages`
   (URL: https://thales0408.github.io/casa-pratica-vitrine/m/<ID>.mp4) e agende no Metricool com essa URL.
   Marque `isAigc`/`isAiGenerated` quando houver voz ou imagem gerada por IA.

Áreas seguras: textos ficam fora das bordas direita (botões do TikTok/Reels) e inferior (legenda da rede).

## Controle de qualidade (obrigatório antes de agendar)
`python3 estudio/qa.py estudio/saida/<ID>.mp4 estudio/roteiros/<ID>.json` precisa terminar com `"ok": true`.
Ele barra: resolução ≠ 1080x1920, fps ≠ 30, sem áudio/mudo, duração fora de 8–60 s, narração sem aviso de IA,
afiliado sem "Publicidade", gancho longo, falta de CTA, preço sem data de verificação. Depois, conferir quadros à vista.
Registro de aprendizados e checklist completo: seção 22 da Memória Operacional.

## Qualidade visual e comercial (seção 22.5 do Doc)
Extraia quadros (`ffmpeg -i saida/<ID>.mp4 -vf "select='eq(n\,45)+eq(n\,150)+eq(n\,300)+eq(n\,440)+eq(n\,560)',scale=270:480,tile=5x1" -frames:v 1 quadros.png`)
e dê nota 1–5 em estética, criatividade, clareza, retenção, demonstração de valor e conversão. Só publique com todas ≥ 4.
Recursos do modelo: `"tema": "verde"|"creme"|"terra"` (alterna sozinho) e `"ilustracao"`: geladeira, bagunca, zonas, porta, gaveta, potes, check, relogio, legumes, tampas, armario, pia, escorredor, bancada.
