"""
EscalAgent - étape 1 : préparation des données du mur LMU.

Lit la numérisation brute faite dans QGIS (data/raw/lmu/mur.shp, jamais modifiée)
et produit les données utilisées par le modèle :
  - data/processed/mur_lmu.shp (+ .shx .dbf) : lu par NetLogo (extension gis)
  - data/processed/prises_lmu.csv            : même contenu, pour l'analyse Python

Corrections appliquées (détaillées dans documentation/journal_nettoyage.md) :
  1. Le champ brut "voie" contenait la cotation et le champ "cotation" un mélange
     cotation + couleur ("4CRose", "5", "5B+Jaune") : la cotation est reprise
     du champ "voie" puis normalisée (minuscules : 4c, 5a, 5b+).
  2. "voie" devient un identifiant unique : <mur>_<couleur>_<cotation>, ex. lmu_rose_4c.
  3. Types de prises normalisés : "slopper" -> "sloper", "grimp" -> "crimp".
  4. "diff" est renommé "adherence" (qualité de la prise, 1 à 5). Le champ n'a pas été saisi
     dans QGIS (1 partout, valeur par défaut) : il est alors mis à 3, qualité moyenne.
  5. Couleurs et panneaux en minuscules.

Usage (depuis n'importe quel dossier) :
    pip install -r requirements.txt
    python analyse/01_preparation_donnees.py
"""

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

import shapefile  # pyshp

RACINE = Path(__file__).resolve().parent.parent
BRUT = RACINE / "data" / "raw" / "lmu" / "mur.shp"
SORTIE_SHP = RACINE / "data" / "processed" / "mur_lmu"
SORTIE_CSV = RACINE / "data" / "processed" / "prises_lmu.csv"

MUR = "lmu"
TYPES_PRISES = {"jug", "crimp", "sloper", "pinch", "mono", "jib"}
CORRECTIONS_TYPE = {"slopper": "sloper", "grimp": "crimp"}
# cotation française : degré 3 à 9, lettre a/b/c, "+" optionnel
ADHERENCE_NON_SAISIE = 3
COTATION_FR = re.compile(r"^[3-9][abc]\+?$")


def normaliser_cotation(brut: str) -> str:
    """'5B+' -> '5b+' ; '4CRose' -> '4c' ; '5' -> '5' (incomplète, refusée plus loin)."""
    m = re.match(r"\s*([3-9])\s*([abcABC]?)\s*(\+?)", brut)
    if not m:
        return ""
    return (m.group(1) + m.group(2) + m.group(3)).lower()


def lire_brut():
    lecteur = shapefile.Reader(str(BRUT))
    prises = []
    for forme, rec in zip(lecteur.shapes(), lecteur.records()):
        x, y = forme.points[0]
        prises.append({
            "id": int(rec["id"]),
            "couleur": rec["couleur"].strip().lower(),
            # inversion dans la saisie QGIS : la cotation est dans le champ "voie"
            "cotation": normaliser_cotation(rec["voie"]),
            "type": CORRECTIONS_TYPE.get(rec["type"].strip().lower(), rec["type"].strip().lower()),
            "panneau": rec["panneau"].strip().lower(),
            "adherence": int(rec["diff"]),
            "devers": int(rec["devers"]),
            "x_cm": round(x, 1),
            "y_cm": round(y, 1),
        })
    return prises


def verifier(prises):
    """Arrête le script si une prise viole une convention."""
    erreurs = []
    ids = Counter(p["id"] for p in prises)
    erreurs += [f"id {i} en double" for i, n in ids.items() if n > 1]
    cot_par_couleur = defaultdict(set)
    for p in prises:
        cot_par_couleur[p["couleur"]].add(p["cotation"])
        if p["type"] not in TYPES_PRISES:
            erreurs.append(f"prise {p['id']} : type inconnu '{p['type']}'")
        if not COTATION_FR.match(p["cotation"]):
            erreurs.append(f"prise {p['id']} : cotation invalide '{p['cotation']}'")
        if not 1 <= p["adherence"] <= 5:
            erreurs.append(f"prise {p['id']} : adherence hors [1, 5]")
        if not -90 < p["devers"] < 90:
            erreurs.append(f"prise {p['id']} : devers hors ]-90, 90[")
    for couleur, cots in cot_par_couleur.items():
        if len(cots) > 1:
            erreurs.append(f"voie {couleur} : plusieurs cotations {sorted(cots)}")
    if erreurs:
        raise SystemExit("Données brutes incohérentes :\n  " + "\n  ".join(erreurs))


def ecrire(prises):
    """Écrit les prises dans un fichier shapefile et un fichier CSV."""
    SORTIE_SHP.parent.mkdir(parents=True, exist_ok=True)
    with shapefile.Writer(str(SORTIE_SHP), shapeType=shapefile.POINT) as w:
        w.field("id", "N", 10)
        w.field("voie", "C", 40)
        w.field("couleur", "C", 20)
        w.field("cotation", "C", 5)
        w.field("type", "C", 10)
        w.field("devers", "N", 4)
        w.field("panneau", "C", 20)
        w.field("adherence", "N", 2)
        for p in prises:
            w.point(p["x_cm"], p["y_cm"])
            w.record(p["id"], p["voie"], p["couleur"], p["cotation"], p["type"],
                     p["devers"], p["panneau"], p["adherence"])
    colonnes = ["id", "voie", "couleur", "cotation", "type", "devers",
                "panneau", "adherence", "x_cm", "y_cm"]
    with open(SORTIE_CSV, "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=colonnes)
        ecrivain.writeheader()
        ecrivain.writerows({k: p[k] for k in colonnes} for p in prises)


def resumer(prises):
    """Affiche un résumé des prises par voie."""
    print(f"{len(prises)} prises écrites dans {SORTIE_SHP.relative_to(RACINE)}.shp et "
          f"{SORTIE_CSV.relative_to(RACINE)}")
    par_voie = defaultdict(list)
    for p in prises:
        par_voie[p["voie"]].append(p)
    for voie, ps in sorted(par_voie.items()):
        ys = [p["y_cm"] for p in ps]
        print(f"  {voie:<16} {len(ps):>3} prises, y de {min(ys):.0f} à {max(ys):.0f} cm, "
              f"types {dict(Counter(p['type'] for p in ps))}, "
              f"dévers {dict(Counter(p['devers'] for p in ps))}")


def main():
    prises = lire_brut()
    verifier(prises)
    if all(p["adherence"] == 1 for p in prises):
        for p in prises:
            p["adherence"] = ADHERENCE_NON_SAISIE
    for p in prises:
        p["voie"] = f"{MUR}_{p['couleur']}_{p['cotation']}"
    prises.sort(key=lambda p: p["id"])
    ecrire(prises)
    resumer(prises)


if __name__ == "__main__":
    main()
