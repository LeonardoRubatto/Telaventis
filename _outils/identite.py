"""Regénère toute l'identité visuelle à partir des tracés de `marque.py`.

    python _outils/identite.py

Rien n'est retouché à la main. Le script écrit :

LE SITE
  assets/share/telaventis-og.jpg       1200 × 630  aperçu de lien (Open Graph, Twitter)
  assets/share/telaventis-1x1.jpg      1200 × 1200 vignette Google (JSON-LD "image")
  assets/share/telaventis-4x3.jpg      1200 × 900
  assets/share/telaventis-16x9.jpg     1200 × 675
  assets/share/telaventis-logo.png     le logo complet, fond transparent (JSON-LD "logo")
  assets/og.png                        ancienne adresse de partage, encore citée ailleurs
  assets/favicon.svg                   le T noir et or, vectoriel, sans fond
  assets/favicon-16/32/48/96/192.png, favicon.ico   le T noir et or, sans fond, cerné d'ivoire
  assets/apple-touch-icon.png          180 × 180, noir et or sur blanc
  assets/icons/icon-192, -512, -512-maskable
  assets/mask-icon.svg                 silhouette une couleur (onglet épinglé Safari)
  assets/fonts/telaventis-mot.woff2    la police du mot TELAVENTIS
  /favicon.ico et /apple-touch-icon.png à la racine

LE KIT (_outils/kit-marque/, non servi par le site)
  svg/ et png/   logo complet, T seul, horizontal, mot — quatre coloris, fonds transparents
  fonds/         le fond bleu nuit seul en PNG, et le logo posé dessus (jamais sur crème)
  reseaux/       photo de profil, bannière LinkedIn, logo de signature, BIMI
  police/        la police du mot (TTF) pour l'écrire dans un document

Il pose aussi, dans les pages et le manifeste, un ?v= tiré du contenu de chaque
fichier : les fichiers de assets/ sont gardés un an en cache par les visiteurs,
et l'adresse ne change que si l'image change.

Revenir à un ancien jeu d'icônes (gardé dans _retour-arriere/sources-anciennes/anciennes-icones) :

    python _outils/identite.py --restaurer _retour-arriere/sources-anciennes/anciennes-icones

Dépendances : Pillow, NumPy, fontTools, brotli.
"""
import glob
import hashlib
import os
import re
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marque as M  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda *p: os.path.join(ROOT, 'assets', *p)
K = lambda *p: os.path.join(ROOT, '_outils', 'kit-marque', *p)

# graisse du mot sur le site : un cran plus soutenu que le logo, pour que la
# coupe diagonale et le ciel restent visibles dans les lettres
GRAISSE_SITE = 17
NOIR = '#111111'   # le T du favicon

COLORIS = {   # nom : (encre, or)
    'sur-clair': (M.NUIT, M.OR_SOMBRE),
    'sur-nuit': (M.IVOIRE, M.OR),
    'noir': ('#000000', '#000000'),
    'blanc': ('#FFFFFF', '#FFFFFF'),
}


def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    open(chemin, 'w', encoding='utf-8', newline='\n').write(texte)


def sauver(im, chemin, **kw):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    im.save(chemin, **kw)


def centre(W, H, compo, largeur=None, hauteur=None, decale=0.0, **kw):
    """composition centrée, bornée en largeur et/ou hauteur (fractions de l'image)"""
    bw = W * (largeur or 1.0)
    bh = H * (hauteur or 1.0)
    return M.rendre(compo, (W, H), boite=((W - bw) / 2, (H - bh) / 2 + H * decale, bw, bh), **kw)


