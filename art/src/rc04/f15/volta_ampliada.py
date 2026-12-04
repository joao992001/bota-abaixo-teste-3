#!/usr/bin/env python3
"""RC04 F1.5 — comparação AMPLIADA da recuperação: C3 × R01 × R02 (réplica do rig, mesmo boneco e mesmas contas da
Godot), do último quadro congelado à guarda, com o alvo imóvel de projeto. Gera:
  art/out/rc04/f15/volta_C3_R01_R02.png          tira (+0…+16), uma linha por versão
  art/out/rc04/f15/volta_C3_R01_R02_tec.png      a mesma com o esqueleto técnico
  out/videos/rc04_f15_volta_ampliada_60fps.mp4   3 colunas, 60 q/s (a volta 3×, pausa na guarda)
  out/videos/rc04_f15_volta_ampliada_lento.mp4   o mesmo a ¼ da velocidade, com o quadro escrito

  python3 art/src/rc04/f15/volta_ampliada.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import busca31 as B  # noqa: E402
import c31  # noqa: E402

c3 = c31.c3
E, M = c31.E, c31.M
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..', '..', '..'))
OUT = os.path.join(RAIZ, 'art', 'out', 'rc04', 'f15')
VID = os.path.join(RAIZ, 'out', 'videos')


def seqs():
    x1 = json.load(open(os.path.join(AQUI, 'busca31_R01.json')))['x']
    x2 = json.load(open(os.path.join(AQUI, 'busca31_R02.json')))['x']
    return {'C3': c31.c3_seq(), 'R01': B.monta('R01', x1), 'R02 (C3.1)': B.monta('R02', x2)}


def quadro(sq3, t, rot, saida, k=3.4):
    W, H = 1920, 720
    tela = M.BR.Tela(W, H, fundo=E.FUNDO)
    cw = W / 3
    for c, (n, sq) in enumerate(sq3.items()):
        M.PR._texto(tela, c * cw + cw / 2, 22, n, 30, negrito=True, ancora='ma')
        E.celula(tela, c * cw + 0.30 * cw, H - 40, k, sq.quadro(t))
    M.PR._texto(tela, W / 2, H - 30, rot, 24, cor=(0x55, 0x5c, 0x66), ancora='ma')
    tela.final().save(saida)


def video(sq3, pasta, lento=False):
    ts = [c31.tau('+%d' % j) for j in range(0, 17)]
    nomes = ['congelado'] + ['+%d' % j for j in range(1, 17)]
    lista = []
    for t, nm in zip(ts, nomes):
        lista.append((t, nm))
    lista += [(ts[-1], '+16 guarda')] * 12
    n = 0
    voltas = 1 if lento else 3
    for _ in range(voltas):
        for t, nm in [(ts[0], 'congelado')] * 8 + lista:
            quadro(sq3, t, ('quadro %s  ·  ¼ da velocidade' % nm) if lento else nm, os.path.join(pasta, '%04d.png' % n))
            n += 1
    return n


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(VID, exist_ok=True)
    sq3 = seqs()
    ts = [c31.tau('+%d' % j) for j in range(0, 17)]
    c3.tira(sq3, ts, os.path.join(OUT, 'volta_C3_R01_R02.png'), k=1.25)
    c3.tira(sq3, ts, os.path.join(OUT, 'volta_C3_R01_R02_tec.png'), k=1.25, tecnico=True)
    for lento, nome, fr in ((False, 'rc04_f15_volta_ampliada_60fps.mp4', 60), (True, 'rc04_f15_volta_ampliada_lento.mp4', 15)):
        tmp = tempfile.mkdtemp()
        video(sq3, tmp, lento)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fr), '-i', os.path.join(tmp, '%04d.png'),
                        '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '60', os.path.join(VID, nome)],
                       check=True)
        shutil.rmtree(tmp)
        print('ok', os.path.join(VID, nome))
