# EscalAgent : simulation multi-agents d'un grimpeur

Projet du module **SMASE** (Systèmes Multi-Agents et Systèmes Embarqués), M2 Informatique parcours IA, Le Mans Université, 2026-2027.

EscalAgent simule en NetLogo un grimpeur sur un mur d'escalade. On peut choisir la salle :
- **`lmu`** : le mur réel de la salle de l'Université du Mans, photographié puis numérisé prise par prise dans QGIS ;
- **`generee`** : une voie ouverte au hasard sur un mur de 4 m de large, selon une cotation (4a à 7c), une hauteur et un profil de dévers ;
- **à venir** : le secteur des Narines, une falaise du livre *Escalade en Haute-Bretagne*, qui sera relevée dans QGIS comme le mur LMU. Le grimpeur est un système de 5 agents (centre de gravité, deux mains, deux pieds). Chaque prise est elle-même un agent qui porte son type, sa voie, sa cotation et son dévers.

Question étudiée : *quels paramètres influencent le plus la réussite d'un grimpeur, ses capacités physiques ou sa technique ?* Le détail est dans [`documentation/conception.md`](documentation/conception.md).

## Lancer le projet

Prérequis : NetLogo 7.0.4 (extension `gis`, fournie avec NetLogo) et Python 3.10 ou plus.

```bash
pip install -r requirements.txt
python analyse/01_preparation_donnees.py   # data/raw -> data/processed
```

Ouvrir ensuite `model/escalagent.nlogox` dans NetLogo, choisir la salle dans `salle` (et la voie dans `voie-lmu`, ou les réglages de la voie générée), puis cliquer sur **setup** et **go**. Le mode d'emploi complet se trouve dans l'onglet **Info** du modèle, qui sert aussi de rapport.

Les formes (prises, segments du corps du grimpeur) sont décrites dans `outils/formes.py`. Après une modification, relancer `python outils/formes.py` : le script met à jour le modèle et la planche `documentation/formes_apercu.png`.

Les données traitées sont versionnées : le modèle s'ouvre sans lancer le script. Il faut relancer le script après chaque modification de la numérisation QGIS.

## Expériences et analyse

Les plans d'expériences BehaviorSpace sont dans `experiences/experiences.xml` (10 expériences, environ 5 150 simulations au total) :

| Expérience | But | Simulations |
|---|---|---|
| `verification-graine` | une même graine rejouée deux fois doit donner le même résultat | 20 |
| `oat-<paramètre>` (×7) | un paramètre varie, les autres restent aux valeurs par défaut, sur les 3 voies | 2 220 |
| `plan-factoriel` | force × taille × lecture de voie × technique de pieds, 3 niveaux chacun, sur les 3 voies | 2 430 |
| `generee-cotation` | voies générées de 4a à 7c, mur vertical ou en dévers : la réussite doit baisser avec la cotation | 480 |

```bash
analyse/02_lancer_experiences.sh                       # toutes (NetLogo sans interface, CSV dans results/)
analyse/02_lancer_experiences.sh verification-graine   # ou seulement certaines
python analyse/03_analyse_resultats.py                 # figures dans figures/, synthèses dans results/
```

Le script de lancement cherche NetLogo dans `~/NetLogo 7.0.4` ou `/opt/NetLogo 7.0.4` (Linux) et dans `/Applications/NetLogo 7.0.4` (macOS). S'il est installé ailleurs, indiquer le dossier avec `NETLOGO_DIR=...`. NetLogo est lancé sans interface par `netlogo-headless.sh`, comme dans le CM3. Par défaut, au plus 4 simulations tournent en parallèle ; ce nombre se règle avec `THREADS=...`.

Pour lancer une expérience depuis l'interface, ouvrir Tools > BehaviorSpace, cliquer sur **Import** et choisir `experiences/experiences.xml`. Les expériences sont alors enregistrées dans le modèle.

## Organisation du dépôt

```
EscalAgent/
├── README.md
├── requirements.txt
├── model/
│   └── escalagent.nlogox          # LE modèle (onglet Info = rapport)
├── data/
│   ├── FICHES_DESCRIPTIVES.md     # une fiche par jeu de données
│   ├── raw/lmu/                   # données brutes, jamais modifiées à la main
│   │   ├── mur.shp/.shx/.dbf      # numérisation QGIS des prises
│   │   ├── qgis/                  # projet QGIS + photo géoréférencée
│   │   └── photos/                # photos d'origine du mur (HEIC + PNG)
│   └── processed/                 # produites par analyse/01_*.py
│       ├── mur_lmu.shp/.shx/.dbf  # lu par NetLogo
│       └── prises_lmu.csv         # même contenu, pour Python
├── experiences/
│   └── experiences.xml            # plans d'expériences BehaviorSpace
├── analyse/                       # scripts numérotés, rejouables
│   ├── 01_preparation_donnees.py
│   ├── 02_lancer_experiences.sh   # BehaviorSpace sans interface -> results/*.csv
│   └── 03_analyse_resultats.py    # results/*.csv -> figures/ et synthèses
├── outils/
│   └── formes.py                  # dessins des prises et du grimpeur (sprites vectoriels)
├── results/                       # CSV BehaviorSpace et synthèses
├── figures/                       # figures produites par 03_analyse_resultats.py
├── documentation/
│   ├── conception.md              # question, agents, règles, données, plan d'expériences
│   └── journal_nettoyage.md       # corrections apportées et points restant à vérifier
```

## Conventions

**Voies.** Une voie est identifiée par `<mur>_<couleur>_<cotation>`, tout en minuscules : `lmu_rose_4c`, `lmu_vert_5a`, `lmu_jaune_5b+`. Toutes les prises d'une même voie partagent la même couleur et la même cotation (le script de préparation le vérifie). Une voie générée s'appelle `gen_<cotation>`, par exemple `gen_6a`. Sa couleur dépend du degré : jaune en 4, vert en 5, bleu en 6, rouge en 7.

**Cotation.** On utilise la cotation française (celle de la FFME) : un degré de 3 à 9, une lettre `a`, `b` ou `c`, et un `+` optionnel. Par exemple `4c`, `5b+`, `7a`.

**Types de prises.** Les types autorisés sont `jug` (bac), `crimp` (réglette), `sloper` (plat), `pinch` (pince), `mono` (monodoigt) et `jib` (micro-prise).

**Dévers.** Le dévers est l'angle du support en degrés par rapport à la verticale : `0` pour un mur vertical, une valeur positive pour un dévers, une valeur négative pour une dalle.

**Unités.** 1 patch = 2 cm de mur, 1 tick = 1 mouvement d'un membre.

**Commits.** Chaque message suit le format `<type>(<portée>): <sujet>`, avec pour type `feat`, `fix`, `docs`, `style`, `refactor`, `test` ou `chore`.

## Auteurs

| Nom | Mail | GitHub |
| --- | --- | --- |
| Mewen Puren | Mewen.Puren.Etu@univ-lemans.fr | @meo-pill |
| Maelig Pesantez | Maelig.Pesantez.Etu@univ-lemans.fr | @Pixis-py |

Encadrement : V. Renault (simulation multi-agents), F. Carlier (agents embarqués).
