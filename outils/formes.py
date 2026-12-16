"""
EscalAgent - formes (sprites vectoriels) des prises et du grimpeur.

!!! Ce script a été réalisé avec l'aide d'une IA générative, il sert à générer les formes vectorielles pour NetLogo. !!!

NetLogo ne sait pas utiliser une image comme forme de tortue : une forme est un
dessin vectoriel (polygones, cercles) dans une boîte de 300 x 300 unités, y vers le bas.
Ce script décrit ces formes de manière lisible, les écrit dans model/escalagent.nlogox
et produit une planche d'aperçu (documentation/formes_apercu.png).

    python outils/formes.py          # met à jour le modèle et l'aperçu

Conventions :
  - MARQUEE = partie qui prend la couleur de la tortue (couleur de la voie pour les prises) ;
  - chaque partie du corps a un contour plus sombre, pour qu'un membre qui passe devant
    le torse ou devant un autre membre reste lisible ;
  - un segment du corps (bras, avant-bras, cuisse, mollet) est dessiné verticalement :
    l'articulation du haut en y = 45, celle du bas en y = 255 (210 unités) ;
    le modèle oriente la tortue le long du segment.
"""

import math
import re
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "model" / "escalagent.nlogox"
APERCU = RACINE / "documentation" / "formes_apercu.png"

MARQUEE = "marquee"

# --- palette (inspirée de la DA : illustration à plat, couleurs douces) -------------
PEAU = (205, 128, 92)
PEAU_OMBRE = (178, 104, 72)
CHEVEUX = (72, 42, 38)
PANTALON = (62, 126, 114)
PANTALON_OMBRE = (48, 104, 94)
BAUDRIER = (86, 54, 50)
SAC_MAGNESIE = (126, 184, 178)
TSHIRT = (247, 170, 150)
MANCHE = (236, 152, 132)
CONTOUR_PEAU = (150, 84, 58)
CONTOUR_TSHIRT = (200, 116, 96)
CONTOUR_PANTALON = (36, 84, 76)
CONTOUR_CHAUSSON = (60, 104, 104)
CONTOUR_CHEVEUX = (45, 26, 24)
CHAUSSON = (122, 184, 180)
SEMELLE = (58, 92, 96)
REFLET = (255, 248, 238)
TROU = (70, 60, 58)
BLANC = (255, 255, 255)
SOMBRE = (40, 40, 45)

HAUT, BAS = 45, 255          # articulations des segments du corps


# --- primitives de dessin ----------------------------------------------------------

def polygone(couleur, points):
    return ("polygone", couleur, [(round(x), round(y)) for x, y in points])


def cercle(couleur, cx, cy, diametre):
    return ("cercle", couleur, round(cx - diametre / 2), round(cy - diametre / 2), round(diametre))


def ellipse(couleur, cx, cy, rx, ry, rotation=0, n=28):
    a = math.radians(rotation)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return polygone(couleur, pts)


def galet(couleur, cx, cy, rx, ry, bosses, rotation=0, n=36):
    """Ellipse déformée : contour organique de prise d'escalade."""
    a = math.radians(rotation)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = 1 + sum(amp * math.sin(k * t + phase) for k, amp, phase in bosses)
        x, y = rx * r * math.cos(t), ry * r * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return polygone(couleur, pts)


def capsule(couleur, y_haut, y_bas, largeur_haut, largeur_bas, cx=150, n=10):
    """Segment de membre : trapèze arrondi aux deux bouts, vertical, centré en cx."""
    rh, rb = largeur_haut / 2, largeur_bas / 2
    pts = []
    for i in range(n + 1):                      # demi-cercle du haut (de droite à gauche)
        t = math.pi * i / n
        pts.append((cx + rh * math.cos(t), y_haut - rh * math.sin(t)))
    for i in range(n + 1):                      # demi-cercle du bas (de gauche à droite)
        t = math.pi + math.pi * i / n
        pts.append((cx + rb * math.cos(t), y_bas - rb * math.sin(t)))
    return polygone(couleur, pts)


