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
| Salles | `lmu` (mur relevé dans QGIS) ou `generee` (voie ouverte au hasard) ; secteur des Narines à venir | implémenté (Narines : à venir) |
| Prises | une tortue par prise relevée (`data/processed/mur_lmu.shp`) ou générée, avec les mêmes variables | implémenté |
| Type de prise | coefficient de préhension (jug 1 … mono 0,4) qui fixe la capacité d'une main | implémenté |
| Dévers | augmente la part du poids sur les mains ; interdit l'adhérence (`devers-mur` des patches, fond plus sombre) | implémenté |
| Qualité des prises (`adherence`, 1 à 5) | multiplie la capacité d'une main par `adherence` / 3 ; vaut 3 sur le mur LMU (non relevée), dépend de la cotation sur les voies générées | implémenté |
| Génération de voie | prises placées dans un cône vers le haut, écart, types et qualité selon la cotation ; profil de mur vertical, dévers progressif, toit ou volumes | implémenté |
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

Pour la salle : `salle` lmu, `voie-lmu` lmu_rose_4c ; pour la salle générée : `cotation-generee` 5a, `hauteur-voie-m` 10, `profil-mur` vertical, `devers-max` 20°.

Pour le grimpeur : `taille-cm` 170, `ape-index` 1,00, `poids-kg` 65, `force-main-kg` 45, `endurance` 3, `lecture-voie` 0,8, `technique-pieds` 0,5, `pieds-libres?` off et `graine` 0 (= tirée au hasard).

Les constantes (seuils de fatigue, part des mains, etc.) sont regroupées dans `definir-constantes`. Ce sont des hypothèses à calibrer.

## 4. Données et rôle de chaque donnée

| Donnée | Rôle | État |
|---|---|---|
| Mur LMU numérisé (3 voies, 111 prises) | **initialisation** : positions et attributs des prises | disponible (`data/FICHES_DESCRIPTIVES.md`) |
| Cotation des voies | **calibration / validation** : un modèle crédible doit trouver une voie en `5b+` plus difficile qu'une voie en `4c` | disponible, méthode à définir |
| Voies générées de 4a à 7c | **vérification de crédibilité** : le taux de réussite doit baisser quand la cotation monte | disponible (`generee-cotation`) |
| Secteur des Narines (*Escalade en Haute-Bretagne*) | **validation** sur un autre type d'escalade (falaise naturelle), non utilisé pour calibrer | photos prises, relevé QGIS à faire |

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

## 7. Plan d'expériences

Les plans sont dans `experiences/experiences.xml`. Les simulations sont lancées par `analyse/02_lancer_experiences.sh` et analysées par `analyse/03_analyse_resultats.py`.

- **Mesures**, à la fin de chaque simulation : `issue`, `reussite?`, `hauteur-max-cm`, `ticks`, `energie-min`, `graine-utilisee`.
- **Fin de simulation** : dès que `issue` n'est plus « en cours », ou au plus tard après 450 mouvements. L'animation de chute est coupée.
- **Graine** : tirée au hasard à chaque simulation, mais enregistrée, donc chaque simulation peut être rejouée.

| Expérience | Ce qui varie | Répétitions | Simulations | Sert à |
|---|---|---|---|---|
| `verification-graine` | graine 1 à 10, voie rose | 2 | 20 | vérification : même graine, même résultat |
| `oat-taille-cm` | 155, 165, 170, 175, 185, 195 cm | 20 | 360 | sensibilité |
| `oat-ape-index` | 0,94 à 1,06 | 20 | 300 | sensibilité |
| `oat-poids-kg` | 50 à 90 kg | 20 | 360 | sensibilité |
| `oat-force-main-kg` | 25 à 65 kg | 20 | 300 | sensibilité |
| `oat-endurance` | 1 à 5 | 20 | 300 | sensibilité |
| `oat-lecture-voie` | 0 à 1 | 20 | 300 | sensibilité |
| `oat-technique-pieds` | 0 à 1 | 20 | 300 | sensibilité |
| `plan-factoriel` | force {30, 45, 60} × taille {160, 170, 185} × lecture {0,3 ; 0,8 ; 1} × pieds {0 ; 0,5 ; 1} | 10 | 2 430 | physique contre technique, interactions |
| `generee-cotation` | salle générée : cotation 4a à 7c × profil {vertical, dévers progressif} | 20 | 480 | crédibilité : la réussite baisse avec la cotation |

Toutes les expériences sauf `generee-cotation` se font sur la salle `lmu` et couvrent ses 3 voies.

**Analyses**

- **Sensibilité (OAT)** : taux de réussite (avec un intervalle de confiance de Wilson à 95 %) et hauteur moyenne (± écart-type) selon chaque paramètre. Les paramètres sont classés selon l'écart entre leur meilleur et leur pire taux de réussite sur la plage testée.
- **Voies générées** : taux de réussite selon la cotation, pour chaque profil de mur.
- **Plan factoriel** : part de la variance de la réussite expliquée par chaque facteur seul (η²), cumulée par camp (physique ou technique) pour répondre à la question. Une carte force × technique de pieds montre l'interaction entre les deux.

**Premières tendances.** Elles viennent de la réimplémentation Python des règles, pas encore de NetLogo :
- la force, le poids et la technique de pieds pèsent sur la voie rose (dévers, réglettes) ;
- la taille décide seule de la voie jaune ;
- la verte (5a) sort plus facile que la rose (4c), ce qui contredit la cotation. C'est à discuter, ou à corriger par la calibration ;
- sur les voies générées, la réussite baisse nettement à partir de 5c-6a, plus tôt en dévers qu'en vertical.

## 8. Hypothèses et limites

- Le grimpeur est en 2D : les prises sont des points, sans orientation ni taille.
- Sur le mur LMU, la qualité des prises n'a pas été relevée (3 partout) : seul le type distingue les prises.
- La cotation d'une voie générée est une consigne pour le générateur, pas une cotation vérifiée.
- La répartition du poids est une règle empirique, pas un calcul de statique.
- Les pieds ne glissent pas et ne se fatiguent pas ; il n'y a pas de repos volontaire.
- Le modèle suppose des prises ponctuelles. Le secteur des Narines (falaise naturelle) demandera de saisir des fissures (lignes) et des zones d'adhérence (polygones), puis de les convertir en prises virtuelles.
- Les positions viennent d'une photo panoramique géoréférencée, donc sont approximatives (quelques centimètres).
- Seules les prises des 3 voies relevées existent. Le mur réel en compte beaucoup d'autres, que les pieds pourraient utiliser selon les règles de la salle (`pieds-libres?`).
