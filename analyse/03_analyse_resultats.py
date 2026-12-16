"""
EscalAgent - étape 3 : analyse des expériences BehaviorSpace.

Lit les tables de results/ (produites par 02_lancer_experiences.sh) et produit :
  - la vérification de reproductibilité (même graine => même résultat) ;
  - l'analyse « un paramètre à la fois » (OAT) : figures/oat_*.png, results/synthese_oat.csv ;
  - l'analyse du plan factoriel physique / technique : figures/factoriel_*.png,
    results/synthese_factoriel.csv ;
  - l'échelle de difficulté des voies générées : figures/generee_cotation.png,
    results/synthese_generee.csv.

Usage (depuis n'importe quel dossier) :
    python analyse/03_analyse_resultats.py
Une expérience absente de results/ est simplement ignorée.
"""

import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
RESULTATS = RACINE / "results"
FIGURES = RACINE / "figures"

VOIES = ["lmu_rose_4c", "lmu_vert_5a", "lmu_jaune_5b+"]
COULEUR_VOIE = {"lmu_rose_4c": "#e24d8b", "lmu_vert_5a": "#008a17", "lmu_jaune_5b+": "#f2a600"}
PHYSIQUE = ["taille-cm", "ape-index", "poids-kg", "force-main-kg", "endurance"]
TECHNIQUE = ["lecture-voie", "technique-pieds"]
COULEUR_CAMP = {"physique": "#257de0", "technique": "#f47230"}
TEXTE, TEXTE_2 = "#191919", "#666666"
METRIQUES = ["issue", "reussite?", "hauteur-max-cm", "ticks", "energie-min", "graine-utilisee"]


# --- lecture des tables BehaviorSpace ------------------------------------------------

def _lire_spreadsheet(lignes, debut):
    """Extrait une ligne par simulation depuis un export BehaviorSpace « spreadsheet »."""
    marqueurs = ("[final value]", "[initial & final values]", "[all run data]")
    idx_mesures = next(
        (i for m in marqueurs for i in range(debut + 1, len(lignes)) if lignes[i] and lignes[i][0] == m),
        None,
    )
    if idx_mesures is None or idx_mesures + 1 >= len(lignes):
        return None
    fin_bloc = next(
        (
            i for i in range(idx_mesures + 1, len(lignes))
            if not lignes[i] or all(c == "" for c in lignes[i]) or lignes[i][0].startswith("[")
        ),
        len(lignes),
    )
    donnees = [l for l in lignes[idx_mesures + 1:fin_bloc] if any(c != "" for c in l)]
    if not donnees:
        return None

    runs_row = lignes[debut]
    hdr_row = lignes[idx_mesures]
    param_rows = [
        l for l in lignes[debut + 1:idx_mesures]
        if l and l[0] and not l[0].startswith("[")
    ]

    enregistrements = []
    col = 1
    while col < len(runs_row):
        run_id = runs_row[col]
        fin = col
        while fin < len(runs_row) and runs_row[fin] == run_id:
            fin += 1
        if run_id:
            val_row = next(
                (l for l in reversed(donnees) if any(k < len(l) and l[k] != "" for k in range(col, fin))),
                None,
            )
            if val_row is not None:
                rec = {"run": run_id}
                for pr in param_rows:
                    rec[pr[0]] = pr[col] if col < len(pr) else ""
                for k in range(col, fin):
                    nom = hdr_row[k] if k < len(hdr_row) else ""
                    if nom == "[step]":
                        nom = "step"
                    if nom:
                        rec[nom] = val_row[k] if k < len(val_row) else ""
                enregistrements.append(rec)
        col = fin
    return pd.DataFrame(enregistrements) if enregistrements else None


