#!/usr/bin/env python3
"""Estúdio Casa Prática Lab: roteiro JSON -> vídeo 1080x1920 (9:16, 30 fps, H.264 + AAC).

Uso: python3 estudio/render.py estudio/roteiros/V02.json [saida.mp4]
Requisitos: ffmpeg, node + playwright (pré-instalados na nuvem) e, para narração,
`bash estudio/setup.sh` (instala Piper TTS e a voz pt_BR faber, licença CC0).

Roteiro:
{
  "id": "V02",
  "tags": ["Publicidade", "Voz gerada por IA"],      # avisos no topo (quando exigidos)
  "cenas": [
    {"titulo": "Sem tempo pro *jantar*?",               # *destaque* em terracota
     "narracao": "Texto falado e legendado.",
     "midia": "estudio/midia/clipe.mp4",                # opcional: vídeo/foto PRÓPRIA ou autorizada
     "titulo_escuro": false, "min": 2.0}
  ],
  "final": {"titulo": "Casa Prática Lab", "cta": "Link na bio", "sub": "@casapraticalab_",
            "narracao": "...", "dur": 3.0}
}
"""
import json, os, re, shutil, subprocess, sys, tempfile, wave

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
VERDE = "0x2F5D50"
PIPER = os.environ.get("PIPER_BIN", "/tmp/estudio-tts/bin/piper")
VOZ = os.environ.get("PIPER_MODEL", "/tmp/estudio-voz/pt_BR-faber-medium.onnx")


