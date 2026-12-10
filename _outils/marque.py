"""LA SOURCE DU LOGO. Le T à empattements, sa feuille, et le mot TELAVENTIS.

Tout ce qui montre le logo (favicons, icônes, images de partage, kit de marque,
carte de visite, police du mot sur le site) est dessiné à partir des tracés de ce
fichier, par `identite.py` et `carte.py`. On ne retouche jamais une image à la
main : on change un tracé ici et on relance.

Les tracés ont été relevés le 10 décembre 2026 sur les images du nouveau logo
(`_outils/sources/logo-2026-12/`), puis redessinés proprement : sans fond, sans
grain, nets à toutes les tailles.

Le mot : une linéale géométrique, famille de dessin de Montserrat / Gotham, très
espacée. Les huit lettres (T E L A V N I S) sont redessinées ici : aucune police
extérieure, aucune licence, aucun téléchargement.

Dépendances : Pillow (rendu), fontTools + brotli (police du mot).
"""
import math
from PIL import Image, ImageChops, ImageDraw

# ---- couleurs relevées sur le logo --------------------------------------------
NUIT = '#13242E'        # bleu nuit du fond
IVOIRE = '#EAE3D9'      # le T et le mot sur fond nuit
OR = '#C2A87C'          # la feuille sur fond nuit
OR_SOMBRE = '#A88B5E'   # la feuille sur fond clair (même or, plus soutenu)
BLANC = '#FFFFFF'


# ---- géométrie : un contour = [('M',p), ('L',p), ('C',c1,c2,p), …], fermé ------
def _poly(*pts):
    return [('M', pts[0])] + [('L', p) for p in pts[1:]]


# le T et la feuille, en coordonnées du relevé (y vers le bas). Le fût est une
# seule droite de chaque côté, le pied est exactement symétrique.
_AXE = 85.325                                  # milieu du fût
_FG, _FD = _AXE - 8.025, _AXE + 8.025          # flancs du fût
_PG, _PD = _AXE - 14.8, _AXE + 14.8            # extrémités des empattements du pied
_T = [
    ('M', (31.85, 27.25)),
    ('L', (102.2, 27.25)),
    ('L', (102.2, 28.35)),
    ('C', (97.0, 29.5), (_FD, 31.4), (_FD, 37.0)),
    ('L', (_FD, 106.0)),
    ('C', (_FD, 110.4), (_FD + 2.55, 111.9), (_PD, 113.05)),
    ('L', (_PD, 114.15)),
    ('L', (_PG, 114.15)),
    ('L', (_PG, 113.05)),
    ('C', (_FG - 2.55, 111.9), (_FG, 110.4), (_FG, 106.0)),
    ('L', (_FG, 30.9)),
    ('L', (55.0, 30.9)),
    ('C', (42.0, 30.9), (34.6, 37.8), (33.15, 49.6)),
    ('L', (31.85, 49.6)),
]
# la feuille : courbes à courbure continue, sa pointe à la hauteur du T
_FEUILLE = [
    ('M', (96.2, 74.9)),
    ('C', (99.1, 67.62), (106.38, 49.55), (119.31, 38.87)),
    ('C', (127.25, 32.31), (139.65, 26.58), (153.9, 27.25)),
    ('C', (120.27, 60.31), (115.1, 47.14), (96.2, 74.9)),
]
_X0, _Y0 = 31.85, 27.25
CAP = 700.0                                   # hauteur du T (et des capitales du mot)
_K = CAP / (114.15 - _Y0)


def _map(contour, fn):
    return [(seg[0],) + tuple(fn(p) for p in seg[1:]) for seg in contour]


T_MARQUE = _map(_T, lambda p: ((p[0] - _X0) * _K, (p[1] - _Y0) * _K))
FEUILLE = _map(_FEUILLE, lambda p: ((p[0] - _X0) * _K, (p[1] - _Y0) * _K))
LARGEUR_MARQUE = (153.9 - _X0) * _K           # T + feuille
AXE_FUT = (_AXE - _X0) * _K                  # milieu du fût du T

