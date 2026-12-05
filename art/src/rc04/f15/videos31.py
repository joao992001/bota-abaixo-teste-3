#!/usr/bin/env python3
"""RC04 F1.5 — monta os vídeos da C3.1 a partir dos quadros gravados pelo PRÓPRIO MOTOR (xvfb, OpenGL 3, --fixed-fps 60).

Rodadas (mesmas condições; física determinística), layout "ac" limpo, sem VFX do jogo:
  V1 = RIG04_ROTEIRO=f14 RIG04_A=marretao_rc04c2 RIG04_C=marretao_rc04c3   (C2 | C3)
  V2 = RIG04_ROTEIRO=f14 RIG04_A=marretao_rc04c3 RIG04_C=marretao_rc04c31  (C3 | C3.1)
  VJ = o mesmo de V2 com RIG_LAYOUT=c_jogo RIG04_VFX=1                     (só a C3.1, escala do jogo, efeitos do jogo)
  VI = RIG04_ROTEIRO=f15i (interrupções +7/+10)  RIG04_A=…c3 RIG04_C=…c31  (C3 | C3.1)

  python3 art/src/rc04/f15/videos31.py V1 V2 VJ VI [tres|jogo|inter …]   → out/videos/rc04_f15_*.mp4
"""
import csv
import glob
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
VID = os.path.join(RAIZ, 'out', 'videos')
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TINTA = (0x20, 0x24, 0x2c)
CINZA = (0x55, 0x5c, 0x66)
Y0, Y1 = 200, 800          # recorte vertical (o boneco, o alvo e o chão; o resto é céu)


def quadros(d):
    return sorted(glob.glob(os.path.join(d, 'rc04_*.jpg')))