def charger(experience):
    """Table ou spreadsheet BehaviorSpace -> DataFrame (une ligne par simulation), ou None si absente."""
    chemin = RESULTATS / f"{experience}.csv"
    if not chemin.exists():
        return None
    with open(chemin, newline="", encoding="utf-8") as f:
        lignes = list(csv.reader(f))
    debut = next((i for i, l in enumerate(lignes) if l and l[0] == "[run number]"), None)   # après l'en-tête
    if debut is None:
        print(f"[ignoré] {chemin.name} : aucune simulation (expérience interrompue ?)")
        return None

    est_spreadsheet = (
        (len(lignes[0]) > 1 and "spreadsheet" in lignes[0][1].lower())
        or any(
            l and l[0] in ("[final value]", "[initial & final values]", "[all run data]")
            for l in lignes[debut + 1:]
        )
    )
    if est_spreadsheet:
        df = _lire_spreadsheet(lignes, debut)
    else:
        if debut == len(lignes) - 1:
            df = None
        else:
            df = pd.DataFrame(lignes[debut + 1:], columns=lignes[debut])
            df = df.rename(columns={"[run number]": "run", "[step]": "step"})

    if df is None or df.empty:
        print(f"[ignoré] {chemin.name} : aucune simulation (expérience interrompue ?)")
        return None

    for col in df.columns:                     # les chaînes NetLogo arrivent entre guillemets
        df[col] = df[col].astype(str).str.strip('"')
        converti = pd.to_numeric(df[col], errors="coerce")
        if converti.notna().all():
            df[col] = converti
    df["reussite?"] = df["reussite?"].astype(str) == "true"
    return df


def camp(parametre):
    return "physique" if parametre in PHYSIQUE else "technique"


def wilson(succes, n, z=1.96):
    """Intervalle de confiance à 95 % d'une proportion (Wilson), robuste près de 0 et 1."""
    if n == 0:
        return (math.nan, math.nan)
    p = succes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    marge = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (centre - marge, centre + marge)


def resumer(df, par):
    """Par groupe : n, taux de réussite (et IC 95 %), hauteur moyenne et écart-type."""
    g = df.groupby(par)
    out = pd.DataFrame({
        "n": g.size(),
        "taux_reussite": g["reussite?"].mean(),
        "hauteur_moy_cm": g["hauteur-max-cm"].mean(),
        "hauteur_ecart_type_cm": g["hauteur-max-cm"].std(),
        "mouvements_moy": g["ticks"].mean(),
    }).reset_index()
    ic = [wilson(t * n, n) for t, n in zip(out["taux_reussite"], out["n"])]
    out["ic_bas"], out["ic_haut"] = zip(*ic)
    return out


def style(ax, titre, xlabel, ylabel):
    ax.set_title(titre, fontsize=10, color=TEXTE, loc="left")
    ax.set_xlabel(xlabel, fontsize=9, color=TEXTE_2)
    ax.set_ylabel(ylabel, fontsize=9, color=TEXTE_2)
    ax.tick_params(colors=TEXTE_2, labelsize=8)
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color("#cccccc")
    ax.grid(axis="y", color="#eeeeee", linewidth=0.8)
    ax.set_axisbelow(True)


# --- 1. vérification ---------------------------------------------------------------

def verifier_reproductibilite():
    df = charger("verification-graine")
    if df is None:
        return
    differences = [g for g, d in df.groupby("graine") if len(d[METRIQUES].drop_duplicates()) > 1]
    if differences:
        print(f"[ÉCHEC] reproductibilité : résultats différents pour les graines {differences}")
    else:
        print(f"[OK] reproductibilité : {df['graine'].nunique()} graines rejouées, résultats identiques")


# --- 2. un paramètre à la fois ---------------------------------------------------------