# les lettres du mot : y vers le HAUT, ligne de base 0, capitales 700
_S = [
    ('M', (550, 633)),
    ('C', (488, 682), (404, 709), (300, 709)),
    ('C', (141, 709), (30, 628), (30, 520)),
    ('C', (30, 420), (98, 370), (245, 336)),
    ('L', (322, 318)),
    ('C', (430, 292), (477, 258), (477, 191)),
    ('C', (477, 119), (405, 73), (303, 73)),
    ('C', (212, 73), (128, 106), (63, 165)),
    ('L', (0, 101)),
    ('C', (77, 31), (187, -10), (301, -10)),
    ('C', (464, -10), (573, 74), (573, 193)),
    ('C', (573, 296), (505, 349), (355, 383)),
    ('L', (278, 401)),
    ('C', (171, 427), (126, 459), (126, 523)),
    ('C', (126, 590), (195, 628), (296, 628)),
    ('C', (376, 628), (443, 606), (500, 562)),
]
# nom : (contours, approche gauche, approche droite, largeur du dessin)
LETTRES = {
    'T': ([_poly((0, 616), (0, 700), (604, 700), (604, 616), (349, 616), (349, 0), (255, 0), (255, 616))], 20, 20, 604),
    'E': ([_poly((0, 0), (0, 700), (515, 700), (515, 616), (94, 616), (94, 391), (466, 391), (466, 307),
                 (94, 307), (94, 84), (530, 84), (530, 0))], 80, 40, 530),
    'L': ([_poly((0, 0), (0, 700), (94, 700), (94, 84), (500, 84), (500, 0))], 80, 20, 500),
    'A': ([_poly((0, 0), (324, 700), (424, 700), (748, 0), (648, 0), (566.5, 176), (181.5, 176), (100, 0)),
           _poly((220.4, 260), (527.6, 260), (374, 592))], 5, 5, 748),
    'V': ([_poly((0, 700), (101, 700), (356.5, 122), (612, 700), (713, 700), (406, 0), (307, 0))], 5, 5, 713),
    'N': ([_poly((0, 0), (0, 700), (86, 700), (542, 163), (542, 700), (636, 700), (636, 0), (550, 0),
                 (94, 537), (94, 0))], 80, 80, 636),
    'I': ([_poly((0, 0), (0, 700), (94, 700), (94, 0))], 80, 80, 94),
    'S': ([_S], 40, 40, 573),
}
TROUS = {('A', 1)}                            # contours qui sont des contre-formes
MOT = 'TELAVENTIS'
ESPACEMENT_LOGO = 462                         # interlettrage du logo, en unités


# ---- outils géométriques --------------------------------------------------------
def aplatir(contour, n=28):
    pts, cur = [], None
    for seg in contour:
        if seg[0] in 'ML':
            cur = seg[1]
            pts.append(cur)
        else:
            a, (b, c, d) = cur, seg[1:]
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                pts.append(tuple(u ** 3 * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t ** 3 * d[k] for k in (0, 1)))
            cur = d
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > 1e-6:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) < 1e-6:
        out.pop()
    return out