def lisere(cote, compo, ep):
    """le T noir et or sans fond, cerné d'un liseré ivoire de `ep` px : invisible sur un
    onglet clair, il garde le T lisible sur un onglet sombre (PNG et ICO ignorent le thème)."""
    s = 8 if cote <= 48 else 4 if cote <= 96 else 2   # le filtre d'épaississement est lent en grand
    t = centre(cote * s, cote * s, compo, 1 - 2 * ep / cote, 1 - 2 * ep / cote,
               encre=NOIR, or_=M.OR_SOMBRE, sur=2)
    masque = t.getchannel('A').filter(ImageFilter.MaxFilter(2 * round(ep * s) + 1))
    fond = Image.new('RGBA', t.size, M.rgb(M.IVOIRE) + (0,))
    fond.putalpha(masque)
    fond.alpha_composite(t)
    return fond.resize((cote, cote), Image.LANCZOS)


def pastille(cote, compo, part, rayon=0.22, **kw):
    """le T sur un carré nuit aux coins arrondis"""
    s = 8
    fond = Image.new('RGBA', (cote * s, cote * s), (0, 0, 0, 0))
    ImageDraw.Draw(fond).rounded_rectangle((0, 0, cote * s - 1, cote * s - 1), radius=int(cote * s * rayon),
                                          fill=M.rgb(M.NUIT) + (255,))
    fond = fond.resize((cote, cote), Image.LANCZOS)
    fond.alpha_composite(centre(cote, cote, compo, part, part, encre=M.IVOIRE, or_=M.OR, sur=8 if cote < 100 else 4))
    return fond


