# Pack avatar vectoriel NetLogo — Escalade

Ce pack contient une première bibliothèque de formes vectorielles NetLogo pour construire un grimpeur articulé :

- `avatar_shapes_library.nlogo` : copie du modèle d'origine avec les nouvelles formes ajoutées à la bibliothèque de shapes.
- `avatar_shapes.txt` : définitions brutes des formes, pour consultation/copie.

## Importer les formes dans ton modèle

1. Ouvre `avatar_shapes_library.nlogo` dans NetLogo 6.4.0.
2. Ouvre **Tools > Turtle Shapes Editor**.
3. Dans l'éditeur de formes, utilise **Import from Model...** (ou l'option d'importation depuis un modèle, selon la langue/version).
4. Sélectionne `avatar_shapes_library.nlogo`.
5. Importe les formes `skin-torse`, `skin-tete`, `skin-bras-haut`, `skin-avant-bras`, `skin-cuisse`, `skin-mollet`, `skin-main`, `skin-chausson` et `skin-baudrier`.
6. Enregistre ensuite ton modèle.

## Important

Ceci est la bibliothèque graphique, pas encore le remplacement automatique de `dessiner-corps`. Les formes sont des éléments vectoriels NetLogo séparés, prévus pour être positionnés et orientés individuellement par le code. Le pack n'altère pas les règles de déplacement, les prises ou le calcul du centre de gravité.

La prochaine étape est d'intégrer les agents `habits` dans `escalade_proto.nlogo` : torse sur le CG, tête au-dessus du torse, deux segments par bras et par jambe, puis mains et chaussons aux extrémités. Les segments doivent être déplacés au milieu de leurs deux articulations et orientés vers l'extrémité distale.

Les formes utilisent une palette fixe (corail, turquoise, brun et teinte peau) pour conserver le style de l'illustration de référence. Tu peux modifier les couleurs dans le Turtle Shapes Editor.

- `avatar_integration_patch.nls` : patch de code pour ajouter les agents graphiques articulés. Il donne les déclarations et les procédures à intégrer/remplacer dans le modèle existant. Il faut importer les formes avant d'appliquer ce patch.
