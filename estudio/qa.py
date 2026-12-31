#!/usr/bin/env python3
"""Controle de qualidade automático antes de agendar (anti-regressão).

Uso: python3 estudio/qa.py estudio/saida/V02.mp4 [estudio/roteiros/V02.json]
Sai com código 1 e lista os problemas se algo estiver fora do padrão.
Critérios vêm da seção 22 da Memória Operacional (aprendizados A06, A07, A10).
"""
import json, os, re, subprocess, sys

def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
                        "-of", "json", p], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def loudness(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", p, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume: (-?[\d.]+) dB", r.stderr)
    return float(m.group(1)) if m else None

def main():
    v = sys.argv[1]; erros = []
    d = probe(v); vs = [s for s in d["streams"] if s["codec_type"] == "video"]
    au = [s for s in d["streams"] if s["codec_type"] == "audio"]
    dur = float(d["format"]["duration"])
    if not vs or (vs[0]["width"], vs[0]["height"]) != (1080, 1920):
        erros.append("A06 resolução diferente de 1080x1920")
    if vs and vs[0]["codec_name"] != "h264": erros.append("codec de vídeo não é H.264")
    if vs and vs[0]["r_frame_rate"] not in ("30/1", "30000/1001"): erros.append("fps diferente de 30")
    if not 8 <= dur <= 60: erros.append(f"duração {dur:.1f}s fora de 8–60 s")
    if not au: erros.append("sem faixa de áudio")
    else:
        mv = loudness(v)
        if mv is None or mv < -30: erros.append(f"áudio muito baixo ou mudo (média {mv} dB)")
    if len(sys.argv) > 2:
        # A34: render que falhou deixa o MP4 antigo no lugar; o vídeo precisa ser mais novo que as fontes
        fontes = [sys.argv[2], os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlay.html")]
        if any(os.path.getmtime(f) > os.path.getmtime(v) for f in fontes):
            erros.append("A34 vídeo mais antigo que o roteiro ou o modelo: renderize de novo")
        r = json.load(open(sys.argv[2]))
        tags = [t.lower() for t in r.get("tags", [])]
        tem_voz = any(c.get("narracao") for c in r["cenas"]) or (r.get("final") or {}).get("narracao")
        if tem_voz and not any("ia" in t for t in tags): erros.append("A07 narração sem aviso 'Voz gerada por IA'")
        if r.get("afiliado") and not any("publicidade" in t for t in tags): erros.append("A07 produto de afiliado sem aviso 'Publicidade'")
        if not r["cenas"] or len(r["cenas"][0].get("titulo", "").split()) > 7: erros.append("gancho ausente ou longo (>7 palavras)")
        if not r.get("final", {}).get("cta"): erros.append("sem chamada para ação no cartão final")
        texto = json.dumps(r, ensure_ascii=False)
        if re.search(r"R\$\s?\d", texto) and not r.get("preco_verificado_em"): erros.append("preço citado sem data de verificação")
        if re.search(r"shopee|mercado ?livre", texto, re.I) and not r.get("afiliado"):
            erros.append("cita loja sem marcar afiliado/publicidade")
    print(json.dumps({"arquivo": v, "duracao_s": round(dur, 2), "ok": not erros, "problemas": erros}, ensure_ascii=False))
    sys.exit(1 if erros else 0)

if __name__ == "__main__":
    main()