def bande(couleur, y1, y2, demi_largeur_1, demi_largeur_2, cx=150):
    """Bande horizontale (manche, ceinture) entre y1 et y2."""
    return polygone(couleur, [(cx - demi_largeur_1, y1), (cx + demi_largeur_1, y1),
                              (cx + demi_largeur_2, y2), (cx - demi_largeur_2, y2)])


def avec_contour(elements, couleur, epaisseur=7):
    """Ajoute sous la forme un contour de la couleur donnée, qui suit toute sa silhouette."""
    morceaux = [Polygon(e[2]) if e[0] == "polygone" else Point(e[2] + e[4] / 2, e[3] + e[4] / 2).buffer(e[4] / 2)
                for e in elements]
    silhouette = unary_union(morceaux).buffer(epaisseur, join_style="round").simplify(1)
    if silhouette.geom_type != "Polygon":                     # morceaux disjoints : on garde le plus grand
        silhouette = max(silhouette.geoms, key=lambda g: g.area)
    return [polygone(couleur, list(silhouette.exterior.coords)[:-1])] + elements


# --- prises ------------------------------------------------------------------------
# Toutes : fond MARQUEE (couleur de la voie), un reflet clair, un trou de vis sombre.

def prise_jug():          # bac : grosse prise avec une lèvre creusée
    return [galet(MARQUEE, 150, 160, 125, 95, [(3, .08, 0), (5, .04, 1)]),
            galet(REFLET, 150, 92, 70, 9, [], rotation=-4),          # reflet sur la lèvre
            galet(REFLET, 100, 185, 20, 9, [], rotation=-20),
            cercle(TROU, 185, 185, 18)]


def prise_crimp():        # réglette : prise longue et fine
    return [galet(MARQUEE, 150, 150, 135, 52, [(2, .05, .5), (4, .05, 0)]),
            bande(TROU, 118, 124, 105, 108),
            galet(REFLET, 95, 165, 30, 8, []),
            cercle(TROU, 200, 158, 16)]


def prise_sloper():       # plat : dôme large et arrondi
    return [galet(MARQUEE, 150, 165, 135, 110, [(2, .06, 2), (3, .05, 0)]),
            galet(REFLET, 110, 120, 45, 22, [], rotation=-15),
            cercle(TROU, 150, 185, 20)]


def prise_pinch():        # pince : prise verticale qu'on serre
    return [galet(MARQUEE, 150, 150, 62, 130, [(3, .06, 1), (2, .04, 0)]),
            galet(REFLET, 128, 105, 12, 40, []),
            cercle(TROU, 160, 175, 18)]


def prise_jib():          # micro-prise
    return [galet(MARQUEE, 150, 150, 95, 70, [(3, .1, .3)]),
            cercle(TROU, 150, 150, 34)]


def prise_mono():         # monodoigt : un trou au milieu
    return [galet(MARQUEE, 150, 150, 110, 100, [(4, .06, 0)]),
            cercle(TROU, 150, 140, 60),
            cercle(TROU, 190, 205, 16)]


# --- grimpeur (vu de dos, comme sur les illustrations de référence) ----------------

def torse():
    """Torse : épaules en y = 40, hanches en y = 260 ; t-shirt, baudrier, sac à magnésie."""
    return avec_contour([bande(PEAU, 0, 45, 16, 18),                      # cou
            polygone(TSHIRT, [(52, 55), (75, 32), (225, 32), (248, 55), (252, 95),
                               (232, 120), (226, 232), (74, 232), (68, 120), (48, 95)]),
            polygone(BLANC, [(118, 70), (122, 66), (130, 110), (126, 112)]),   # plis du t-shirt
            polygone(BLANC, [(182, 150), (186, 148), (196, 178), (192, 180)]),
            bande(BAUDRIER, 228, 262, 80, 82),                            # ceinture du baudrier
            polygone(SAC_MAGNESIE, [(186, 232), (230, 232), (232, 290), (188, 290)]),
            bande(BAUDRIER, 244, 250, 20, 20, cx=209)], CONTOUR_TSHIRT)