def aire(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def engraisser(contour, delta, trou=False):
    """décale le contour de `delta` vers l'extérieur de la forme (graisse plus
    forte) EN GARDANT DES COURBES : chaque courbe reste une courbe (décalage du
    polygone de contrôle). Sert aux très petites tailles et au mot du site."""
    if not delta:
        return contour
    sens = 1 if aire(aplatir(contour)) > 0 else -1
    if trou:
        sens = -sens
    segs, cur = [], contour[0][1]
    for seg in contour[1:]:
        segs.append([cur] + list(seg[1:]))
        cur = seg[-1]
    if math.dist(cur, contour[0][1]) > 1e-6:
        segs.append([cur, contour[0][1]])

    def droites(pts):
        """les côtés non nuls du polygone de contrôle, décalés : (i, point, direction)"""
        out = []
        for i in range(len(pts) - 1):
            dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            long = math.hypot(dx, dy)
            if long > 1e-6:
                u = (dx / long, dy / long)
                n = (sens * u[1], -sens * u[0])
                out.append((i, (pts[i][0] + n[0] * delta, pts[i][1] + n[1] * delta), u, n))
        return out

    def croisement(p, u, q, v):
        det = u[0] * v[1] - u[1] * v[0]
        if abs(det) < 0.04:
            return None
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / det
        return (p[0] + u[0] * t, p[1] + u[1] * t)

    decales = []
    for pts in segs:
        ls = droites(pts)
        neuf = []
        for k, pt in enumerate(pts):
            avant = [l for l in ls if l[0] < k]
            apres = [l for l in ls if l[0] >= k]
            n = (apres[0] if apres else avant[-1])[3] if not avant else avant[-1][3]
            q = (pt[0] + n[0] * delta, pt[1] + n[1] * delta)
            if avant and apres:
                x = croisement(avant[-1][1], avant[-1][2], apres[0][1], apres[0][2])
                if x and math.dist(x, pt) < 3 * abs(delta):
                    q = x
            neuf.append(q)
        decales.append((neuf, droites(pts)))

    # raccords entre segments : onglet, limité aux becs très aigus
    raccords = []
    for i, (neuf, ls) in enumerate(decales):
        suiv, ls2 = decales[(i + 1) % len(decales)]
        fin, deb = neuf[-1], suiv[0]
        x = croisement(ls[-1][1], ls[-1][2], ls2[0][1], ls2[0][2])
        if x and math.dist(x, segs[i][-1]) < 3 * abs(delta):
            neuf[-1] = x
            suiv[0] = x
            raccords.append(None)
        elif math.dist(fin, deb) < abs(delta) * 0.35:
            m = ((fin[0] + deb[0]) / 2, (fin[1] + deb[1]) / 2)
            neuf[-1] = m
            suiv[0] = m
            raccords.append(None)
        else:
            raccords.append(deb)
    out = [('M', decales[0][0][0])]
    for i, (neuf, _) in enumerate(decales):
        out.append(('L', neuf[1]) if len(neuf) == 2 else ('C',) + tuple(neuf[1:]))
        if raccords[i] is not None:
            out.append(('L', raccords[i]))
    return out


def lettre(nom, graisse=0):
    """contours (y vers le haut) d'une lettre ; graisse = décalage en unités.
    La hauteur de capitale reste 700."""
    contours, g, d, large = LETTRES[nom]
    if not graisse:
        return contours, g, d, large
    out = []
    ky = CAP / (CAP + 2 * graisse)
    for i, c in enumerate(contours):
        e = engraisser(c, graisse, (nom, i) in TROUS)
        out.append(_map(e, lambda p: (p[0] + graisse, (p[1] + graisse) * ky)))
    return out, g, d, large + 2 * graisse


def mot(espacement=ESPACEMENT_LOGO, graisse=0, texte=MOT):
    """(contours en y vers le bas, largeur) du mot, capitales hautes de 700."""
    x, contours = 0.0, []
    for i, car in enumerate(texte):
        cs, g, d, large = lettre(car, graisse)
        if i:
            x += espacement + g
        for c in cs:
            contours.append(_map(c, lambda p, x=x: (p[0] + x, CAP - p[1])))
        x += large + (d if i < len(texte) - 1 else 0)
    return contours, x


# ---- compositions ---------------------------------------------------------------
# une composition = (largeur, hauteur, [(rôle, [contours])]) ; rôle : 'encre' | 'or'
def placer(contours, ech, dx, dy):
    return [_map(c, lambda p: (p[0] * ech + dx, p[1] * ech + dy)) for c in contours]


def compo_T(graisse=0):
    t = engraisser(T_MARQUE, graisse)
    # engraissée (très petites tailles), la feuille s'écarte du fût pour ne pas le toucher
    f = placer([engraisser(FEUILLE, graisse)], 1, graisse * 1.3, 0)[0]
    # le cadre suit les contours réels : engraissés, ils débordent et la feuille serait rognée
    pts = [p for c in (t, f) for p in aplatir(c)]
    x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
    w, h = max(p[0] for p in pts) - x0, max(p[1] for p in pts) - y0
    t, f = placer([t, f], 1, -x0, -y0)
    return (w, h, [('encre', [t]), ('or', [f])])


def compo_mot():
    cs, large = mot()
    return (large, CAP, [('encre', cs)])


def compo_logo():
    """le logo complet : le T au-dessus du mot (proportions du relevé)."""
    cs, large = mot()
    ech = 0.3823                              # capitales du mot / hauteur du T
    lm = large * ech
    x = lm / 2 + 23 - AXE_FUT                 # le fût tombe au milieu du mot
    y_mot = CAP + 215.6
    return (lm, y_mot + CAP * ech,
            [('encre', placer([T_MARQUE], 1, x, 0) + placer(cs, ech, 0, y_mot)),
             ('or', placer([FEUILLE], 1, x, 0))])


def compo_horizontal():
    """T à gauche, mot à droite : signature de mail, bandeaux, en-têtes."""
    cs, large = mot()
    ech = 0.40
    gap = 300
    x_mot = LARGEUR_MARQUE + gap
    return (x_mot + large * ech, CAP,
            [('encre', [T_MARQUE] + placer(cs, ech, x_mot, (CAP - CAP * ech) / 2)),
             ('or', [FEUILLE])])


# ---- SVG ------------------------------------------------------------------------
def _n(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def chemin(contours):
    d = []
    for c in contours:
        for seg in c:
            d.append(seg[0] + ' '.join(f'{_n(p[0])} {_n(p[1])}' for p in seg[1:]))
        d.append('Z')
    return ''.join(d)


def svg(compo, encre=NUIT, or_=OR_SOMBRE, marge=0.0, fond=None, titre='Telaventis'):
    """SVG autonome. `marge` en fraction de la hauteur."""
    w, h, couches = compo
    m = h * marge
    vb = f'{_n(-m)} {_n(-m)} {_n(w + 2 * m)} {_n(h + 2 * m)}'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{titre}">']
    if fond:
        out.append(f'<rect x="{_n(-m)}" y="{_n(-m)}" width="{_n(w + 2 * m)}" height="{_n(h + 2 * m)}" fill="{fond}"/>')
    for role, cs in couches:
        out.append(f'<path fill="{encre if role == "encre" else or_}" fill-rule="evenodd" d="{chemin(cs)}"/>')
    out.append('</svg>')
    return ''.join(out) + '\n'


# ---- rendu pixel ------------------------------------------------------------------
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def rendre(compo, taille, boite=None, encre=NUIT, or_=OR_SOMBRE, fond=None, sur=4):
    """image RGBA `taille` (W, H). La composition est contenue et centrée dans
    `boite` (x, y, w, h en pixels ; par défaut toute l'image)."""
    W, H = taille
    cw, ch, couches = compo
    bx, by, bw, bh = boite or (0, 0, W, H)
    k = min(bw / cw, bh / ch)
    ox, oy = bx + (bw - cw * k) / 2, by + (bh - ch * k) / 2
    out = Image.new('RGBA', (W * sur, H * sur), rgb(fond) + (255,) if fond else (0, 0, 0, 0))
    for role, cs in couches:
        masque = Image.new('1', out.size, 0)
        for c in cs:                          # pair-impair : les contre-formes se creusent
            seul = Image.new('1', out.size, 0)
            ImageDraw.Draw(seul).polygon(
                [((p[0] * k + ox) * sur, (p[1] * k + oy) * sur) for p in aplatir(c, 48)], fill=1)
            masque = ImageChops.logical_xor(masque, seul)
        couleur = rgb(encre if role == 'encre' else or_)
        calque = Image.new('RGBA', out.size, couleur + (0,))
        calque.putalpha(masque.convert('L'))
        out.alpha_composite(calque)
    return out.resize((W, H), Image.LANCZOS)


# ---- la police du mot -------------------------------------------------------------
def police(chemin_sortie, graisse=0, famille='Telaventis Mot', style='Regular', poids=400, saveur='woff2'):
    """une police des seules lettres du nom, tirée des mêmes tracés."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    def tracer(contours, dx, nom):
        stylo = TTGlyphPen(None)
        q = Cu2QuPen(stylo, max_err=0.6)
        for i, c in enumerate(contours):
            trou = (nom, i) in TROUS
            sens_horaire = aire(aplatir(c)) < 0
            inverse = sens_horaire == trou    # TrueType : extérieur horaire, trous inverses
            segs = list(c)
            if inverse:
                segs = _inverser(segs)
            q.moveTo(_xy(segs[0][1], dx))
            for seg in segs[1:]:
                if seg[0] == 'L':
                    q.lineTo(_xy(seg[1], dx))
                else:
                    q.curveTo(*[_xy(p, dx) for p in seg[1:]])
            q.closePath()
        return stylo.glyph()

    ordre = ['.notdef', 'space'] + list(LETTRES)
    glyphes = {'.notdef': TTGlyphPen(None).glyph(), 'space': TTGlyphPen(None).glyph()}
    metriques = {'.notdef': (500, 0), 'space': (300, 0)}
    for nom in LETTRES:
        cs, g, d, large = lettre(nom, graisse)
        glyphes[nom] = tracer(cs, g, nom)
        metriques[nom] = (int(round(g + large + d)), g)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(ordre)
    cmap = {32: 'space', 160: 'space'}
    for nom in LETTRES:
        cmap[ord(nom)] = nom
        cmap[ord(nom.lower())] = nom
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphes)
    for nom in ordre:
        glyphe = fb.font['glyf'][nom]
        metriques[nom] = (metriques[nom][0], getattr(glyphe, 'xMin', 0))
    fb.setupHorizontalMetrics(metriques)
    # mêmes métriques verticales qu'Archivo : changer de police ne déplace rien
    fb.setupHorizontalHeader(ascent=878, descent=-210)
    fb.setupNameTable({'familyName': famille, 'styleName': style, 'copyright': 'Telaventis'})
    fb.setupOS2(sTypoAscender=878, sTypoDescender=-210, sTypoLineGap=0, usWinAscent=1100, usWinDescent=410,
                sCapHeight=700, sxHeight=700, usWeightClass=poids)
    fb.setupPost()
    fb.font['head'].created = fb.font['head'].modified = 3850000000   # sortie reproductible
    fb.font.recalcTimestamp = False
    fb.font.flavor = saveur
    fb.font.save(chemin_sortie)


def _xy(p, dx):
    return (round(p[0] + dx, 2), round(p[1], 2))


def _inverser(contour):
    """le même contour parcouru dans l'autre sens"""
    pts = [contour[0][1]] + [s[-1] for s in contour[1:]]
    out = [('M', pts[-1])]
    for i in range(len(contour) - 1, 0, -1):
        seg, depart = contour[i], pts[i - 1]
        out.append(('L', depart) if seg[0] == 'L' else ('C', seg[2], seg[1], depart))
    return out
