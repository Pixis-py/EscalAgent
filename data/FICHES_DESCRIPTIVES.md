# Fiches descriptives des données

Ce document suit la trame de l'annexe du CM3 (« Fiche descriptive du jeu de données »).

## Mur d'escalade de l'Université du Mans (`lmu`)

| Champ | Contenu |
|---|---|
| **Nom** | Prises du mur d'escalade de la salle de l'Université du Mans (3 voies) |
| **Source** | Relevé réalisé par les maelig : photos prises sur place le en novembre 2026 (`data/raw/lmu/photos/`), puis géoréférencement de la photo panoramique `IMG_9234` et saisie manuelle des prises dans QGIS (`data/raw/lmu/qgis/mur.qgz`). |
| **Date, version** | Saisie QGIS en novembre 2026. Données traitées produites par `analyse/01_preparation_donnees.py` ensuite. |
| **Licence** | Données produites personnellement pour le projet. Elles ne contiennent aucune donnée personnelle. Les photos montrent uniquement le mur. |
| **Format, CRS** | Shapefile de points (`.shp .shx .dbf`). Repère cartésien local en **centimètres**, avec l'origine au pied du mur. Le `.prj` d'origine (Web Mercator, ajouté par QGIS) ne correspond pas à ce repère : il est conservé sous `mur.prj.bak` et volontairement non utilisé. Une version CSV est aussi produite (`prises_lmu.csv`). |
| **Variables utilisées** | `id` (entier unique) ; `voie` (identifiant, ex. `lmu_rose_4c`) ; `couleur` ; `cotation` (française, ex. `5b+`) ; `type` (`jug`, `crimp`, `sloper`, `pinch`, `mono`, `jib`) ; `devers` (degrés : 0 vertical, > 0 dévers, < 0 dalle) ; `panneau` ; `adherence` (1 à 5) ; coordonnées `x_cm`, `y_cm`. |
| **Résolution** | Une prise = un point, placé au centre de la prise. Résolution de la photo géoréférencée : environ 1,04 cm par pixel. Le modèle travaille à 1 patch = 2 cm. |
| **Contenu** | 111 prises. `lmu_rose_4c` : 61 prises (id 51 à 111), de 0 à 15 m environ. `lmu_vert_5a` : 28 prises (id 1 à 28). `lmu_jaune_5b+` : 22 prises (id 29 à 50). |
| **Limites connues** | Positions issues d'une photo panoramique corrigée par géoréférencement : déformations possibles de quelques centimètres, surtout en haut du mur. `adherence` n'a pas été saisie dans QGIS (1 partout, valeur par défaut) : le script de préparation la met à 3, qualité moyenne. `panneau` vaut `gris` partout : le pilier bleu (prises rose 51 à 80) et les volumes noirs ne sont pas distingués. Le dévers est une estimation visuelle, pas une mesure. Le relevé couvre 3 voies sur les nombreuses voies du mur. |
| **Rôle** | **Initialisation** : environnement et prises du modèle. La **cotation** de chaque voie est une observation utilisable pour **calibrer ou valider** (ordre de difficulté attendu : `4c` < `5a` < `5b+`). |

----


## Secteur des Narines
| Champ | Contenu |
|---|---|
| **Nom** | Secteur des Narines |
| **Source** | Photos prises en décembre 2026 sur le livre 'Escalade en Haute Bretagne', 1998, CAF, prêté par Mr Carlier |
| **Date, version** | Photo (dans le livre) datant de 1998 ou antérieures, photo du livre prises en décembre 2026. |
| **Licence** | Données appartenant au CAF et à l'éditeur du livre, utilisées dans un cadre académique. |
| **Format, CRS** | Format photo unqiuement pour l'instant (HEIC), nous n'avons pas pu numérise ce secteur via QGIS. |
| **Variables utilisées** | Non applicable. |
| **Résolution** | Non applicable. |
| **Contenu** | Non applicable. |
| **Limites connues** | Nous n'avons pas pu numériser ce secteur, c'est une limite de notre système basé sur les agents prises. |
| **Rôle** | **Initialisation** : non applicable. |

