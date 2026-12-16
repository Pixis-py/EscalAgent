# EscalAgent : simulation multi-agents d'un grimpeur

Projet du module **SMASE** (Systèmes Multi-Agents et Systèmes Embarqués), M2 Informatique parcours IA, Le Mans Université, 2026-2027.
Auteurs : Mewen Puren et Maelig Pesantez. Encadrement : V. Renault (simulation multi-agents), F. Carlier (agents embarqués).

> **Question.** Quels paramètres influencent le plus la réussite d'un grimpeur : ses capacités physiques (« génétique ») ou sa technique ?

EscalAgent simule via NetLogo un grimpeur sur un mur d'escalade.

- **Le grimpeur** est un système de 5 agents : un centre de gravité, deux mains et deux pieds. Sa morphologie suit des proportions anthropométriques. Il porte son poids, fatigue ses avant-bras et peut lâcher, puis tomber.
- **Chaque prise** est un agent qui porte sa voie, son type, sa cotation, son dévers et sa qualité.
- **Trois salles** sont prévues :

| Salle | Description | État |
|---|---|---|
| `lmu` | le mur réel de la salle d'escalade de l'Université du Mans, photographié puis relevé prise par prise dans QGIS (3 voies, 111 prises) | disponible |
| `generee` | une voie ouverte au hasard sur un mur de 4 m de large, selon une cotation (4a à 7c), une hauteur et un profil de dévers | disponible |
| `narines` | le secteur des Narines, une falaise naturelle décrite dans *Escalade en Haute-Bretagne* (CAF, 1998) | à venir (voir [Limites et perspectives](#limites-et-perspectives)) |

**Où trouver quoi :**
- **le rapport** (la chaîne question → données → modèle → vérification → sensibilité → calibration → validation → limites) : l'onglet **Info** du modèle ;
- **la conception détaillée** : [`documentation/conception.md`](documentation/conception.md) ;
- **ce README** explique comment tout relancer.

## Prérequis

| Outil | Version | Rôle |
|---|---|---|
| NetLogo | 7.0.4 (avec l'extension `gis`, fournie) | le modèle et les expériences BehaviorSpace |
| Python | 3.10 ou plus | préparation des données, analyse, formes |
| Paquets Python | voir `requirements.txt` (pyshp, pandas, matplotlib, shapely, cairocffi) | |

```bash
pip install -r requirements.txt
```

## Tout relancer, étape par étape

Chaque étape est un script numéroté qui lit des fichiers et en écrit d'autres. Les sorties de chaque étape sont versionnées, donc on peut reprendre à n'importe quelle étape.

**1. Préparer les données** (seulement après une modification du relevé QGIS) :
```bash
python analyse/01_preparation_donnees.py        # data/raw/lmu -> data/processed/mur_lmu.shp et prises_lmu.csv
```
Le script corrige et normalise la saisie QGIS (noms de voies, cotations, types de prises), puis s'arrête si une règle n'est pas respectée. Le détail est dans `documentation/journal_nettoyage.md`.

**2. Explorer le modèle.** Ouvrir `model/escalagent.nlogox` dans NetLogo, en laissant le fichier dans `model/` (les chemins sont relatifs). Choisir la salle, la voie et les paramètres du grimpeur, puis cliquer sur **setup** et **go**.

**3. Lancer les expériences** (NetLogo sans interface, un CSV par expérience dans `results/`) :
```bash
chmod +x analyse/02_lancer_experiences.sh
analyse/02_lancer_experiences.sh verification-graine   # test rapide (20 simulations)
analyse/02_lancer_experiences.sh                       # toutes les expériences
```
- **Où le script cherche NetLogo :** dans `~/NetLogo 7.0.4`, `/opt/NetLogo 7.0.4` ou `/Applications/NetLogo 7.0.4`. Ailleurs, indiquer le dossier avec `NETLOGO_DIR="..."`.
- **Parallélisme :** au plus 4 simulations à la fois par défaut, à régler avec `THREADS=...`.
- **Depuis l'interface :** Tools > BehaviorSpace > **Import**, puis `experiences/experiences.xml`.

**4. Analyser** :
```bash
python analyse/03_analyse_resultats.py          # figures dans figures/, synthèses dans results/synthese_*.csv
```

**Reproductibilité.** Chaque simulation enregistre sa graine aléatoire (`graine-utilisee`). On peut donc la rejouer à l'identique : il suffit de mettre cette valeur dans le curseur `graine`. L'expérience `verification-graine` le vérifie.

## Expériences

Les plans sont dans `experiences/experiences.xml` : 10 expériences, environ 5 150 simulations. Les mesures sont relevées à la fin de chaque simulation : issue (`sommet`, `chute`, `bloque`, `abandon`), réussite, hauteur maximale atteinte, nombre de mouvements, énergie minimale des avant-bras et graine.

| Expérience | Ce qui varie | Simulations | Sert à |
|---|---|---|---|
| `verification-graine` | graine 1 à 10, chacune jouée 2 fois | 20 | vérification |
| `oat-<paramètre>` (×7) | un paramètre à la fois (taille, ape index, poids, force, endurance, lecture de voie, technique de pieds), sur les 3 voies LMU | 2 220 | sensibilité |
| `plan-factoriel` | force × taille × lecture de voie × technique de pieds, 3 niveaux chacun, sur les 3 voies LMU | 2 430 | physique contre technique |
| `generee-cotation` | voies générées de 4a à 7c, mur vertical ou en dévers | 480 | crédibilité : la réussite doit baisser avec la cotation |

## Organisation du dépôt

```
EscalAgent/
├── README.md                      # ce fichier : comment tout relancer
├── requirements.txt
├── model/
│   └── escalagent.nlogox          # le modèle ; son onglet Info est le rapport
├── data/
│   ├── FICHES_DESCRIPTIVES.md     # une fiche par jeu de données (source, licence, format, rôle)
│   ├── raw/lmu/                   # données brutes, jamais modifiées à la main
│   │   ├── mur.shp/.shx/.dbf      #   relevé QGIS des prises
│   │   ├── qgis/                  #   projet QGIS et photo géoréférencée
│   │   └── photos/                #   photos d'origine du mur
│   └── processed/                 # produites par analyse/01_preparation_donnees.py
├── experiences/
│   └── experiences.xml            # plans d'expériences BehaviorSpace
├── analyse/                       # un script par étape, numéroté
│   ├── 01_preparation_donnees.py
│   ├── 02_lancer_experiences.sh
│   └── 03_analyse_resultats.py
├── outils/
│   └── formes.py                  # dessins (sprites vectoriels) des prises et du grimpeur
├── results/                       # CSV BehaviorSpace et synthèses
├── figures/                       # figures produites par l'analyse
└── documentation/
    ├── conception.md              # cadrage : question, agents, données, échelles, plan d'expériences
    ├── journal_nettoyage.md       # corrections apportées aux données et points à vérifier
    └── formes_apercu.png          # planche des formes
```

## Conventions

- **Voies :** `<mur>_<couleur>_<cotation>` en minuscules, par exemple `lmu_rose_4c`. Une voie générée s'appelle `gen_<cotation>`, par exemple `gen_6a`.
- **Cotation :** cotation française, avec un degré de 3 à 9, une lettre `a`, `b` ou `c`, et un `+` optionnel.
- **Types de prises :**
  - `jug` (bac)
  - `crimp` (réglette)
  - `sloper` (plat)
  - `pinch` (pince)
  - `mono` (monodoigt)
  - `jib` (micro-prise)
- **Qualité d'une prise** (`adherence`) : de 1 (mauvaise) à 5 (excellente), 3 étant la moyenne.
- **Dévers :** en degrés : 0 pour un mur vertical, une valeur positive pour un dévers, une valeur négative pour une dalle.
- **Unités :** 1 patch = 2 cm de mur, 1 tick = 1 mouvement d'un membre.
- **Formes :** toujours modifier `outils/formes.py` puis le relancer, plutôt que d'éditer les formes dans NetLogo.
- **Commits :** `<type>(<portée>): <sujet>`, avec pour type `feat`, `fix`, `docs`, `style`, `refactor`, `test` ou `chore`. Faire un `git pull` avant de modifier le modèle : il tient en un seul fichier, donc deux modifications en parallèle entrent presque toujours en conflit.

## Limites et perspectives

Les limites du modèle sont détaillées dans l'onglet Info. Les principales :

- **Un grimpeur en 2D.** Les prises sont des points, sans orientation ni taille.
- **Une répartition du poids empirique.** La part du poids portée par les mains suit une règle simple, pas un calcul de statique.
- **Des prises sans qualité relevée sur le mur LMU.** Leur qualité n'a pas été notée (elle vaut 3 partout), et seules les prises des 3 voies relevées existent.
- **La falaise des Narines.** Notre méthode suppose des **prises** : des objets ponctuels, qu'on relève un par un sur une photo. Une falaise naturelle comme le secteur des Narines n'a pas de prises au sens d'une salle. On y grimpe sur des fissures, des creux, des réglettes et des bombés de rocher, qui forment des lignes et des surfaces plus que des points. La relever demandera d'adapter le modèle, par exemple :
  - des fissures saisies comme des lignes dans QGIS, puis découpées en prises virtuelles régulières ;
  - des zones d'adhérence saisies comme des polygones ;
  - des « prises » ponctuelles pour les creux et protubérances marqués.

  C'est aussi ce qui en fait un bon jeu de **validation** : un type d'escalade que le modèle n'a pas servi à calibrer.

## Bibliographie

- Club alpin français, *Escalade en Haute-Bretagne*, édition de décembre 1998. Topo-guide qui décrit notamment le secteur des Narines, prêté par l'un de nos enseignants. C'est la source prévue pour la salle `narines`.
- Drillis R., Contini R., *Body Segment Parameters*, rapport technique 1166-03, New York University, School of Engineering and Science, 1966. Proportions du corps humain utilisées pour la morphologie du grimpeur.
- Winter D. A., *Biomechanics and Motor Control of Human Movement*, Wiley. Ouvrage de référence qui reprend les proportions de Drillis et Contini.
- Grimm V. et al., « The ODD Protocol for Describing Agent-Based and Other Simulation Models: A Second Update to Improve Clarity, Replication, and Structural Realism », *Journal of Artificial Societies and Social Simulation*, 23(2), 7, 2020. Trame de description du modèle.
- Wilensky U., *NetLogo*, Center for Connected Learning and Computer-Based Modeling, Northwestern University, Evanston, IL, 1999. Plateforme de simulation (version 7.0.4).
- Wilson E. B., « Probable Inference, the Law of Succession, and Statistical Inference », *Journal of the American Statistical Association*, 22(158), p. 209-212, 1927. Intervalles de confiance des taux de réussite.
- Renault V., CM3 « Agents, Données et Évaluation », module SMASE, Le Mans Université, 2026. Démarche et organisation du dépôt.

## Auteurs

| Nom | Mail | GitHub |
| --- | --- | --- |
| Mewen Puren | Mewen.Puren.Etu@univ-lemans.fr | @meo-pill |
| Maelig Pesantez | Maelig.Pesantez.Etu@univ-lemans.fr | @Pixis-py |