def tete():
    """Tête vue de dos : cheveux, oreilles."""
    return avec_contour([cercle(PEAU, 72, 160, 34), cercle(PEAU, 228, 160, 34),
            galet(CHEVEUX, 150, 150, 80, 92, [(5, .03, 0)]),
            polygone((96, 60, 54), [(110, 90), (116, 86), (130, 130), (124, 132)])], CONTOUR_CHEVEUX, 5)


def bras_haut():
    """Bras : de l'épaule (y = 45) au coude (y = 255) ; manche courte en haut."""
    return avec_contour([capsule(PEAU, HAUT, BAS, 56, 44),
            polygone(MANCHE, [(150 - 34, HAUT - 20), (150 + 34, HAUT - 20), (150 + 32, 115), (150 - 32, 115)]),
            cercle(MANCHE, 150, HAUT - 2, 68)], CONTOUR_TSHIRT)


def avant_bras():
    return avec_contour([capsule(PEAU, HAUT, BAS, 46, 36),
            capsule(PEAU_OMBRE, 120, 160, 8, 8, cx=168)], CONTOUR_PEAU)


def main():
    """Main vue de dos, doigts vers le haut (prolonge l'avant-bras)."""
    return avec_contour([galet(PEAU, 150, 175, 72, 82, [(4, .04, 0)]),
            capsule(PEAU, 70, 120, 30, 30, cx=100), capsule(PEAU, 58, 115, 30, 30, cx=133),
            capsule(PEAU, 58, 115, 30, 30, cx=166), capsule(PEAU, 70, 120, 30, 30, cx=199),
            polygone(PEAU_OMBRE, [(110, 125), (190, 125), (190, 131), (110, 131)])], CONTOUR_PEAU, 6)


def cuisse():
    """Cuisse : de la hanche au genou, pantalon et tour de cuisse du baudrier."""
    return avec_contour([capsule(PANTALON, HAUT, BAS, 76, 60),
            bande(BAUDRIER, 70, 92, 40, 39),
            capsule(PANTALON_OMBRE, 130, 210, 8, 8, cx=170)], CONTOUR_PANTALON)


def mollet():
    """Mollet : pantacourt en haut, peau en bas."""
    return avec_contour([capsule(PEAU, HAUT, BAS, 54, 38),
            capsule(PANTALON, HAUT, 120, 64, 58)], CONTOUR_PANTALON)


def chausson(cote):
    """Chausson vu de côté, pointe vers l'extérieur (cote = -1 : gauche, +1 : droite)."""
    def p(x, y):
        return (150 + cote * (x - 150), y)
    return avec_contour([polygone(CHAUSSON, [p(105, 110), p(150, 105), p(200, 130), p(255, 160), p(268, 185),
                                p(250, 200), p(110, 200), p(92, 185), p(95, 140)]),
            polygone(SEMELLE, [p(92, 185), p(268, 185), p(250, 205), p(110, 205)]),
            cercle(SEMELLE, *p(120, 120), 14)], CONTOUR_CHAUSSON, 5)


def centre_gravite():
    return [cercle(SOMBRE, 150, 150, 120), cercle(BLANC, 150, 150, 84),
            bande(SOMBRE, 140, 160, 60, 60), polygone(SOMBRE, [(140, 90), (160, 90), (160, 210), (140, 210)])]


def defaut():
    return [polygone(MARQUEE, [(150, 5), (40, 250), (150, 205), (260, 250)])]


FORMES = {   # nom NetLogo : (orientable ?, éléments)
    "default": (True, defaut()),
    "prise-jug": (True, prise_jug()),
    "prise-crimp": (True, prise_crimp()),
    "prise-sloper": (True, prise_sloper()),
    "prise-pinch": (True, prise_pinch()),
    "prise-jib": (True, prise_jib()),
    "prise-mono": (True, prise_mono()),
    "grimpeur-torse": (True, torse()),     # orientable : le corps bascule pendant la chute
    "grimpeur-tete": (True, tete()),
    "grimpeur-bras": (True, bras_haut()),
    "grimpeur-avant-bras": (True, avant_bras()),
    "grimpeur-main": (True, main()),
    "grimpeur-cuisse": (True, cuisse()),
    "grimpeur-mollet": (True, mollet()),
    "grimpeur-chausson-g": (False, chausson(-1)),
    "grimpeur-chausson-d": (False, chausson(1)),
    "centre-gravite": (False, centre_gravite()),
}


