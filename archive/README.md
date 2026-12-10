# Archive des prototypes

Ces fichiers ne sont plus maintenus. Ils sont gardés pour retracer l'évolution du modèle et réutiliser certaines idées (fatigue, chute, voies aléatoires). Le modèle à jour est `model/escalagent.nlogox`.

Les modèles qui chargent le mur lisent encore `data/mur.shp` (ancien emplacement) : pour les ouvrir, remplacer ce chemin par `../../data/processed/mur_lmu.shp`. Attention, ils attendent les anciens noms de champs (`diff` au lieu de `adherence`, type `grimp` au lieu de `crimp`).

| Fichier | Date | Contenu |
|---|---|---|
| `prototypes/v0_voie_aleatoire_fatigue.nlogo` | 03/11 | Mur et voie générés aléatoirement ; grimpeur de 4 membres + CG ; énergie, fatigue accrue en dévers, chute et retour au départ. **La seule version avec fatigue et chute.** |
| `prototypes/v1a_chargement_mur.nlogo` | 19/11 | Chargement du shapefile et affichage des prises (formes par type, fond noir en dévers). |
| `prototypes/v1b_chargement_mur_grimpeur_simple.nlogox` | 19/11 | Idem, avec un grimpeur réduit à une seule tortue qui saute de prise en prise. (Une copie quasi identique, `mur_escalade_grimpeur.nlogo`, ne différant que par les accents des commentaires, a été supprimée.) |
| `prototypes/v2_grimpeur_5_agents_skin.nlogox` | 19/11 | Premier grimpeur à 5 agents (CG + 4 membres) sur le mur réel, avec un « skin » articulé (tête, cou, bassin, coudes, genoux). |
| `prototypes/v3_grimpeur_5_agents_squelette.nlogox` | 19/11 | Variante sans skin : 5 agents reliés par de simples segments. |
| `prototypes/v4_proto_base_du_modele.nlogox` | 19/11 | État exact du modèle avant le nettoyage, gardé pour comparaison avec `model/escalagent.nlogox`. |
| `avatar_vectoriel_netlogo/` | 19/11 | Bibliothèque de formes `skin-*` et guide d'intégration, non intégrés au modèle. Le README mentionne NetLogo 6.4.0, alors que le projet utilise la 7.0.4. |
