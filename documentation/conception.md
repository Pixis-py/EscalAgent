# Conception du modèle EscalAgent

Ce document regroupe et corrige les anciens fichiers `init.txt`, `question.txt` et `simulationDefinition.md`. Il suit les questions de la fiche de cadrage du CC1 (CM3, diapo 74). Pour chaque élément, la colonne **État** indique s'il est implémenté dans `model/escalagent.nlogox` ou seulement prévu.

## 1. Question

> Quels paramètres influencent le plus la réussite d'un grimpeur : ses capacités physiques (« génétique ») ou sa technique ?

**À rendre mesurable.** Il faut fixer trois choses :

- l'indicateur principal, par exemple le taux de réussite sur N répétitions, la hauteur maximale atteinte ou le nombre de mouvements jusqu'au sommet ;
- l'échelle, c'est-à-dire une voie du mur LMU, du départ au sommet ;
- les paramètres qui représentent chaque camp :
  - **physique** : force, endurance, poids, envergure (portée des bras et des jambes) ;
  - **technique** : stratégie de choix des prises, gestion de la fatigue (repos sur les bonnes prises), placement des pieds.

## 2. Agents et environnement

### Prises

| Élément | Description | État |
|---|---|---|
| Une tortue par prise | lue depuis `data/processed/mur_lmu.shp` | implémenté |
| `type-prise` | `jug`, `crimp`, `sloper`, `pinch`, `mono`, `jib` ; sert à l'affichage | implémenté (affichage seulement) |
| `adherence` | qualité d'accroche de 1 (très lisse) à 5 (très rugueuse) | champ présent, **pas encore saisi** (vaut 1 partout) |
| `devers` | angle du support en degrés (0 vertical, > 0 dévers, < 0 dalle) ; sert au fond noir | implémenté (affichage seulement) |
| `voie`, `couleur`, `cotation` | voie à laquelle la prise appartient (voir conventions du README) | implémenté |
| Sommet | prise la plus haute de la voie, calculée au `setup` (pas stockée dans les données) | implémenté |

### Grimpeur

| Élément | Description | État |
|---|---|---|
| 5 agents | centre de gravité (CG), main gauche, main droite, pied gauche, pied droit | implémenté |
| Portée | chaque main reste à 130 cm max du CG, chaque pied à 110 cm max | implémenté |
| CG au-dessus des pieds | le CG reste au moins 20 cm au-dessus de chaque pied | implémenté |
| Position du CG | moyenne des positions des 4 membres | implémenté |
| Une prise par membre | une prise tenue par un membre n'est pas disponible pour les autres | implémenté |
| Corps dessiné | torse, articulations, bras et jambes ; purement visuel | implémenté |
| Force, endurance | niveau de 1 à 5 | prévu |
| Poids | réparti entre les membres en appui ; détermine l'effort sur chaque prise | prévu |
| Tenir une prise | probabilité qui dépend de la prise (type, dévers, adhérence) et du grimpeur (force, fatigue) | prévu |
| Fatigue et chute | l'endurance baisse à chaque mouvement, plus vite en dévers ; chute quand elle est épuisée | prévu (existait dans `archive/prototypes/v0_voie_aleatoire_fatigue.nlogo`) |
| Signal de verrouillage | un membre posé sur une prise prévient les autres | prévu |
| Gravité | le CG tire les membres vers lui et vers le bas | prévu |

### Comportement actuel (un tick)

Les membres sont examinés du plus bas au plus haut. Le premier qui peut monter se pose sur la prise libre la plus haute qui respecte les règles. Le CG est ensuite recalculé. La voie est réussie quand une main atteint le sommet. Si aucun membre ne peut monter, le grimpeur est bloqué. Ce comportement est **déterministe** : deux exécutions donnent exactement le même résultat.

## 3. Paramètres

| Paramètre | Valeur actuelle | Où | État |
|---|---|---|---|
| Voie | `lmu_rose_4c`, `lmu_vert_5a`, `lmu_jaune_5b+` | chooser `voie-choisie` | implémenté |
| Portée bras / jambes | 130 / 110 cm | globales dans `setup` | implémenté, à passer en sliders |
| Hauteur min. du CG au-dessus des pieds | 20 cm | globale dans `setup` | implémenté |
| Poids, force, endurance | — | — | prévu |
| Stratégie de choix des prises | « la plus haute » | `faire-un-mouvement` | une seule stratégie pour l'instant |
| Graine aléatoire | — | — | prévu (dès que le modèle sera stochastique) |

Voies générées aléatoirement (perspective) : le prototype `v0` sait générer une voie. Pour la réintroduire, il faudrait paramétrer la cotation (de `3a` à `9c` en cotation française), la hauteur et le type de structure (bloc, voie, falaise).

## 4. Données et rôle de chaque donnée

| Donnée | Rôle | État |
|---|---|---|
| Mur LMU numérisé (3 voies, 111 prises) | **initialisation** : positions et attributs des prises | disponible (`data/FICHES_DESCRIPTIVES.md`) |
| Cotation des voies | **calibration / validation** : un modèle crédible doit trouver une voie en `5b+` plus difficile qu'une voie en `4c` | disponible, méthode à définir |
| Autres murs ou voies | **validation** sur des données qui n'ont pas servi à la calibration | à rechercher |

Pour qu'une calibration ait du sens, la même donnée ne doit pas servir à la fois à calibrer et à valider (CM3).

## 5. Échelles

- **Espace** : 1 patch = 2 cm de mur. Le monde est dimensionné automatiquement sur l'emprise des prises, avec une marge de 40 cm. Il n'est pas torique.
- **Temps** : 1 tick = 1 mouvement d'un membre, sans durée physique associée pour l'instant.

## 6. Indicateurs de sortie (à implémenter)

- réussite de la voie (booléen) ;
- hauteur maximale atteinte par une main (en cm) ;
- nombre de mouvements ;
- niveau de fatigue à la fin, quand la fatigue existera.

Critère de réussite du modèle : à paramètres égaux, le taux de réussite doit diminuer quand la cotation augmente.

## 7. Plan d'expériences (à définir)

L'idée est d'opposer paramètres physiques et paramètres techniques, dans un plan factoriel ou un LHS dans BehaviorSpace, sur les 3 voies, avec 20 répétitions par configuration.

## 8. Hypothèses et limites prévues

- L'orientation des prises n'est pas prise en compte : une prise est un point, pas une direction de tirage.
- Le grimpeur est vu comme 5 éléments ponctuels ; il n'y a ni torse rigide ni inertie.
- Le dévers est une valeur par prise, pas une géométrie 3D du mur.
- Les positions des prises viennent d'une photo panoramique géoréférencée : les distances sont approximatives, de l'ordre de quelques centimètres (voir la fiche descriptive).
- Un grimpeur réel peut utiliser certaines prises hors de sa voie pour les pieds, selon les règles de la salle ; le modèle n'utilise que les prises de la voie choisie.