# --- export NetLogo ------------------------------------------------------------------

def couleur_netlogo(c):
    """Couleur d'un élément de forme : entier RGBA signé (format du .nlogox)."""
    if c == MARQUEE:
        c = (141, 141, 141)
    v = (c[0] << 24) | (c[1] << 16) | (c[2] << 8) | 255
    return v - (1 << 32) if v >= 1 << 31 else v


def element_xml(e):
    marque = "true" if e[1] == MARQUEE else "false"
    coul = couleur_netlogo(e[1])
    if e[0] == "polygone":
        pts = "".join(f'<point x="{x}" y="{y}"></point>' for x, y in e[2])
        return f'<polygon color="{coul}" filled="true" marked="{marque}">{pts}</polygon>'
    _, _, x, y, d = e
    return f'<circle x="{x}" y="{y}" marked="{marque}" color="{coul}" diameter="{d}" filled="true"></circle>'


def formes_xml():
    lignes = ["  <turtleShapes>"]
    for nom, (orientable, elements) in FORMES.items():
        lignes.append(f'    <shape name="{nom}" rotatable="{str(orientable).lower()}" editableColorIndex="0">')
        lignes += ["      " + element_xml(e) for e in elements]
        lignes.append("    </shape>")
    lignes.append("  </turtleShapes>")
    return "\n".join(lignes)


def ecrire_dans_modele(chemin=MODELE):
    texte = chemin.read_text(encoding="utf-8")
    texte, n = re.subn(r"  <turtleShapes>.*?</turtleShapes>", lambda m: formes_xml(), texte, flags=re.S)
    assert n == 1, "balise <turtleShapes> introuvable dans le modèle"
    chemin.write_text(texte, encoding="utf-8")


# --- aperçu (rendu identique à NetLogo : boîte de 300, rotation horaire) -----------------

def dessiner(ctx, nom, x, y, taille, cap=0, couleur=(141, 141, 141)):
    """Dessine la forme `nom` centrée en (x, y), de `taille` pixels, orientée vers `cap` (degrés)."""
    orientable, elements = FORMES[nom]
    ctx.save()
    ctx.translate(x, y)
    if orientable:
        ctx.rotate(math.radians(cap))
    ctx.scale(taille / 300, taille / 300)
    ctx.translate(-150, -150)
    for e in elements:
        c = couleur if e[1] == MARQUEE else e[1]
        ctx.set_source_rgb(*(v / 255 for v in c))
        if e[0] == "polygone":
            ctx.move_to(*e[2][0])
            for p in e[2][1:]:
                ctx.line_to(*p)
            ctx.close_path()
        else:
            _, _, ex, ey, d = e
            ctx.arc(ex + d / 2, ey + d / 2, d / 2, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()


def planche_apercu(chemin=APERCU):
    import cairocffi as cairo
    case, n_col = 150, 6
    noms = [n for n in FORMES if n != "default"]
    n_lig = math.ceil(len(noms) / n_col)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, case * n_col, case * n_lig + 10)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(236 / 255, 231 / 255, 226 / 255)
    ctx.paint()
    couleurs = [(245, 205, 70), (50, 130, 110), (235, 130, 160)]
    for i, nom in enumerate(noms):
        x, y = (i % n_col) * case + case / 2, (i // n_col) * case + case / 2
        c = couleurs[i % 3]
        dessiner(ctx, nom, x, y, case * 0.8, couleur=c)
        ctx.set_source_rgb(.3, .3, .3)
        ctx.set_font_size(11)
        ctx.move_to(x - case / 2 + 6, y + case / 2 - 6)
        ctx.show_text(nom)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(chemin))


if __name__ == "__main__":
    ecrire_dans_modele()
    planche_apercu()
    print(f"{len(FORMES)} formes écrites dans {MODELE.relative_to(RACINE)}, aperçu : {APERCU.relative_to(RACINE)}")