def tel(d):
    rows = list(csv.reader(open(os.path.join(d, 'telemetria.csv')), delimiter=';'))
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def painel(img, lado, rotulo):
    w = img.width // 2
    p = img.crop((lado * w, Y0, (lado + 1) * w, Y1))
    dr = ImageDraw.Draw(p)
    dr.rectangle((0, 0, w, 64), fill=p.getpixel((w // 2, 70)))
    dr.text((20, 12), rotulo, font=ImageFont.truetype(FB, 36), fill=TINTA)
    return p


class Saida:
    def __init__(self, nome, w, h, fps):
        self.w, self.h = w, h
        self.p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
                                   '%dx%d' % (w, h), '-framerate', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '21',
                                   '-pix_fmt', 'yuv420p', '-r', '60', os.path.join(VID, nome)], stdin=subprocess.PIPE)
        self.nome = nome

    def poe(self, img):
        if img.size != (self.w, self.h):
            img = img.resize((self.w, self.h), Image.LANCZOS)
        self.p.stdin.write(img.convert('RGB').tobytes())

    def fecha(self):
        self.p.stdin.close()
        self.p.wait()
        print('ok', self.nome)


def tres(v1, v2):
    q1, q2 = quadros(v1), quadros(v2)
    t1, t2 = tel(v1), tel(v2)
    n = min(len(q1), len(q2))
    print('quadros: V1 %d · V2 %d · telemetria %d/%d' % (len(q1), len(q2), len(t1), len(t2)))
    a = Saida('rc04_f15_C2xC3xC31_60fps.mp4', 1920, 480, 60)
    b = Saida('rc04_f15_C2xC3xC31_lento_diagnostico.mp4', 1920, 600, 15)
    fp = ImageFont.truetype(F, 22)
    for i in range(n):
        i1, i2 = Image.open(q1[i]), Image.open(q2[i])
        pn = [painel(i1, 0, 'C2'), painel(i1, 1, 'C3'), painel(i2, 1, 'C3.1')]
        img = Image.new('RGB', (2400, Y1 - Y0))
        for k, p in enumerate(pn):
            img.paste(p, (k * 800, 0))
        dr = ImageDraw.Draw(img)
        for k in (1, 2):
            dr.line((k * 800, 0, k * 800, img.height), fill=TINTA, width=3)
        a.poe(img)
        # lento: legenda com o quadro, a situação, o motor e a fase de cada versão (telemetria das mesmas rodadas)
        lg = Image.new('RGB', (2400, 150), (0xee, 0xf0, 0xf3))
        d2 = ImageDraw.Draw(lg)
        x1 = t1[i] if i < len(t1) else {}
        x2 = t2[i] if i < len(t2) else {}
        mot = '%s%s%s' % ('ATAQUE ' + x1.get('atk', '') if x1.get('atk') else 'livre',
                          '  · try_attack' if x1.get('try_attack') == '1' else '',
                          '  · CONGELADO' if x1.get('congelado') == '1' else '')
        d2.text((20, 10), 'quadro %s · %s · motor: %s · ¼ da velocidade' % (x1.get('quadro', i), x1.get('fase_roteiro', ''),
                                                                          mot), font=fp, fill=CINZA)
        for k, (txt) in enumerate((x1.get('A_fase', ''), x1.get('C_fase', ''), x2.get('C_fase', ''))):
            d2.text((k * 800 + 20, 60), txt or 'locomoção', font=ImageFont.truetype(FB, 28), fill=TINTA)
        full = Image.new('RGB', (2400, img.height + 150))
        full.paste(img, (0, 0))
        full.paste(lg, (0, img.height))
        b.poe(full)
    a.fecha()
    b.fecha()


def jogo(vj):
    """Escala do jogo (zoom 1): o quadro de 1600×900 é a tela 1920×1080 inteira; recorta a janela 1280×720 sobre a arena
    (o robô anda entre x 605 e 933 do quadro) SEM reescalar: o robô fica com o tamanho relativo de uma tela de jogo."""
    q = quadros(vj)
    s = Saida('rc04_f15_C31_escala_jogo_60fps.mp4', 1280, 720, 60)
    fn = ImageFont.truetype(FB, 26)
    for f in q:
        im = Image.open(f).crop((320, 0, 1600, 720))
        ImageDraw.Draw(im).text((44, 96), 'C3.1 · escala do jogo · efeitos do jogo', font=fn, fill=TINTA)
        s.poe(im)
    s.fecha()


def interrupcoes(vi):
    q, t = quadros(vi), tel(vi)
    s = Saida('rc04_f15_C3xC31_interrupcoes_60fps.mp4', 1600, 600, 60)
    fp = ImageFont.truetype(FB, 30)
    for i, f in enumerate(q):
        im = Image.open(f)
        img = Image.new('RGB', (1600, Y1 - Y0 + 60), (0xee, 0xf0, 0xf3))
        img.paste(painel(im, 0, 'C3'), (0, 0))
        img.paste(painel(im, 1, 'C3.1'), (800, 0))
        dr = ImageDraw.Draw(img)
        dr.line((800, 0, 800, Y1 - Y0), fill=TINTA, width=3)
        x = t[i] if i < len(t) else {}
        nome = x.get('fase_roteiro', '')
        txt = {'I vira': 'interrompe virando', 'I anda': 'interrompe andando', 'I pula': 'interrompe pulando',
               'I esquiva': 'interrompe esquivando'}
        for k, v in txt.items():
            if nome.startswith(k):
                nome = '%s em %s' % (v, nome.split()[-1])
        dr.text((20, Y1 - Y0 + 12), nome, font=fp, fill=TINTA)
        dr.text((820, Y1 - Y0 + 12), x.get('C_fase', ''), font=ImageFont.truetype(F, 24), fill=CINZA)
        s.poe(img)
    s.fecha()


if __name__ == '__main__':
    v1, v2, vj, vi = sys.argv[1:5]
    os.makedirs(VID, exist_ok=True)
    so = sys.argv[5:] or ['tres', 'jogo', 'inter']
    if 'tres' in so:
        tres(v1, v2)
    if 'jogo' in so:
        jogo(vj)
    if 'inter' in so:
        interrupcoes(vi)