def analyser_oat():
    tables = {p: charger(f"oat-{p}") for p in PHYSIQUE + TECHNIQUE}
    tables = {p: d for p, d in tables.items() if d is not None}
    if not tables:
        return
    syntheses = []
    for p, d in tables.items():
        s = resumer(d, [p, "voie-lmu"]).rename(columns={p: "valeur"})
        s.insert(0, "parametre", p)
        syntheses.append(s)
    synthese = pd.concat(syntheses, ignore_index=True)
    synthese.to_csv(RESULTATS / "synthese_oat.csv", index=False)

    for mesure, etiquette, fichier in [("taux_reussite", "taux de réussite", "oat_taux_reussite.png"),
                                       ("hauteur_moy_cm", "hauteur max. moyenne (cm)", "oat_hauteur.png")]:
        fig, axes = plt.subplots(2, 4, figsize=(13, 6), sharey=True)
        for ax, p in zip(axes.flat, tables):
            for voie in VOIES:
                s = synthese[(synthese.parametre == p) & (synthese["voie-lmu"] == voie)]
                if mesure == "taux_reussite":
                    bas, haut = s.ic_bas, s.ic_haut
                else:
                    bas, haut = s[mesure] - s.hauteur_ecart_type_cm, s[mesure] + s.hauteur_ecart_type_cm
                ax.fill_between(s.valeur, bas, haut, color=COULEUR_VOIE[voie], alpha=0.12, linewidth=0)
                ax.plot(s.valeur, s[mesure], color=COULEUR_VOIE[voie], linewidth=2,
                        marker="o", markersize=5, label=voie)
            style(ax, f"{p} ({camp(p)})", p, etiquette)
        axes.flat[-1].axis("off")
        axes.flat[-1].legend(*axes.flat[0].get_legend_handles_labels(), loc="center", frameon=False,
                             title="voie", fontsize=9)
        bandes = "IC 95 % (Wilson)" if mesure == "taux_reussite" else "± 1 écart-type"
        fig.suptitle(f"Effet de chaque paramètre seul, les autres aux valeurs par défaut — bandes : {bandes}",
                     fontsize=11, color=TEXTE, x=0.01, ha="left")
        fig.tight_layout()
        fig.savefig(FIGURES / fichier, dpi=150)
        plt.close(fig)

    # classement : amplitude du taux de réussite sur la plage testée, moyenne sur les voies
    amplitude = (synthese.groupby(["parametre", "voie-lmu"])["taux_reussite"]
                 .agg(lambda t: t.max() - t.min()).groupby("parametre").mean().sort_values())
    fig, ax = plt.subplots(figsize=(7, 3.6))
    
    ax.barh(amplitude.index, amplitude.values, height=0.6,
            color=[COULEUR_CAMP[camp(p)] for p in amplitude.index])
    
    for i, v in enumerate(amplitude.values):
        ax.text(v + 0.01, i, f"{v:.2f}", va="center", fontsize=8, color=TEXTE)
    style(ax, "Amplitude du taux de réussite sur la plage testée (moyenne des 3 voies)",
          "écart entre le meilleur et le pire taux de réussite", "")
    ax.grid(axis="x", color="#eeeeee"); ax.grid(axis="y", visible=False)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in COULEUR_CAMP.values()],
              labels=list(COULEUR_CAMP), frameon=False, fontsize=8, loc="lower right")
    
    fig.tight_layout()
    fig.savefig(FIGURES / "oat_classement.png", dpi=150)
    plt.close(fig)
    print("OAT : amplitude du taux de réussite par paramètre (moyenne des voies)")
    for p, v in amplitude.sort_values(ascending=False).items():
        print(f"   {p:<16} {camp(p):<10} {v:.2f}")


# --- 3. plan factoriel physique / technique ----------------------------------------

def part_de_variance(d, facteur):
    """Part de la variance de la réussite expliquée par un facteur seul (eta², effet principal)."""
    y = d["reussite?"].astype(float)
    total = ((y - y.mean()) ** 2).sum()
    if total == 0:
        return 0.0
    g = d.groupby(facteur)["reussite?"]
    return float((g.size() * (g.mean() - y.mean()) ** 2).sum() / total)


