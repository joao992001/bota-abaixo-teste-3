#!/usr/bin/env python3
"""Bota-Abaixo — ferramenta ÚNICA de produção e verificação de animação (RC04 F2.0).

A Godot (headless) é a fonte de verdade: esta ferramenta só roda o laboratório do motor (`--rig04`), lê a telemetria
quadro a quadro e monta relatórios, folhas, vídeos e o pacote do revisor. A réplica Python da F1 (art/src/rc04/) está
CONGELADA: serve só para reproduzir os estudos antigos; as medidas da F1.4/F1.5 são reusadas daqui (não copiadas).

Parâmetros comuns: --personagem (marretao) · --acao (pesado) · versões (A, C, C2, C3, C3.1 ou o nome do arquivo em
data/rigs/) · --roteiro ("" F1, f14 = 11 situações, f15 = 11 + 20 interrupções, f15i = interrupções +7/+10).

  python3 tools/anim.py rodar --a C3 --c C3.1 --roteiro f15 --saida DIR             telemetria headless (~11 s)
  python3 tools/anim.py rodar --a C3 --c C3.1 --roteiro f14 --saida DIR --quadros [--so "1 parado,4 corrida"]
                                                    [--layout ac|ac_juntas|c_jogo] [--vfx]   quadros (xvfb) + telemetria
  python3 tools/anim.py medir DIR [--pista C]                                        critérios por situação + saídas
  python3 tools/anim.py comparar DIR1:A:C2 DIR1:C:C3 DIR2:C:C3.1 [--csv ARQ]         tabela entre versões (mesmo roteiro)
  python3 tools/anim.py regressao [--raiz COPIA] [--atualizar]                       referências + invariantes + defeitos
  python3 tools/anim.py folhas DIR1:A:C2 DIR1:C:C3 DIR2:C:C3.1 --sit "1 parado" [--escala 1] --saida PASTA
  python3 tools/anim.py videos DIR1:A:C2 DIR1:C:C3 DIR2:C:C3.1 --saida ARQ.mp4 [--lento] | --jogo DIR --saida ARQ.mp4
  python3 tools/anim.py revisao DIR:A:C3 DIR:C:C3.1 --sit "1 parado,4 corrida" --saida PASTA   pacote do revisor
  RIG04_RES=1920 python3 tools/anim.py rodar --a C3 --c C3.1 --roteiro f21 --layout oficial --quadros --saida DIR
  python3 tools/anim.py auditoria DIR --saida PASTA                                  personagem inteiro: jogo × lab (F2.1)
  python3 tools/anim.py lancadores [--zip NOME]                                      .bat (tools/anim_lancadores.json) + zip
  python3 tools/anim.py binario --a C3 --c C3.1 --roteiro f15                        binário exportado × editor (sha256)
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
REF = os.path.join('tests', 'anim_ref', 'rc04.json')
REF_DIR = os.path.join('tests', 'anim_ref', 'rc04')
sys.path.insert(0, os.path.join(RAIZ, 'art', 'src', 'rc04', 'f14'))
sys.path.insert(0, os.path.join(RAIZ, 'art', 'src', 'rc04', 'f15'))
import criterios as K  # noqa: E402  (F1.4: critérios por situação — congelado, reusado)
import e04  # noqa: E402            (F1.5: giro do cabo na tela nas saídas — congelado, reusado)

PERSONAGENS = {
    'marretao': {'A': '', 'C': 'marretao_rc04', 'C2': 'marretao_rc04c2', 'C3': 'marretao_rc04c3', 'C3.1': 'marretao_rc04c31',
                 'R1': 'marretao_rc04r1', 'R1A': 'marretao_rc04r1a', 'RC05': 'marretao_rc05'},   # F2.2: C3.1 + rápido no formato de ação
}
ACOES = {'pesado': {'roteiros': ['', 'f14', 'f15', 'f15i'], 'situacoes': K.SITUACOES},
         'personagem': {'roteiros': ['f21']},   # F2.1: auditoria
         'rapido': {'roteiros': ['f22']}}       # F2.2: golpe rápido (anim.py rapido)   # F2.1: auditoria (movimentação, combate, continuidade)
TEL_COLUNA_PISTA = ('fase', 'px', 'py', 'ang', 'dist', 'mao', 'desl', 'pen_ferr', 'pen_corpo', 'juntas', 'fx')


def godot():
    return os.environ.get('GODOT', 'godot')


def versao(v, personagem='marretao'):
    """Apelido (C3.1) ou nome do arquivo (marretao_rc04c31) → valor de RIG04_A/RIG04_C ("" = marretao.json, RC03b)."""
    return PERSONAGENS[personagem].get(v, v)


def arquivo_versao(env):
    return os.path.join('data', 'rigs', (env or 'marretao') + '.json')


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode('utf-8')).hexdigest()


# ── execução ────────────────────────────────────────────────────────────────────────────────────────────────────────

def rodar(a, c, roteiro, saida, quadros=False, layout='ac', vfx=False, so='', binario=None, raiz=RAIZ, quieto=True):
    os.makedirs(saida, exist_ok=True)
    env = dict(os.environ, RIG04_A=a, RIG04_C=c, RIG04_ROTEIRO=roteiro, RIG_LAYOUT=layout)
    for k in ('RIG_SEM_QUADROS', 'RIG04_VFX', 'RIG04_SO'):
        env.pop(k, None)
    if not quadros:
        env['RIG_SEM_QUADROS'] = '1'
    if vfx:
        env['RIG04_VFX'] = '1'
    if so:
        env['RIG04_SO'] = so
    exe = [binario] if binario else [godot(), '--path', os.path.join(raiz, 'game')]
    if quadros:
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + exe + ['--rendering-driver', 'opengl3']
    else:
        cmd = exe + ['--headless']
    cmd += ['--fixed-fps', '60', '--', '--rig04=' + os.path.abspath(saida)]
    log = open(os.path.join(saida, 'godot.log'), 'w')
    r = subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, cwd=raiz)
    tel = os.path.join(saida, 'telemetria.csv')
    if r.returncode != 0 or not os.path.exists(tel):
        sys.exit('falhou (%d): veja %s' % (r.returncode, os.path.join(saida, 'godot.log')))
    if not quieto:
        print('ok %s (%d linhas)' % (tel, sum(1 for _ in open(tel))))
    return tel


# ── leitura e medidas ───────────────────────────────────────────────────────────────────────────────────────────────

def le_texto(p):
    if os.path.isdir(p):
        p = os.path.join(p, 'telemetria.csv')
    if p.endswith('.gz'):
        return gzip.open(p, 'rb').read().decode('utf-8')
    return open(p, encoding='utf-8').read()


def linhas(texto):
    rows = list(csv.reader(io.StringIO(texto), delimiter=';'))
    return [dict(zip(rows[0], r)) for r in rows[1:] if r]


def sel_situacao(lin, s):
    sel = [x for x in lin if x['fase_roteiro'] == s]
    if sel:
        ult = int(sel[-1]['quadro'])
        sel += [x for x in lin if int(x['quadro']) > ult and x['fase_roteiro'] == 'guarda' and int(x['quadro']) <= ult + 40]
    return sel


def situacoes(lin):
    vistos = []
    for x in lin:
        n = x['fase_roteiro']
        if n not in vistos and n not in ('guarda', 'volta', 'prepara', 'prepara golpes'):
            vistos.append(n)
    return vistos


def _saidas(texto, pista):
    tmp = tempfile.mkdtemp()
    try:
        open(os.path.join(tmp, 'telemetria.csv'), 'w', encoding='utf-8').write(texto)
        return {r['situacao']: r for r in e04.saidas(tmp, pista, so=['I ', '8 controle', '5 virada', '7 esquiva'])}
    finally:
        shutil.rmtree(tmp)


def medidas(texto, pista):
    """{situação: medidas} — critérios da F1.4 (`mede`) + giro na tela da saída (E04) + cabeça–alvo por fase."""
    lin = linhas(texto)
    out = {}
    sai = _saidas(texto, pista)
    for s in situacoes(lin):
        sel = sel_situacao(lin, s)
        m = K.mede(sel, pista) if any('heavy' in x['cmd'] for x in sel) else {}
        m = dict(m)
        # cabeça da marreta × alvo depois do contato, só nos quadros "acerto +4…+7" (a passagem rente: D8)
        rente = [float(x[pista + '_pen_ferr']) for x in sel if x[pista + '_fase'].startswith('acerto +')
                 and 4 <= int(x[pista + '_fase'].split('+')[1].split()[0]) <= 7]
        if rente:
            m['cabeca_alvo_4a7'] = round(min(rente), 2)
        if s in sai:
            r = sai[s]
            m.update(pico_tela=round(r['pico_tela'], 1), corrido=round(r['corrido']), percurso=round(r['percurso']),
                     saida_q=r['quadros'], inversao=round(r['acel'][1], 1), saida_alvo=round(r['pen_min'], 1))
        out[s] = m
    return out


def _num(v):
    """'22.7 (acerto +9)' → 22.7; '+28' → 28; '—' → None."""
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).split()[0].replace('+', ''))
    except ValueError:
        return None


# ── regressão ───────────────────────────────────────────────────────────────────────────────────────────────────────
# A. INVARIANTES (exatas, valem para qualquer versão): arquivo da versão intacto; acerto no MESMO quadro do motor;
#    congelamento (hitstop) com o mesmo nº de quadros; mesmo quadro de devolução do controle e de fim da animação;
#    cancelamentos (erro/esquiva) sem acerto; mãos nas pegas (≤ 1 px); pé apoiado sem deslizar (≤ 0,5 px).
# B. MÉTRICAS COM TOLERÂNCIA (comparadas com a referência; só valem se a telemetria não for idêntica): face no contato,
#    cabeça–alvo, giro na tela, acelerações. Tolerâncias em TOL (justificadas na doc).
# C. DEFEITOS CONHECIDOS (tests/anim_ref/rc04.json → "defeitos"): limites que NÃO podem piorar; não são meta.
# D. REGRESSÃO = qualquer A falhando, qualquer C piorando ou B fora da tolerância.
EXATAS = ('acerto_N+', 'solta', 'cong', 'anim_fim', 'motor_livre', 'cede_q', 'livre_q', 'saida_q')
TOL = {'face_px': 0.5, 'marreta_cong': 0.5, 'marreta_volta': 0.5, 'corpo_volta': 0.5, 'cabeca_alvo_4a7': 0.5,
       'acel_corpo': 1.0, 'acel_ponta': 1.0, 'ferr_ang': 1.0, 'pico_tela': 1.0, 'inversao': 1.0, 'corrido': 5.0,
       'percurso': 5.0, 'saida_alvo': 0.5, 'mao_px': 0.2, 'pe_desl_px': 0.2}
LIMITE_MAO, LIMITE_PE, LIMITE_FACE = 1.0, 0.5, 1.0   # regra de ouro: no quadro do acerto a FACE toca o alvo (±1 px)


def invariantes(ref_m, novo_m, pista, rotulo):
    """Exatas (relógio do motor) + limites absolutos de contato. Um limite absoluto só vale onde a REFERÊNCIA já o cumpria
    (a versão A, RC03b, nunca teve a face no alvo: isso é dela, não é regressão; lá a métrica cai na tolerância B)."""
    falhas = []
    for s, r in ref_m.items():
        n = novo_m.get(s, {})
        for k in EXATAS:
            if k in r and str(r[k]) != str(n.get(k)):
                falhas.append('%s %s · %s: %s → %s' % (rotulo, s, k, r[k], n.get(k)))
        for k, lim, txt in (('face_px', LIMITE_FACE, 'face da ferramenta a %.2f px do alvo no acerto'),
                            ('mao_px', LIMITE_MAO, 'mãos fora da pega %.2f px'), ('pe_desl_px', LIMITE_PE, 'pé desliza %.2f px')):
            a, b = _num(r.get(k)), _num(n.get(k))
            if a is not None and b is not None and abs(a) <= lim < abs(b):
                falhas.append('%s %s · %s (máx ±%.1f; referência %.2f)' % (rotulo, s, txt % b, lim, a))
    return falhas


def tolerancias(ref_m, novo_m, rotulo):
    fora = []
    for s, r in ref_m.items():
        n = novo_m.get(s, {})
        for k, t in TOL.items():
            a, b = _num(r.get(k)), _num(n.get(k))
            if a is not None and b is not None and abs(a - b) > t:
                fora.append('%s %s · %s: %s → %s (tol %s)' % (rotulo, s, k, r.get(k), n.get(k), t))
    return fora


def defeitos(regras, medidas_por_pista):
    """C: cada regra {id, versao, pista, situacoes, metrica, limite, sentido: "min" (não pode CAIR abaixo) | "max"}."""
    res = []
    for d in regras:
        m = medidas_por_pista.get((d['caso'], d['pista']), {})
        vals = [(s, _num(m.get(s, {}).get(d['metrica']))) for s in d['situacoes']]
        vals = [(s, v) for s, v in vals if v is not None]
        if not vals:
            res.append((d, None, 'NÃO MEDIDO'))
            continue
        pior = min(vals, key=lambda x: x[1]) if d['sentido'] == 'min' else max(vals, key=lambda x: x[1])
        ok = pior[1] >= d['limite'] if d['sentido'] == 'min' else pior[1] <= d['limite']
        res.append((d, pior, 'aceito (não piorou)' if ok else 'PIOROU'))
    return res


def _diff_texto(a, b):
    la, lb = a.splitlines(), b.splitlines()
    if len(la) != len(lb):
        return 'nº de linhas %d → %d' % (len(la), len(lb))
    h = la[0].split(';')
    cols, quadros = {}, []
    for x, y in zip(la[1:], lb[1:]):
        if x != y:
            quadros.append(x.split(';')[0] + ' ' + x.split(';')[1])
            for k, (u, v) in enumerate(zip(x.split(';'), y.split(';'))):
                if u != v:
                    cols[h[k]] = cols.get(h[k], 0) + 1
    if not quadros:
        return 'idênticas'
    return '%d quadros diferem (1º: %s; último: %s); colunas: %s' % (
        len(quadros), quadros[0], quadros[-1], ', '.join('%s×%d' % kv for kv in sorted(cols.items(), key=lambda kv: -kv[1])[:10]))


def regressao(raiz=RAIZ, atualizar=False, tel_dir=None):
    ref = json.load(open(os.path.join(raiz, REF)))
    if tel_dir is None:
        tel_dir = tempfile.mkdtemp(prefix='anim_reg_')
        env = dict(os.environ, ANIM_TEL_DIR=tel_dir)
        log = os.path.join(tel_dir, 'godot.log')
        subprocess.run([godot(), '--headless', '--path', os.path.join(raiz, 'game'), '--fixed-fps', '60', '--', '--autotest',
                        '--so=anim_regressao'], env=env, stdout=open(log, 'w'), stderr=subprocess.STDOUT, cwd=raiz)
    ok_geral = True
    med = {}
    log = os.path.join(tel_dir, 'godot.log')
    if os.path.exists(log):
        for l in open(log, encoding='utf-8', errors='replace'):
            if l.strip().startswith('FALHA'):
                ok_geral = False
                print('  A/D FALHA na bateria: ' + l.strip()[6:])
    print('# Regressão das versões experimentais da animação (%s)' % os.path.relpath(os.path.join(raiz, REF), raiz))
    # A0: integridade dos arquivos das versões (congeladas)
    for v, info in ref.get('versoes', {}).items():
        p = os.path.join(raiz, info['arquivo'])
        try:
            dados = open(p, 'rb').read()
            json.loads(dados)
            h = sha(dados)
        except (OSError, ValueError) as e:
            h = 'ilegível: %s' % e
        if atualizar:
            info['sha256'] = h
        elif h != info['sha256']:
            ok_geral = False
            print('  A FALHA  arquivo da versão %s (%s) mudou: sha %s ≠ %s' % (v, info['arquivo'], h[:12], info['sha256'][:12]))
    for caso in ref['casos']:
        p = os.path.join(tel_dir, caso['id'] + '.csv')
        if not os.path.exists(p):
            print('  FALHA  %s: a bateria não gravou a telemetria (veja %s)' % (caso['id'], os.path.join(tel_dir, 'godot.log')))
            ok_geral = False
            continue
        novo = open(p, encoding='utf-8').read()
        gz = os.path.join(raiz, REF_DIR, caso['id'] + '.csv.gz')
        if atualizar:
            os.makedirs(os.path.dirname(gz), exist_ok=True)
            with open(gz, 'wb') as f, gzip.GzipFile(fileobj=f, mode='wb', mtime=0, filename='') as g:
                g.write(novo.encode('utf-8'))
            caso['sha256'] = sha(novo)
            caso['quadros'] = novo.count('\n') - 1
            print('  referência gravada: %s (%d quadros, sha %s)' % (os.path.relpath(gz, raiz), caso['quadros'], caso['sha256'][:12]))
            continue
        antigo = le_texto(gz)
        igual = sha(novo) == caso['sha256'] == sha(antigo)
        rot = {'A': '%s/%s' % (caso['id'], caso['rotulo_a']), 'C': '%s/%s' % (caso['id'], caso['rotulo_c'])}
        for pista in 'AC':
            med[(caso['id'], pista)] = medidas(novo, pista)
        if igual:
            print('  ok  %s (%s): telemetria IDÊNTICA à referência, %d quadros (sha %s)' % (caso['id'], caso['descricao'],
                                                                                             caso['quadros'], caso['sha256'][:12]))
        else:
            ok_geral = False
            print('  D REGRESSÃO?  %s: telemetria DIFERENTE da referência — %s' % (caso['id'], _diff_texto(antigo, novo)))
        for pista in 'AC':
            rm = medidas(antigo, pista)
            inv = invariantes(rm, med[(caso['id'], pista)], pista, rot[pista])
            for f in inv:
                print('  A FALHA  ' + f)
            ok_geral &= not inv
            if not igual:
                for f in tolerancias(rm, med[(caso['id'], pista)], rot[pista]):
                    print('  B fora da tolerância  ' + f)
    if atualizar:
        json.dump(ref, open(os.path.join(raiz, REF), 'w'), ensure_ascii=False, indent=1)
        print('referências atualizadas em %s — confira o diff e registre o motivo' % REF)
        return True
    print('## C — defeitos conhecidos (aceitos provisoriamente; o limite é "não piorar", não é meta)')
    for d, pior, estado in defeitos(ref.get('defeitos', []), med):
        val = '—' if pior is None else '%s = %s (%s)' % (d['metrica'], pior[1], pior[0])
        print('  %-5s %-22s %s · limite %s %s · %s' % (d['id'], estado, val, '≥' if d['sentido'] == 'min' else '≤', d['limite'], d['descricao']))
        ok_geral &= estado != 'PIOROU'
    print('RESULTADO: %s' % ('OK — nenhuma regressão' if ok_geral else 'REGRESSÃO (ver A/B/C/D acima)'))
    return ok_geral


# ── comparação, folhas, vídeos, revisão ─────────────────────────────────────────────────────────────────────────────

def _trios(specs):
    out = []
    for s in specs:
        d, p, r = s.rsplit(':', 2)
        out.append((d, p, r))
    return out


def comparar(specs, csv_saida=None, sits=None):
    trios = _trios(specs)
    meds = [(r, medidas(le_texto(d), p)) for d, p, r in trios]
    # a mesma versão em duas rodadas tem de medir igual (prova de que as rodadas são comparáveis)
    por_rot = {}
    for r, m in meds:
        por_rot.setdefault(r, []).append(m)
    for r, ms in por_rot.items():
        if len(ms) > 1:
            sem = [json.dumps({s_: {k: v for k, v in m_.items() if k != 'cong'} for s_, m_ in x.items()}, sort_keys=True) for x in ms]
            print('%s nas %d rodadas: %s' % (r, len(ms), 'IDÊNTICA (rodadas comparáveis)' if len(set(sem)) == 1
                                              else 'DIFERENTE — rodadas não comparáveis'))   # cong só é medido na pista C
    cols, linhas_ = ['situacao', 'versao'], []
    sits = sits or list(meds[0][1].keys())
    for s in sits:
        for r, m in meds:
            if s in m:
                lin = dict(situacao=s, versao=r, **m[s])
                for k in lin:
                    if k not in cols:
                        cols.append(k)
                linhas_.append(lin)
    print('| ' + ' | '.join(cols) + ' |')
    print('|' + '---|' * len(cols))
    for lin in linhas_:
        print('| ' + ' | '.join(str(lin.get(k, '')) for k in cols) + ' |')
    if csv_saida:
        with open(csv_saida, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter=';')
            w.writeheader()
            w.writerows(linhas_)
    return linhas_


CORTE = {'A': (170, 300, 690, 650), 'C': (970, 300, 1490, 650)}        # painel do layout "ac" (quadro 1600×900)
ZOOM = {'A': (260, 320, 640, 640), 'C': (1060, 320, 1440, 640)}         # mãos, ferramenta e alvo (ampliar 2×)


def _img(d, q):
    from PIL import Image
    return Image.open(os.path.join(d, 'rc04_%04d.jpg' % int(q)))


def _fonte(t, negrito=False):
    from PIL import ImageFont
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if negrito else ''), t)


def janela(lin, s, pista='C', antes=2, depois=3, maximo=40):
    """Índices de quadro do último quadro congelado (ou do 'cede') ao fim da animação da situação."""
    idx = [i for i, x in enumerate(lin) if x['fase_roteiro'] == s]
    if not idx:
        return []
    ced = [i for i in idx if lin[i][pista + '_fase'].startswith('cede')]
    cg = [i for i in idx if lin[i]['congelado'] == '1']
    ini = (ced[0] - antes) if ced else (cg[-1] if cg else idx[0])
    fim = ini + 1
    while fim < len(lin) - 1 and (lin[fim]['C_fase'] or lin[fim]['A_fase']) and fim - ini < maximo:
        fim += 1
    return [int(lin[i]['quadro']) for i in range(ini, min(fim + depois, len(lin)))]


def folha(trios, quadros, rotulos, titulo, saida, escala=0.5, cols=10, zoom=False):
    from PIL import Image, ImageDraw
    corte = ZOOM if zoom else CORTE
    k_esc = 2.0 if zoom else escala
    w = int((corte['A'][2] - corte['A'][0]) * k_esc)
    h = int((corte['A'][3] - corte['A'][1]) * k_esc)
    nl = (len(quadros) + cols - 1) // cols
    bloco = len(trios) * h + 20
    img = Image.new('RGB', (70 + cols * w, 30 + nl * bloco), 'white')
    dr = ImageDraw.Draw(img)
    dr.text((8, 6), titulo, font=_fonte(16, True), fill='black')
    for n, (q, rot) in enumerate(zip(quadros, rotulos)):
        x0, y0 = 70 + (n % cols) * w, 30 + (n // cols) * bloco
        for k, (d, p, _) in enumerate(trios):
            img.paste(_img(d, q).crop(corte[p]).resize((w, h), Image.LANCZOS), (x0, y0 + 18 + k * h))
        dr.text((x0 + 3, y0 + 2), rot, font=_fonte(13), fill='black')
        dr.line([(x0, y0), (x0, y0 + bloco - 2)], fill='#999')
        if n % cols == 0:
            for k, (_, _, r) in enumerate(trios):
                dr.text((6, y0 + 18 + k * h + h // 2 - 8), r, font=_fonte(16, True), fill='black')
    img.save(saida)
    return saida


def _rotulos(lin_por_q, quadros, pista='C'):
    return ['q%s %s' % (q, (lin_por_q[q][pista + '_fase'] or 'locom.').replace('acerto ', '').replace('cede ao controle', 'cede')[:16])
            for q in quadros]


def folhas(specs, sits, saida, escala=0.5, zoom=False):
    trios = _trios(specs)
    lin = linhas(le_texto(trios[-1][0]))
    por_q = {int(x['quadro']): x for x in lin}
    os.makedirs(saida, exist_ok=True)
    feitos = []
    for s in sits:
        qs = janela(lin, s)
        nome = s.replace(' ', '_').replace('+', '')
        if escala <= 0.5 and not zoom:   # folha de visão geral: tudo numa imagem
            feitos.append(folha(trios, qs, _rotulos(por_q, qs), '%s — quadros do motor, 60 q/s (rótulo = fase da última linha)' % s,
                                os.path.join(saida, nome + '.png'), escala))
            continue
        # resolução integral / ampliada: páginas de no máx. ~1600 px de largura (quem lê não reduz a imagem)
        cols = 2 if zoom else max(1, int(1500 // ((CORTE['A'][2] - CORTE['A'][0]) * escala)))
        por_pag = cols * 2
        for k in range(0, len(qs), por_pag):
            pq = qs[k:k + por_pag]
            feitos.append(folha(trios, pq, _rotulos(por_q, pq), '%s — q%d…q%d (%s; %d/%d)' % (
                s, pq[0], pq[-1], 'ampliado 2×' if zoom else 'resolução integral', k // por_pag + 1, (len(qs) + por_pag - 1) // por_pag),
                os.path.join(saida, '%s%s_%02d.png' % ('zoom_' if zoom else '', nome, k // por_pag + 1)), escala, cols=cols, zoom=zoom))
    return feitos


class _Video:
    def __init__(self, arq, w, h, fps):
        self.w, self.h = w, h
        self.p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h),
                                   '-framerate', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p',
                                   '-r', '60', arq], stdin=subprocess.PIPE)

    def poe(self, img):
        from PIL import Image
        if img.size != (self.w, self.h):
            img = img.resize((self.w, self.h), Image.LANCZOS)
        self.p.stdin.write(img.convert('RGB').tobytes())

    def fecha(self):
        self.p.stdin.close()
        self.p.wait()


def videos(specs, saida, lento=False, y0=200, y1=800):
    """Painéis lado a lado (um por versão), 60 q/s; --lento = ¼ da velocidade com quadro, situação, motor e fase."""
    from PIL import Image, ImageDraw
    trios = _trios(specs)
    # só os quadros gravados (a captura curta --so grava só as situações pedidas)
    tel = {d: [x for x in linhas(le_texto(d)) if os.path.exists(os.path.join(d, 'rc04_%04d.jpg' % int(x['quadro'])))] for d, _, _ in trios}
    n = min(len(tel[d]) for d in tel)
    W = 800 * len(trios)
    v = _Video(saida, min(W, 2400), int((y1 - y0 + (150 if lento else 0)) * min(W, 2400) / W) // 2 * 2, 15 if lento else 60)
    for i in range(n):
        q = int(tel[trios[0][0]][i]['quadro'])
        img = Image.new('RGB', (W, y1 - y0 + (150 if lento else 0)), (0xee, 0xf0, 0xf3))
        dr = ImageDraw.Draw(img)
        for k, (d, p, r) in enumerate(trios):
            x = 0 if p == 'A' else 800
            painel = _img(d, q).crop((x, y0, x + 800, y1))
            ImageDraw.Draw(painel).text((20, 12), r, font=_fonte(36, True), fill=(0x20, 0x24, 0x2c))
            img.paste(painel, (k * 800, 0))
            if k:
                dr.line((k * 800, 0, k * 800, y1 - y0), fill=(0x20, 0x24, 0x2c), width=3)
            if lento:
                x_ = tel[d][i]
                dr.text((k * 800 + 20, y1 - y0 + 60), x_[p + '_fase'] or 'locomoção', font=_fonte(28, True), fill=(0x20, 0x24, 0x2c))
        if lento:
            x_ = tel[trios[0][0]][i]
            mot = ('ATAQUE ' + x_['atk']) if x_['atk'] else 'livre'
            mot += '  · try_attack' if x_['try_attack'] == '1' else ''
            mot += '  · CONGELADO' if x_['congelado'] == '1' else ''
            dr.text((20, y1 - y0 + 10), 'quadro %d · %s · motor: %s · ¼ da velocidade' % (q, x_['fase_roteiro'], mot), font=_fonte(22),
                    fill=(0x55, 0x5c, 0x66))
        v.poe(img)
    v.fecha()
    print('ok', saida, '(%d quadros)' % n)


def video_jogo(d, saida):
    """Escala do jogo (layout c_jogo, zoom 1): janela 1280×720 sobre a arena, SEM reescalar."""
    from PIL import ImageDraw
    lin = [x for x in linhas(le_texto(d)) if os.path.exists(os.path.join(d, 'rc04_%04d.jpg' % int(x['quadro'])))]
    v = _Video(saida, 1280, 720, 60)
    for x in lin:
        im = _img(d, x['quadro']).crop((320, 0, 1600, 720))
        ImageDraw.Draw(im).text((44, 96), 'escala do jogo', font=_fonte(26, True), fill=(0x20, 0x24, 0x2c))
        v.poe(im)
    v.fecha()
    print('ok', saida)


PEDIDO_REVISOR = """Revisão independente, SOMENTE LEITURA ({acao} do {personagem}: {versoes}). Não corrija nem aprove pelo usuário.
Material neste pacote ({pasta}):
- `folhas/*.png`: quadros do MOTOR em resolução integral (1 linha por versão), do último congelado/cede ao fim.
- `zoom/*.png`: os mesmos quadros ampliados 2× nas mãos, ferramenta e alvo (cotovelos, pegas, contato).
- `jogo_1x/*.png` (se houver): a versão nova na escala do jogo, com efeitos.
- `criterios.csv`: medidas por situação (telemetria do motor). `INDICE.md`: sequências, quadros e fases.
Avalie pela rubrica oficial 0–4 (`.claude/skills/direcao-animacao/references/rubrica.md`), formato "Registro padrão".
NÃO dê nota ao que este material não permite ver (Responsividade e Continuidade pedem jogar; marque NÃO INSPECIONADO).
Diga onde números e imagens divergem. Até 40 linhas. Pontos a olhar: {foco}
"""


def revisao(specs, sits, saida, jogo=None, foco='peso, contato, silhueta depois do contato, mãos/cotovelos, pés, saída.'):
    trios = _trios(specs)
    os.makedirs(saida, exist_ok=True)
    fl = folhas(specs, sits, os.path.join(saida, 'folhas'), escala=1.0)
    zm = folhas(specs, sits, os.path.join(saida, 'zoom'), zoom=True)
    comparar(specs, csv_saida=os.path.join(saida, 'criterios.csv'), sits=sits)
    lin = linhas(le_texto(trios[-1][0]))
    idx = ['# Pacote de revisão', '', 'Versões: ' + ', '.join('%s (pista %s de %s)' % (r, p, d) for d, p, r in trios), '']
    for s in sits:
        qs = janela(lin, s)
        por_q = {int(x['quadro']): x for x in lin}
        idx.append('## %s — quadros %d…%d' % (s, qs[0], qs[-1]) if qs else '## %s — (não está na rodada)' % s)
        for q in qs:
            idx.append('- q%d · %s · %s' % (q, por_q[q]['C_fase'] or 'locomoção', 'CONGELADO' if por_q[q]['congelado'] == '1' else ''))
    if jogo:
        from PIL import Image
        lj = linhas(le_texto(jogo))
        os.makedirs(os.path.join(saida, 'jogo_1x'), exist_ok=True)
        for s in sits:
            qs = janela(lj, s, antes=4)
            if not qs:
                continue
            tira = Image.new('RGB', (150 * len(qs), 120), 'white')
            pq = {int(x['quadro']): x for x in lj}
            for n, q in enumerate(qs):
                sx = 800 + (float(pq[q]['x']) - 524) * 0.8333
                tira.paste(_img(jogo, q).crop((int(sx - 55), 400, int(sx - 55) + 150, 520)), (150 * n, 0))
            tira.save(os.path.join(saida, 'jogo_1x', s.replace(' ', '_').replace('+', '') + '.png'))
    open(os.path.join(saida, 'INDICE.md'), 'w').write('\n'.join(idx) + '\n')
    open(os.path.join(saida, 'PEDIDO_REVISOR.md'), 'w').write(PEDIDO_REVISOR.format(
        acao='pesado', personagem='Marretão', versoes=' × '.join(r for _, _, r in trios), pasta=os.path.abspath(saida), foco=foco))
    print('ok pacote do revisor em %s (%d folhas, %d ampliadas)' % (saida, len(fl), len(zm)))


# ── auditoria do personagem inteiro (F2.1): layout "oficial", quadros 1920×1080 (RIG04_RES=1920), roteiro f21 ────────

BLOCOS = {'A': 'Bloco A · Movimentação', 'B': 'Bloco B · Combate', 'C': 'Bloco C · Continuidade'}
AUD_Y = (230, 710)          # faixa vertical de cada painel (só a pista seguida; a outra pista fica de fora)
AUD_PAINEL = (('OFICIAL (jogo)', 0), ('LAB', 960))


def trechos(lin, todos=False):
    """[(nome, [quadros])] na ordem do roteiro; 'guarda'/'volta'/'prepara' e passos de alvo ficam com o trecho seguinte.
    todos=True (F2.2): qualquer situação nomeada do roteiro (não só os blocos A/B/C da auditoria)."""
    out = []
    for x in lin:
        n = x['fase_roteiro']
        if todos:
            if n in ('guarda', 'volta', 'prepara', 'prepara golpes', ''):
                continue
        elif n[:2] not in ('A ', 'B ', 'C ') or n.endswith(' alvo') or n.endswith('alvo longe'):
            continue
        if not out or out[-1][0] != n:
            out.append((n, []))
        out[-1][1].append(int(x['quadro']))
    return out


def auditoria(d, saida, rotulo_lab='C3.1', amostras=8, paineis=AUD_PAINEL, larg=960, nome_video='marretao_auditoria_60fps.mp4',
              lento=1, recorte=None, todos=False, legenda=None, folhas=True):
    """paineis/larg (F2.2): painéis da tela capturada (3 × 640 no layout "tres"); lento = cada quadro repetido n vezes
    (¼ = 4); recorte = (x0, x1) só uma faixa da tela (ex.: o painel do rápido novo, escala do jogo); todos = trechos
    de qualquer roteiro."""
    from PIL import Image, ImageDraw
    lin = [x for x in linhas(le_texto(d)) if os.path.exists(os.path.join(d, 'rc04_%04d.jpg' % int(x['quadro'])))]
    os.makedirs(os.path.join(saida, 'folhas'), exist_ok=True)
    h = AUD_Y[1] - AUD_Y[0]
    X0, X1 = recorte or (0, 1920)
    W = X1 - X0
    v = _Video(os.path.join(saida, nome_video), W, h + 44, 60)
    if legenda is None:
        legenda = 'esquerda: jogo oficial · direita: laboratório %s · escala do jogo, 60 q/s' % rotulo_lab
    if lento > 1:
        legenda += ' · LENTO 1/%d' % lento
    for x in lin:
        im = Image.open(os.path.join(d, 'rc04_%04d.jpg' % int(x['quadro']))).crop((X0, AUD_Y[0], X1, AUD_Y[1]))
        quadro = Image.new('RGB', (W, h + 44), (0xee, 0xf0, 0xf3))
        quadro.paste(im, (0, 0))
        dr = ImageDraw.Draw(quadro)
        n = x['fase_roteiro']
        txt = ('%s · %s' % (BLOCOS[n[0]], n[2:])) if n[:2] in ('A ', 'B ', 'C ') else n
        txt += '   q%s%s' % (x['quadro'], '  ACERTO' if x['try_attack'] == '1' else ('  ERRO' if x['try_attack'] == '2' else ''))
        dr.text((16, h + 10), txt, font=_fonte(20), fill=(0x40, 0x46, 0x50))
        dr.text((max(16, W - 30 - 9 * len(legenda)), h + 12), legenda, font=_fonte(16), fill=(0x80, 0x86, 0x90))
        for _ in range(lento):
            v.poe(quadro)
    v.fecha()
    if not folhas:
        print('ok %s' % os.path.join(saida, nome_video))
        return
    tr = trechos(lin, todos)
    idx = ['# Auditoria visual — índice dos trechos (quadro do motor, 60 q/s; vídeo = mesma ordem)', '',
           '| Trecho | Quadros | Segundos no vídeo | Ataque do motor | Folhas |', '|---|---|---|---|---|']
    q0 = int(lin[0]['quadro'])
    por_q = {int(x['quadro']): x for x in lin}
    pos_video = {int(x['quadro']): i for i, x in enumerate(lin)}
    for k, (n, qs) in enumerate(tr):
        atk = sorted({por_q[q]['atk'] for q in qs if por_q[q]['atk']})
        hit = [q for q in qs if por_q[q]['try_attack'] == '1']
        sel = [qs[int(i * (len(qs) - 1) / max(1, amostras - 1))] for i in range(min(amostras, len(qs)))]
        nome = '%02d_%s' % (k + 1, n.replace(' ', '_').replace('→', 'a').replace('×', 'x').replace('/', '-'))
        # 1×: escala do jogo (recorte 240×200 em volta do robô de cada painel); 2×: o mesmo ampliado
        for esc, suf in ((1, ''), (2, '_2x')):
            W, H = 240 * esc, 200 * esc
            img = Image.new('RGB', (110 + len(sel) * W, 24 + len(paineis) * H), 'white')
            dr = ImageDraw.Draw(img)
            for j, q in enumerate(sel):
                f = Image.open(os.path.join(d, 'rc04_%04d.jpg' % q))
                for r, (rot, x0) in enumerate(paineis):
                    rx = float(por_q[q]['x'])   # a câmera segue o robô, mas para nas bordas (x entre 300 e 1620)
                    cx = int(x0 + larg // 2 + rx - min(max(rx, 300.0), 1620.0))
                    c = f.crop((cx - 130, 440, cx + 110, 640))   # pés do robô ~ y 610 no painel
                    if esc != 1:
                        c = c.resize((W, H), Image.LANCZOS)
                    img.paste(c, (110 + j * W, 24 + r * H))
                dr.text((112 + j * W, 4), 'q%d' % q + (' ACERTO' if q in hit else ''), font=_fonte(13), fill='black')
            for r, (rot, _) in enumerate(paineis):
                dr.text((4, 24 + r * H + H // 2 - 8), rot.split(' ')[0] if (r == 0 or paineis is not AUD_PAINEL) else rotulo_lab,
                        font=_fonte(14, True), fill='black')
            img.save(os.path.join(saida, 'folhas', nome + suf + '.png'))
        t0 = pos_video[qs[0]] / 60.0
        idx.append('| %s | %d…%d (%d q) | %.1f s | %s%s | `folhas/%s.png` |' % (n, qs[0], qs[-1], len(qs), t0, ','.join(atk) or '—',
                   (' · try_attack q%s' % ','.join(map(str, hit))) if hit else '', nome))
    open(os.path.join(saida, 'INDICE.md'), 'w').write('\n'.join(idx) + '\n')
    print('ok %s (%d quadros, %d trechos)' % (saida, len(lin), len(tr)))


def medir_rapido(d, pista='C', csv_saida=None):
    """F2.2 · golpe rápido, por golpe do roteiro (relógio do motor): quadro do comando N e do try_attack, contato da
    FACE (menor distância dos pontos da cabeça ao alvo: 0 = encostou, < 0 = entrou), centro da face, penetração no
    congelamento e na recuperação, corpo no alvo, giro do cabo na tela por quadro até o contato, fim da animação × fim
    do golpe no motor e quadro em que cedeu ao controle."""
    lin = linhas(le_texto(d))
    P = pista + '_'
    rows = []
    i = 0
    while i < len(lin):
        x = lin[i]
        if x['atk'] == 'rapido' and abs(float(x['atk_t']) - 1 / 60) < 1e-3:
            N = i
            j = N
            while j < len(lin) and lin[j]['try_attack'] not in ('1', '2'):
                j += 1
            if j >= len(lin):
                break
            T = j
            k = T
            congel = []
            while k + 1 < len(lin) and lin[k + 1]['congelado'] == '1':
                k += 1
                congel.append(k)
            fim_motor = next((m for m in range(T, len(lin)) if lin[m]['atk'] == '' or (m > T and abs(float(lin[m]['atk_t']) - 1 / 60) < 1e-3)), None)
            fim_anim = next((m for m in range(T + 1, len(lin)) if not lin[m][P + 'fase'] or lin[m][P + 'fase'].startswith('preparo')), None)
            cede = next((m for m in range(T + 1, fim_anim or len(lin)) if 'cede' in lin[m][P + 'fase']), None)
            pos = [m for m in range(k + 1, fim_anim or len(lin)) if lin[m][P + 'fase'].startswith('acerto')]
            giro = 0.0
            for m in range(max(N - 1, 0), T):
                da = (float(lin[m + 1][P + 'ang']) - float(lin[m][P + 'ang']) + 180) % 360 - 180
                giro = max(giro, abs(da))
            f = lambda m, c: float(lin[m][P + c])
            alvo = f(T, 'pen_ferr') < 9000
            rows.append({
                'situacao': x['fase_roteiro'], 'N': x['quadro'], 'acerto': 'N+%d' % (T - N), 'motor': 'acerto' if lin[T]['try_attack'] == '1' else 'erro',
                'face_contato_px': '%.2f' % f(T, 'pen_ferr') if alvo else '—', 'centro_face_px': '%.2f' % f(T, 'dist') if alvo else '—',
                'congel_q': len(congel), 'congel_pen_min': '%.2f' % min([f(m, 'pen_ferr') for m in congel] or [f(T, 'pen_ferr')]) if alvo else '—',
                'recup_pen_min': '%.2f' % min([f(m, 'pen_ferr') for m in pos] or [9999]) if alvo and pos else '—',
                'corpo_pen_min': '%.2f' % min(f(m, 'pen_corpo') for m in range(N, (fim_anim or T) + 1)) if alvo else '—',
                'giro_max_q': '%.0f' % giro, 'fim_motor': 'N+%d' % (fim_motor - N) if fim_motor else '—',
                'fim_anim': 'N+%d' % (fim_anim - N) if fim_anim else '—', 'cede': 'N+%d' % (cede - N) if cede else '—'})
            i = T + 1
        else:
            i += 1
    cab = list(rows[0].keys()) if rows else []
    print(' | '.join(cab))
    for r in rows:
        print(' | '.join(str(r[c]) for c in cab))
    if csv_saida:
        with open(csv_saida, 'w', newline='') as fo:
            w = csv.DictWriter(fo, fieldnames=cab, delimiter=';')
            w.writeheader()
            w.writerows(rows)
    return rows


# ── exportação ──────────────────────────────────────────────────────────────────────────────────────────────────────

def lancadores(raiz=RAIZ, zip_nome=None):
    cfg = json.load(open(os.path.join(raiz, 'tools', 'anim_lancadores.json')))
    pasta = os.path.join(raiz, 'out', 'build', 'windows')
    os.makedirs(pasta, exist_ok=True)
    feitos = []
    for L in cfg['lancadores']:
        txt = ['@echo off'] + ['rem ' + x for x in L['comentario']]
        for k, v in L.get('env', {}).items():
            txt.append('set %s=%s' % (k, v))
        txt.append('start "" "%%~dp0Bota-Abaixo.exe" -- %s' % L['args'])
        p = os.path.join(pasta, L['arquivo'])
        open(p, 'w', newline='').write('\r\n'.join(txt) + '\r\n')
        feitos.append(L['arquivo'])
    print('lançadores: ' + ', '.join(feitos))
    if zip_nome:
        exe = os.path.join(pasta, 'Bota-Abaixo.exe')
        if not os.path.exists(exe):
            sys.exit('falta %s (rode tools/exportar.sh)' % exe)
        z = os.path.join(pasta, zip_nome)
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as f:
            f.write(exe, 'Bota-Abaixo.exe')
            for a in feitos:
                f.write(os.path.join(pasta, a), a)
        print('ok %s (%.1f MB)' % (z, os.path.getsize(z) / 1e6))


def binario(a, c, roteiro, raiz=RAIZ):
    """Mesma rodada no editor e no binário Linux exportado; compara a telemetria byte a byte. Diz o que FOI executado."""
    exe = os.path.join(raiz, 'out', 'build', 'linux', 'Bota-Abaixo.x86_64')
    if not os.path.exists(exe):
        sys.exit('falta %s (rode tools/exportar.sh)' % exe)
    tmp = tempfile.mkdtemp(prefix='anim_bin_')
    t_ed = rodar(a, c, roteiro, os.path.join(tmp, 'editor'), raiz=raiz)
    t_bin = rodar(a, c, roteiro, os.path.join(tmp, 'binario'), binario=exe, raiz=raiz)
    ved = subprocess.run([godot(), '--version'], capture_output=True, text=True).stdout.strip()
    a_, b_ = open(t_ed, 'rb').read(), open(t_bin, 'rb').read()
    print('executado: editor Godot %s e binário %s em %s %s (%s)' % (ved, os.path.relpath(exe, raiz), platform.system(),
                                                                     platform.machine(), platform.platform()))
    print('NÃO executado: o .exe do Windows (equivalência só inferida: mesma exportação e mesmo .pck)')
    print('telemetria editor × binário: %s (%d bytes, sha %s × %s)' % ('IDÊNTICA' if a_ == b_ else 'DIFERENTE', len(a_),
                                                                         sha(a_)[:12], sha(b_)[:12]))
    return a_ == b_


# ── linha de comando ────────────────────────────────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument('--personagem', default='marretao', choices=sorted(PERSONAGENS))
    ap.add_argument('--acao', default='pesado', choices=sorted(ACOES))
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('rodar')
    p.add_argument('--a', default='A')
    p.add_argument('--c', default='C3.1')
    p.add_argument('--roteiro', default='f15')
    p.add_argument('--saida', required=True)
    p.add_argument('--quadros', action='store_true')
    p.add_argument('--layout', default='ac')
    p.add_argument('--vfx', action='store_true')
    p.add_argument('--so', default='')
    p = sub.add_parser('medir')
    p.add_argument('dir')
    p.add_argument('--pista', default='C')
    p = sub.add_parser('comparar')
    p.add_argument('specs', nargs='+')
    p.add_argument('--csv')
    p = sub.add_parser('regressao')
    p.add_argument('--raiz', default=RAIZ)
    p.add_argument('--atualizar', action='store_true')
    p.add_argument('--tel', help='pasta com os CSV já gravados pela bateria (ANIM_TEL_DIR)')
    for nome in ('folhas', 'revisao'):
        p = sub.add_parser(nome)
        p.add_argument('specs', nargs='+')
        p.add_argument('--sit', required=True)
        p.add_argument('--saida', required=True)
        p.add_argument('--escala', type=float, default=0.5)
        p.add_argument('--zoom', action='store_true')
        p.add_argument('--jogo')
        p.add_argument('--foco', default='peso, contato, silhueta depois do contato, mãos/cotovelos, pés, saída.')
    p = sub.add_parser('videos')
    p.add_argument('specs', nargs='*')
    p.add_argument('--saida', required=True)
    p.add_argument('--lento', action='store_true')
    p.add_argument('--jogo')
    p = sub.add_parser('auditoria')
    p.add_argument('dir')
    p.add_argument('--saida', required=True)
    p.add_argument('--lab', default='C3.1')
    p.add_argument('--paineis', default='', help='F2.2: "OFICIAL:0,C3.1:640,R1:1280" (layout tres)')
    p.add_argument('--larg', type=int, default=960)
    p.add_argument('--lento', type=int, default=1)
    p.add_argument('--recorte', default='', help='x0,x1: só essa faixa da tela no vídeo')
    p.add_argument('--todos', action='store_true', help='trechos de qualquer roteiro (não só A/B/C)')
    p.add_argument('--legenda')
    p.add_argument('--video', default='marretao_auditoria_60fps.mp4')
    p.add_argument('--sem-folhas', action='store_true')
    p = sub.add_parser('rapido', help='F2.2: critérios do golpe rápido por situação (contato, congelamento, recuperação)')
    p.add_argument('dir')
    p.add_argument('--pista', default='C')
    p.add_argument('--csv')
    p = sub.add_parser('lancadores')
    p.add_argument('--zip')
    p = sub.add_parser('binario')
    p.add_argument('--a', default='C3')
    p.add_argument('--c', default='C3.1')
    p.add_argument('--roteiro', default='f15')
    g = ap.parse_args()
    if g.cmd == 'rodar':
        rodar(versao(g.a, g.personagem), versao(g.c, g.personagem), g.roteiro, g.saida, g.quadros, g.layout, g.vfx, g.so, quieto=False)
    elif g.cmd == 'medir':
        lin_ = medidas(le_texto(g.dir), g.pista)
        for s, m in lin_.items():
            print('%-16s %s' % (s, ' · '.join('%s %s' % kv for kv in m.items())))
    elif g.cmd == 'comparar':
        comparar(g.specs, g.csv)
    elif g.cmd == 'regressao':
        sys.exit(0 if regressao(os.path.abspath(g.raiz), g.atualizar, g.tel) else 1)
    elif g.cmd == 'folhas':
        for f in folhas(g.specs, [s.strip() for s in g.sit.split(',')], g.saida, g.escala, g.zoom):
            print('ok', f)
    elif g.cmd == 'revisao':
        revisao(g.specs, [s.strip() for s in g.sit.split(',')], g.saida, g.jogo, g.foco)
    elif g.cmd == 'videos':
        if g.jogo:
            video_jogo(g.jogo, g.saida)
        else:
            videos(g.specs, g.saida, g.lento)
    elif g.cmd == 'auditoria':
        pn = tuple((a.split(':')[0], int(a.split(':')[1])) for a in g.paineis.split(',')) if g.paineis else AUD_PAINEL
        auditoria(g.dir, g.saida, g.lab, paineis=pn, larg=g.larg, nome_video=g.video, lento=g.lento,
                  recorte=tuple(int(v) for v in g.recorte.split(',')) if g.recorte else None, todos=g.todos, legenda=g.legenda,
                  folhas=not g.sem_folhas)
    elif g.cmd == 'rapido':
        medir_rapido(g.dir, g.pista, g.csv)
    elif g.cmd == 'lancadores':
        lancadores(zip_nome=g.zip)
    elif g.cmd == 'binario':
        sys.exit(0 if binario(versao(g.a, g.personagem), versao(g.c, g.personagem), g.roteiro) else 1)


if __name__ == '__main__':
    main()