def matiere(W, H, couleur, force=1.0, graine=7):
    """le fond seul : l'aplat du logo avec un grain discret"""
    rng = np.random.default_rng(graine)
    fin = rng.normal(0, 1.7, (H, W))
    def nappe(pas, amp):
        petit = rng.normal(0, 1, (H // pas + 2, W // pas + 2)).astype('float32')
        return np.asarray(Image.fromarray(petit, 'F').resize((W, H), Image.BICUBIC)) * amp
    grain = (fin + nappe(3, 1.3) + nappe(60, 1.0) + nappe(320, 1.1)) * force
    base = np.array(M.rgb(couleur), float)
    return Image.fromarray(np.clip(base + grain[..., None], 0, 255).round().astype('uint8'), 'RGB')


def site():
    logo, T = M.compo_logo(), M.compo_T()
    nuit = dict(encre=M.IVOIRE, or_=M.OR, fond=M.NUIT)

    # images de partage : le logo complet sur nuit
    for nom, (W, H), large in (('telaventis-og', (1200, 630), .66), ('telaventis-1x1', (1200, 1200), .76),
                               ('telaventis-4x3', (1200, 900), .70), ('telaventis-16x9', (1200, 675), .66)):
        im = centre(W, H, logo, largeur=large, hauteur=.62, **nuit).convert('RGB')
        sauver(im, A('share', nom + '.jpg'), quality=92, optimize=True, progressive=True, subsampling=0)
        if nom == 'telaventis-og':
            sauver(im, A('og.png'), optimize=True)
    w, h, _ = logo
    sauver(M.rendre(logo, (900, round(900 * h / w))), A('share', 'telaventis-logo.png'), optimize=True)

    # favicon : T noir et feuille or, SANS fond ni pastille (demande de Leonardo).
    # Seul le SVG éclaircit le T sur un onglet sombre, où le noir disparaîtrait.
    w, h, couches = M.compo_T(14)
    cote = max(w, h) * 1.04
    dx, dy = (cote - w) / 2, (cote - h) / 2
    ecrire(A('favicon.svg'),
           f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cote:.1f} {cote:.1f}">'
           f'<style>.e{{fill:{NOIR}}}.o{{fill:{M.OR_SOMBRE}}}'
           f'@media (prefers-color-scheme:dark){{.e{{fill:{M.IVOIRE}}}.o{{fill:{M.OR}}}}}</style>'
           + ''.join(f'<path class="{"e" if role == "encre" else "o"}" d="{M.chemin(M.placer(cs, 1, dx, dy))}"/>'
                     for role, cs in couches)
           + '</svg>\n')

    # petites tailles : traits engraissés pour que la barre du T ne disparaisse pas,
    # et liseré ivoire pour les onglets sombres (Edge, Chrome, Safari servent aussi ces PNG)
    fav = {s: lisere(s, M.compo_T(g), ep) for s, g, ep in ((16, 26, 1), (32, 14, 1.6), (48, 7, 2), (96, 3, 3), (192, 0, 5))}
    for s, im in fav.items():
        sauver(im, A(f'favicon-{s}x{s}.png'), optimize=True)
    fav[48].save(A('favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)], append_images=[fav[16], fav[32]])

    # icônes d'application : noir et or sur blanc plein (iOS noircit la transparence)
    clair = dict(encre=NOIR, or_=M.OR_SOMBRE, fond=M.BLANC)
    for cote_px, part, chemin in ((180, .66, A('apple-touch-icon.png')), (192, .68, A('icons', 'icon-192.png')),
                                  (512, .68, A('icons', 'icon-512.png')),
                                  # masquable : tout le motif dans le cercle sûr (80 % du côté)
                                  (512, .54, A('icons', 'icon-512-maskable.png'))):
        sauver(centre(cote_px, cote_px, T, part, part, **clair).convert('RGB'), chemin, optimize=True)

    cote = M.LARGEUR_MARQUE * 1.06
    dx, dy = (cote - M.LARGEUR_MARQUE) / 2, (cote - M.CAP) / 2
    ecrire(A('mask-icon.svg'),
           f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cote:.1f} {cote:.1f}">'
           f'<path fill="#000" transform="translate({dx:.1f} {dy:.1f})" '
           f'd="{M.chemin([M.engraisser(M.T_MARQUE, 8), M.FEUILLE])}"/></svg>\n')

    M.police(A('fonts', 'telaventis-mot.woff2'), graisse=GRAISSE_SITE, poids=600, style='SemiBold')
    for n in ('favicon.ico', 'apple-touch-icon.png'):
        shutil.copyfile(A(n), os.path.join(ROOT, n))


def kit():
    compos = {'logo-complet': (M.compo_logo(), 3000), 'T-seul': (M.compo_T(), 2000),
              'logo-horizontal': (M.compo_horizontal(), 3000), 'mot': (M.compo_mot(), 3000)}
    for nom, (compo, large) in compos.items():
        w, h, _ = compo
        marge = h * .08
        W = large
        H = round(W * (h + 2 * marge) / (w + 2 * marge))
        for coloris, (encre, or_) in COLORIS.items():
            ecrire(K('svg', f'{nom}-{coloris}.svg'), M.svg(compo, encre, or_, marge=.08))
            k = W / (w + 2 * marge)
            sauver(M.rendre(compo, (W, H), boite=(marge * k, marge * k, w * k, h * k), encre=encre, or_=or_, sur=3),
                   K('png', f'{nom}-{coloris}.png'), optimize=True)

    # le fond, seul puis avec le logo : toujours le bleu nuit, jamais de crème
    fond = matiere(2400, 1600, M.NUIT)
    sauver(fond, K('fonds', 'fond-nuit.png'), optimize=True)
    pose = fond.convert('RGBA')
    pose.alpha_composite(centre(2400, 1600, M.compo_logo(), .62, .5, encre=M.IVOIRE, or_=M.OR))
    sauver(pose.convert('RGB'), K('fonds', 'logo-complet-sur-fond-nuit.png'), optimize=True)

    # réseaux et messagerie
    nuit = dict(encre=M.IVOIRE, or_=M.OR, fond=M.NUIT)
    sauver(centre(1024, 1024, M.compo_T(), .60, .60, **nuit).convert('RGB'), K('reseaux', 'photo-profil.png'), optimize=True)
    sauver(centre(2256, 382, M.compo_horizontal(), .54, .46, **nuit).convert('RGB'),
           K('reseaux', 'banniere-linkedin-2256x382.png'), optimize=True)
    sauver(centre(1584, 396, M.compo_horizontal(), .60, .40, **nuit).convert('RGB'),
           K('reseaux', 'banniere-profil-linkedin-1584x396.png'), optimize=True)
    # à poser à la main : noir et or. Signature de mail sans fond (mêmes dimensions que
    # l'ancienne, 192 × 189, affichée à 30 px) ; fiche Google et avatar sur blanc plein.
    sauver(centre(192, 189, M.compo_T(4), .98, .98, encre=NOIR, or_=M.OR_SOMBRE),
           K('reseaux', 'logo-signature.png'), optimize=True)
    sauver(centre(1024, 1024, M.compo_T(), .66, .66, encre=NOIR, or_=M.OR_SOMBRE, fond=M.BLANC).convert('RGB'),
           K('reseaux', 'logo-fiche-google.png'), optimize=True)
    # BIMI (SVG Tiny PS : carré, titre, fond plein, aucune référence externe)
    cote = 1000.0
    k = .60 * cote / M.LARGEUR_MARQUE
    dx, dy = (cote - M.LARGEUR_MARQUE * k) / 2, (cote - M.CAP * k) / 2
    ecrire(K('reseaux', 'bimi.svg'),
           '<?xml version="1.0" encoding="UTF-8"?>\n'
           '<svg version="1.2" baseProfile="tiny-ps" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">\n'
           '<title>Telaventis</title>\n'
           f'<rect width="1000" height="1000" fill="{M.NUIT}"/>\n'
           f'<path fill="{M.IVOIRE}" d="{M.chemin(M.placer([M.T_MARQUE], k, dx, dy))}"/>\n'
           f'<path fill="{M.OR}" d="{M.chemin(M.placer([M.FEUILLE], k, dx, dy))}"/>\n'
           '</svg>\n')

    os.makedirs(K('police'), exist_ok=True)
    M.police(K('police', 'TelaventisMot-Regular.ttf'), saveur=None)


VERSIONNES = re.compile(r'(assets/((?:favicon\.svg|favicon-\d+x\d+\.png|apple-touch-icon\.png|mask-icon\.svg|og\.png'
                        r'|share/[\w-]+\.(?:jpg|png)|icons/[\w-]+\.png)))(?:\?v=[0-9a-f]+)?(?=["\s])')


def versionner():
    """pose ?v=<empreinte du fichier> derrière chaque adresse d'une image d'identité"""
    def marque_de(m):
        empreinte = hashlib.sha1(open(A(*m.group(2).split('/')), 'rb').read()).hexdigest()[:8]
        return f'{m.group(1)}?v={empreinte}'
    pages = [p for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)
             if '_outils' not in p and 'node_modules' not in p]
    n = 0
    for p in pages + [os.path.join(ROOT, 'site.webmanifest')]:
        s = open(p, encoding='utf-8', newline='').read()
        s2 = VERSIONNES.sub(marque_de, s)
        if s2 != s:
            open(p, 'w', encoding='utf-8', newline='').write(s2)
            n += 1
    print(f'adresses versionnées dans {n} fichiers')


ICONES = ['favicon.svg', 'favicon-16x16.png', 'favicon-32x32.png', 'favicon-48x48.png', 'favicon-96x96.png', 'favicon-192x192.png', 'favicon.ico',
          'apple-touch-icon.png', 'mask-icon.svg', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-512-maskable.png']


def restaurer(dossier):
    """remet en place un jeu d'icônes archivé (ex. _retour-arriere/sources-anciennes/anciennes-icones)"""
    for n in ICONES:
        src = os.path.join(dossier, n)
        if os.path.exists(src):
            shutil.copyfile(src, A(n))
            print('  ✓', n)
        else:
            print("  – absent de l'archive :", n)
    for n in ('favicon.ico', 'apple-touch-icon.png'):
        shutil.copyfile(A(n), os.path.join(ROOT, n))
    print('icônes restaurées — monter les ?v= des favicons dans les pages')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) > 1 and sys.argv[1] == '--restaurer':
        restaurer(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, '_retour-arriere', 'sources-anciennes', 'anciennes-icones'))
    elif len(sys.argv) > 1:
        sys.exit(__doc__)
    else:
        site()
        kit()
        versionner()
        print('ok — site, icônes, partage, police et kit de marque régénérés')
