# Journal du nettoyage (décembre 2026)

Ce journal recense ce qui a été corrigé lors de la remise à plat du dépôt, puis ce qui reste à vérifier sur place ou à décider.

## 1. Données du mur (`data/raw/lmu` → `data/processed`)

Les données brutes ne sont pas modifiées. Toutes les corrections sont appliquées par `analyse/01_preparation_donnees.py`, qui s'arrête si une règle n'est plus respectée.

| Anomalie dans la saisie QGIS | Correction |
|---|---|
| Les champs `cotation` et `voie` étaient inversés et mélangés. `cotation` contenait `4CRose`, `5` ou `5B+Jaune`, et `voie` contenait la cotation (`4C`, `5A`, `5B+`). | La cotation est reprise du champ `voie` puis normalisée en minuscules : `4c`, `5a`, `5b+`. |
| Il n'y avait pas d'identifiant de voie. | `voie` = `<mur>_<couleur>_<cotation>`, ce qui donne `lmu_rose_4c`, `lmu_vert_5a` et `lmu_jaune_5b+`. |
| La voie verte avait la cotation `5`, incomplète. | `5a`, d'après le champ `voie`. |
| Le type `slopper` (15 prises) était mal orthographié ; NetLogo l'affichait en rond par défaut. | `sloper`. |
| Le type `grimp` n'existe pas (la doc écrivait tantôt `grimp`, tantôt `crimp`). | `crimp` (réglette) partout, y compris pour le nom de la forme NetLogo. |
| Le champ `diff` était documenté comme une « qualité d'accroche », alors que son nom évoque la difficulté. | Renommé `adherence`. |
| Couleurs avec majuscule (`Rose`, `Vert`, `Jaune`). | Passées en minuscules. |
| Le `.prj` (Web Mercator) ne correspond pas au repère en cm. | Pas de `.prj` en sortie ; le repère est documenté dans la fiche descriptive. |
| Le projet QGIS pointait vers `../data/mur.shp`. | Chemin mis à jour vers `../mur.shp` après le déplacement dans `data/raw/lmu/`. |

## 2. Modèle

- **Un seul modèle**, `model/escalagent.nlogox`, construit à partir de `escalade_proto.nlogox`, la version la plus récente du 19/11. Les autres versions ont été rangées dans `archive/`, supprimé depuis (elles restent dans l'historique git).
- **Chargement des données** : le modèle lit `../data/processed/mur_lmu.shp`. Le chemin est relatif au fichier du modèle.
- **Choix de la voie** : le chooser `couleur-grimpeur` (9 couleurs, dont 6 n'existaient pas dans les données) est remplacé par `voie-choisie` (les 3 voies réelles), renommé ensuite `voie-lmu` quand le choix de la salle a été ajouté. Une prise est autorisée si son champ `voie` correspond. Avant, c'était sa couleur, ce qui aurait mélangé deux voies de même couleur.
- **Monde non torique** (`wrapping` désactivé) : un mur n'est pas un tore (CM3). Avant, le fond noir autour d'une prise en dévers près d'un bord pouvait déborder sur le bord opposé.
- **Onglet Info réécrit**. Il annonçait des portées de 70 et 90 cm alors que le code utilise 130 et 110 cm. Il décrit maintenant le modèle tel qu'il est (structure ODD courte) et sert de base au rapport.

## 3. Documentation

| Document d'origine | Problème | Devenir |
|---|---|---|
| `README.md` | En anglais, section « Features : Coming soon », aucune instruction de lancement. | Réécrit en français : lancement, organisation, conventions. |
| `init.txt` | La cotation était décrite « de 1 à 9 en abcde », or la cotation française s'arrête à la lettre `c`. Le tableau couleur → cotation (`Jaune = 3A`, `Blanc = 9C`…) est contredit par les données : la voie jaune est en `5b+` et la rose n'y figure pas. `9c` est le niveau le plus dur jamais gravi, il ne peut pas être une couleur de salle universitaire. | Contenu repris et corrigé dans `conception.md`. Le tableau couleur → cotation est supprimé : la cotation est un attribut de chaque voie. |
| `question.txt` | Les échelles (1 patch = 10 ou 50 cm, 1 tick = 1 s) ne correspondaient pas au modèle (2 cm, 1 mouvement). Fautes de frappe. | Contenu repris dans `conception.md`, avec un statut implémenté / prévu pour chaque élément. |
| `simulationDefinition.md` | Texte générique sans rapport avec le projet (« agent speed », « environmental obstacles », « agent population »…). | Supprimé. |

## 4. Dépôt

- Supprimé : les doublons `mur_escalade_grimpeur.nlogo` (copie de `chargement_mur.nlogox`), `escalade-skin (1).nlogo`, `escalade-skin (2).nlogo`, `escalade (1).nlogo`, `escalade-skin.nlogo` et `escalade_proto.nlogo` (doublons `.nlogo` des `.nlogox`, ne différant que par les portées ou le nom de variables), deux des trois copies du pack avatar et son `.zip`.
- `images_mur_escalade_LMU/` est déplacé dans `data/raw/lmu/` (photos et projet QGIS). L'historique git est conservé grâce à `git mv`.

## 5. Points à vérifier ou à décider

1. **Dévers de la voie verte.** Les voies rose et jaune n'utilisent que 0° et 15°. La verte a des prises à 10°, 15° et 20° et une à **−15°** (prise 16, juste au-dessus de la prise 15 à 20°). Il faut confirmer que ce sont de vraies faces de volumes et pas des erreurs de saisie.
2. **`adherence`** n'a pas été saisie (1 partout dans QGIS) ; elle vaut 3 dans les données traitées. La saisir (1 à 5) donnerait au modèle la qualité réelle des prises, qui compte désormais dans la capacité d'une main.
3. **`panneau`** vaut `gris` partout. Distinguer `pilier_bleu` (prises rose 51 à 80, toutes à 15°) et les volumes noirs rendrait les bandes noires du fond exactes. Aujourd'hui, deux volumes différents peuvent être reliés.
4. **Voies verte et jaune bloquées** (règles du modèle nettoyé). Le blocage venait de la règle « toujours monter, jamais en latéral », d'une seule prise par membre et de l'absence d'appui pour les pieds. Avec la nouvelle physique (départ au sol, adhérence, deux mains ou deux pieds sur une même prise), la verte passe, d'après la réimplémentation Python des règles (à confirmer dans NetLogo). La **jaune** reste bloquée vers 2 m pour un grimpeur de 170 cm : il y a 131 cm entre les prises 31 (209 cm) et 32 (340 cm). Sur la photo, une petite prise jaune semble ne pas avoir été relevée vers x = −379 cm, y = 281 cm, à gauche entre les prises 31 et 33. Même en l'ajoutant, le grimpeur bloque ensuite vers 6,4 m (entre 635 et 762 cm). **À vérifier sur place : d'autres prises jaunes manquent peut-être.**
5. **Une seule photo** (`IMG_9234`) a été géoréférencée ; les autres ne sont pas utilisées.