def analyser_factoriel():
    df = charger("plan-factoriel")
    if df is None:
        return
    facteurs = [f for f in PHYSIQUE + TECHNIQUE if df[f].nunique() > 1]
    lignes = []
    for voie in VOIES:
        d = df[df["voie-lmu"] == voie]
        for f in facteurs:
            lignes.append({"voie": voie, "facteur": f, "camp": camp(f), "part_variance": part_de_variance(d, f),
                           **{f"reussite_{v}": t for v, t in d.groupby(f)["reussite?"].mean().items()}})
    
    synthese = pd.DataFrame(lignes)
    synthese.to_csv(RESULTATS / "synthese_factoriel.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, voie in zip(axes, VOIES):
        s = synthese[synthese.voie == voie]
        ax.bar(s.facteur, s.part_variance, width=0.6, color=[COULEUR_CAMP[c] for c in s.camp])
        style(ax, f"{voie} (réussite moyenne {df[df['voie-lmu'] == voie]['reussite?'].mean():.0%})",
              "", "part de variance expliquée (η²)")
        ax.tick_params(axis="x", rotation=30)
    axes[-1].legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in COULEUR_CAMP.values()],
                    labels=list(COULEUR_CAMP), frameon=False, fontsize=8)
    fig.suptitle("Plan factoriel : part de la variance de la réussite expliquée par chaque facteur seul",
                 fontsize=11, color=TEXTE, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGURES / "factoriel_part_de_variance.png", dpi=150)
    plt.close(fig)

    # interaction : réussite selon force (physique) et technique de pieds (technique)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), gridspec_kw={"wspace": 0.35})
    fig.subplots_adjust(top=0.8)
    for ax, voie in zip(axes, VOIES):
        t = (df[df["voie-lmu"] == voie].pivot_table(index="force-main-kg", columns="technique-pieds",
                                                         values="reussite?", aggfunc="mean").sort_index(ascending=False))
        im = ax.imshow(t.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
        ax.set_xticks(range(len(t.columns)), [f"{c:g}" for c in t.columns])
        ax.set_yticks(range(len(t.index)), [f"{i:g}" for i in t.index])
        for i in range(t.shape[0]):
            for j in range(t.shape[1]):
                v = t.values[i, j]
                ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if v > 0.6 else TEXTE)
        style(ax, voie, "technique-pieds", "force-main-kg (kg)")
        ax.grid(False)
    fig.colorbar(im, ax=axes, shrink=0.8, label="taux de réussite")
    fig.suptitle("Taux de réussite selon la force et la technique de pieds (moyenne sur taille et lecture)",
                 fontsize=11, color=TEXTE, x=0.01, ha="left")
    fig.savefig(FIGURES / "factoriel_force_x_pieds.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    print("Plan factoriel : part de variance expliquée, cumulée par camp")
    for voie in VOIES:
        s = synthese[synthese.voie == voie].groupby("camp")["part_variance"].sum()
        print(f"   {voie:<15} physique {s.get('physique', 0):.2f}   technique {s.get('technique', 0):.2f}")


# --- 4. voies générées : la réussite baisse-t-elle avec la cotation ? ----------------------

def analyser_generee():
    df = charger("generee-cotation")
    if df is None:
        return
    synthese = resumer(df, ["profil-mur", "cotation-generee"])
    synthese.to_csv(RESULTATS / "synthese_generee.csv", index=False)
    cotations = sorted(df["cotation-generee"].unique())
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for profil, couleur in zip(sorted(df["profil-mur"].unique()), ["#257de0", "#f47230"]):
        s = synthese[synthese["profil-mur"] == profil].set_index("cotation-generee").reindex(cotations)
        x = range(len(cotations))
        ax.fill_between(x, s.ic_bas, s.ic_haut, color=couleur, alpha=0.12, linewidth=0)
        ax.plot(x, s.taux_reussite, color=couleur, linewidth=2, marker="o", markersize=5, label=profil)
    ax.set_xticks(range(len(cotations)), cotations)
    style(ax, "Voies générées : taux de réussite du grimpeur par défaut selon la cotation (bandes : IC 95 %)",
          "cotation de la voie générée", "taux de réussite")
    ax.legend(frameon=False, fontsize=8, title="profil du mur")
    fig.tight_layout()
    fig.savefig(FIGURES / "generee_cotation.png", dpi=150)
    plt.close(fig)
    print("Voies générées : taux de réussite par cotation")
    print(synthese.pivot(index="cotation-generee", columns="profil-mur", values="taux_reussite").round(2).to_string())


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    if not any(RESULTATS.glob("*.csv")):
        raise SystemExit(f"Aucun résultat dans {RESULTATS.relative_to(RACINE)}/ : lancer d'abord analyse/02_lancer_experiences.sh")
    verifier_reproductibilite()
    analyser_oat()
    analyser_factoriel()
    analyser_generee()
    print(f"Figures dans {FIGURES.relative_to(RACINE)}/, synthèses dans {RESULTATS.relative_to(RACINE)}/")
