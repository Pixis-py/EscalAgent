# Conception du modèle EscalAgent

Ce document regroupe et corrige les anciens fichiers `init.txt`, `question.txt` et `simulationDefinition.md`. Il suit les questions de la fiche de cadrage du CC1 (CM3, diapo 74). Pour chaque élément, la colonne **État** indique s'il est implémenté dans `model/escalagent.nlogox` ou seulement prévu.

## 1. Question

> Quels paramètres influencent le plus la réussite d'un grimpeur : ses capacités physiques (« génétique ») ou sa technique ?

| Camp | Paramètres du modèle |
|---|---|
| **Physique** | `taille-cm`, `ape-index`, `poids-kg`, `force-main-kg`, `endurance` |
| **Technique** | `lecture-voie`, `technique-pieds` |

- **Indicateur principal** : taux de réussite (issue `sommet`) sur 20 répétitions par configuration.
- **Indicateurs secondaires** : hauteur maximale atteinte (cm), nombre de mouvements, cause de l'échec (`chute`, `bloque`, `abandon`).
- **Échelle** : une voie du mur LMU, du sol au sommet.

## 2. Agents et environnement

Les règles détaillées (formules et valeurs) sont dans l'onglet Info du modèle, qui fait office de rapport. Ce tableau résume l'état d'avancement.

| Élément | Description | État |
|---|---|---|
| Prises | une tortue par point de `data/processed/mur_lmu.shp` | implémenté |
| Type de prise | coefficient de préhension (jug 1 … mono 0,4) qui fixe la capacité d'une main | implémenté |
| Dévers | augmente la part du poids sur les mains ; interdit l'adhérence (fond noir) | implémenté |
| Adhérence (qualité 1 à 5) | champ présent mais pas saisi (vaut 1 partout) | non utilisé |
| Grimpeur | CG + 4 membres ; épaules et hanches fixées par rapport au CG | implémenté |
| Morphologie réaliste | proportions anthropométriques (bras 0,42 H, jambe 0,53 H) au lieu de portées réglées à la main | implémenté |
| Placement du CG | projections successives sur les contraintes de portée et de hauteur | implémenté |
| Départ | pieds au sol, mains sur la paire de prises la plus haute atteignable | implémenté |
| Pieds en adhérence | sur le mur nu, hors dévers, au moins 40 cm sous la hanche | implémenté |
| Deux mains ou deux pieds sur une même prise | changement de main ou de pied | implémenté |
| Répartition du poids | part des mains selon le dévers, la technique de pieds et les adhérences | implémenté |
| Fatigue et récupération | énergie des avant-bras selon l'effort relatif et l'endurance | implémenté |
| Chute | probabilité de lâcher au-delà de 90 % de la capacité restante | implémenté |
| Choix des mouvements | meilleur score avec la probabilité `lecture-voie`, sinon au hasard | implémenté |
| Invariants | vérifiés à chaque mouvement (`verifier-invariants`) | implémenté |
| Chute animée | le grimpeur tombe jusqu'au tapis (chute libre, bascule, réception) ; affichage seulement | implémenté |
| Repos volontaire, glissade des pieds, orientation des prises | — | non modélisé (voir limites) |

## 3. Paramètres

Les curseurs (valeurs par défaut) sont `taille-cm` 170, `ape-index` 1,00, `poids-kg` 65, `force-main-kg` 45, `endurance` 3, `lecture-voie` 0,8, `technique-pieds` 0,5, `pieds-libres?` off et `graine` 0 (= tirée au hasard).

Les constantes (seuils de fatigue, part des mains, etc.) sont regroupées dans `definir-constantes`. Ce sont des hypothèses à calibrer.

## 4. Données et rôle de chaque donnée

| Donnée | Rôle | État |
|---|---|---|
| Mur LMU numérisé (3 voies, 111 prises) | **initialisation** : positions et attributs des prises | disponible (`data/FICHES_DESCRIPTIVES.md`) |
| Cotation des voies | **calibration / validation** : un modèle crédible doit trouver une voie en `5b+` plus difficile qu'une voie en `4c` | disponible, méthode à définir |
| Autres murs ou voies | **validation** sur des données qui n'ont pas servi à la calibration | à rechercher |

Pour qu'une calibration ait du sens, la même donnée ne doit pas servir à la fois à calibrer et à valider (CM3).

## 5. Échelles

- **Espace** : 1 patch = 2 cm de mur. Le monde est dimensionné automatiquement sur l'emprise des prises, avec une marge de 120 cm sur les côtés (le corps peut déborder des prises), 50 cm en haut et 30 cm en bas (le tapis). Il n'est pas torique.
- **Temps** : 1 tick = 1 mouvement d'un membre, sans durée physique associée pour l'instant.

## 6. Indicateurs de sortie

- `issue` : `sommet`, `chute`, `bloque`, `abandon` ou `depart impossible` ; `reussite?` en booléen ;
- `hauteur-max-cm` : plus haute prise tenue par une main, en cm au-dessus du sol ;
- `ticks` : nombre de mouvements ;
- `energie-min` : énergie minimale des avant-bras.

Critère de crédibilité du modèle : à paramètres égaux, le taux de réussite doit diminuer quand la cotation augmente.

## 7. Plan d'expériences (à construire dans BehaviorSpace)

Un premier balayage (un paramètre à la fois, 20 répétitions, sur une réimplémentation Python des mêmes règles) donne les tendances suivantes :

- la force, le poids et la technique de pieds ont un effet fort sur la voie rose (dévers, réglettes) ;
- la taille décide seule de la voie jaune (grands écarts entre les prises) ;
- avec les données actuelles, la verte (5a) est plus facile que la rose (4c), ce qui contredit le critère ci-dessus. C'est à discuter (qualité des prises non saisie, dévers du pilier) ou à calibrer.

Ces tendances sont à confirmer dans NetLogo. La suite : un plan factoriel ou un LHS opposant les paramètres physiques et techniques, sur les 3 voies.

## 8. Hypothèses et limites

- Le grimpeur est en 2D : les prises sont des points, sans orientation ni taille.
- Le type de prise résume sa qualité (une bonne et une mauvaise réglette ont le même coefficient).
- La répartition du poids est une règle empirique, pas un calcul de statique.
- Les pieds ne glissent pas et ne se fatiguent pas ; il n'y a pas de repos volontaire.
- Les positions viennent d'une photo panoramique géoréférencée, donc sont approximatives (quelques centimètres).
- Seules les prises des 3 voies relevées existent. Le mur réel en compte beaucoup d'autres, que les pieds pourraient utiliser selon les règles de la salle (`pieds-libres?`).