def sh(*a):
    a = list(a)
    if a[0] == "ffmpeg":
        a.insert(1, "-nostdin")
    subprocess.run(a, check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def dur_wav(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def tts(texto, out):
    if not texto:
        return 0.0
    if not (os.path.exists(PIPER) and os.path.exists(VOZ)):
        sys.exit("Narração pedida mas Piper/voz ausentes: rode `bash estudio/setup.sh`.")
    subprocess.run([PIPER, "-m", VOZ, "--length-scale", "0.93", "--sentence-silence", "0.15",
                    "-f", out], input=texto.encode(), check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return dur_wav(out)


def legendas(texto, t0, falado):
    """Quebra a narração em blocos de até 5 palavras, tempo proporcional ao nº de letras."""
    palavras = texto.split()
    blocos, atual = [], []
    for p in palavras:
        atual.append(p)
        if len(atual) >= 5 or re.search(r"[.!?,:;]$", p) and len(atual) >= 2:
            blocos.append(" ".join(atual)); atual = []
    if atual:
        blocos.append(" ".join(atual))
    total = sum(len(b) for b in blocos) or 1
    out, t = [], t0
    for b in blocos:
        d = falado * len(b) / total
        out.append({"t0": round(t, 3), "t1": round(t + d, 3), "text": b})
        t += d
    return out


def fundo(cena, dur, out):
    m = cena.get("midia")
    base = ["ffmpeg", "-y", "-loglevel", "error"]
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p"
    if not m:
        sh(*base, "-f", "lavfi", "-i", f"color=c={VERDE}:s={W}x{H}:r={FPS}", "-t", f"{dur:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out)
    elif re.search(r"\.(jpe?g|png|webp)$", m, re.I):
        n = int(dur * FPS) + 1
        z = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
             f"zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},format=yuv420p")
        sh(*base, "-loop", "1", "-i", m, "-vf", z, "-t", f"{dur:.3f}", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "18", out)
    else:
        sh(*base, "-stream_loop", "-1", "-i", m, "-vf", vf, "-an", "-t", f"{dur:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out)


def renum(filtros):
    out = []
    for f in filtros:
        out.append(re.sub(r"\[(\d+):a\]", lambda m: f"[{int(m.group(1))-2}:a]", f))
    return out


def main():
    roteiro = json.load(open(sys.argv[1]))
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, "saida", roteiro["id"] + ".mp4")
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="estudio-")
    try:
        cenas, audios, clips, t = [], [], [], 0.0
        itens = roteiro["cenas"] + ([dict(roteiro["final"], final=True)] if roteiro.get("final") else [])
        for i, c in enumerate(itens):
            wav = os.path.join(tmp, f"n{i}.wav")
            falado = tts(c.get("narracao", ""), wav)
            minimo = c.get("dur") or c.get("min", 2.0)
            dur = round(max(minimo, falado + 0.45), 3)
            if falado:
                audios.append((wav, t + 0.15))
            if c.get("final"):
                fim = {"t0": t, "title": c["titulo"], "cta": c["cta"], "sub": c.get("sub", "")}
                c = dict(c, midia=None)
            else:
                cenas.append({"t0": t, "t1": t + dur, "head": c.get("titulo", ""),
                              "idx": len(cenas), "tema": c.get("tema"), "ilu": c.get("ilustracao"),
                              "headDark": bool(c.get("titulo_escuro")),
                              "bg": "media" if c.get("midia") else "solid",
                              "caps": legendas(c.get("narracao", ""), t + 0.15, falado) if falado else []})
            clip = os.path.join(tmp, f"bg{i}.mp4"); fundo(c, dur, clip); clips.append(clip)
            t += dur
        dur_total = round(t, 3)
        spec = {"dur": dur_total, "scenes": cenas, "tags": roteiro.get("tags", []),
                "end": fim if roteiro.get("final") else None}
        json.dump(spec, open(os.path.join(tmp, "spec.json"), "w"), ensure_ascii=False)
        # 1) quadros de sobreposição (texto, legendas, avisos, cartão final)
        subprocess.run(["node", os.path.join(AQUI, "frames.js"), os.path.join(tmp, "spec.json"),
                        os.path.join(tmp, "f"), str(FPS)], check=True)
        # 2) fundo contínuo
        lst = os.path.join(tmp, "bg.txt")
        open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
        bg = os.path.join(tmp, "bg.mp4")
        sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", bg)
        # 3) trilha de narração posicionada no tempo
        entradas, filtros = [], []
        for k, (wav, t0) in enumerate(audios):
            entradas += ["-i", wav]
            filtros.append(f"[{k+2}:a]adelay={int(t0*1000)}:all=1[a{k}]")
        if audios:
            mix = "".join(f"[a{k}]" for k in range(len(audios)))
            filtros.append(f"{mix}amix=inputs={len(audios)}:normalize=0,apad,atrim=0:{dur_total},"
                           f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aud]")
        else:
            entradas += ["-f", "lavfi", "-t", str(dur_total), "-i", "anullsrc=r=48000:cl=stereo"]
            filtros.append("[2:a]anull[aud]")
        # 3b) áudio final em arquivo separado (duração exata), depois junta com o vídeo
        aud = os.path.join(tmp, "aud.m4a")
        sh("ffmpeg", "-y", "-loglevel", "error", *entradas,
           "-filter_complex", ";".join(renum(filtros)),
           "-map", "[aud]", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", str(dur_total), aud)
        # 4) vídeo: fundo + sobreposição + barra de progresso
        vid = os.path.join(tmp, "vid.mp4")
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", bg, "-framerate", str(FPS),
           "-i", os.path.join(tmp, "f", "%05d.png"), "-f", "lavfi", "-i", f"color=c=0xD98B5F:s={W}x12:r={FPS}",
           "-filter_complex", f"[0:v][1:v]overlay=0:0:format=auto:eof_action=repeat[ov];"
                              f"[ov][2:v]overlay=x='-w+w*t/{dur_total}':y={H-12}:eof_action=pass,format=yuv420p[v]",
           "-map", "[v]", "-t", str(dur_total), "-c:v", "libx264", "-profile:v", "high", "-preset", "medium",
           "-crf", "19", "-r", str(FPS), "-pix_fmt", "yuv420p", vid)
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a",
           "-c", "copy", "-shortest", "-movflags", "+faststart", saida)
        print(json.dumps({"saida": saida, "duracao_s": dur_total, "cenas": len(itens)}))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
