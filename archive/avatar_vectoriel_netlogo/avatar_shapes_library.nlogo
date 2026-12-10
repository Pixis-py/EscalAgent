extensions [gis]

breed [prises prise]
breed [membres membre]
breed [articulations articulation]   ;; epaules, hanches, coudes, genoux (declare apres membres : dessine par-dessus)
undirected-link-breed [segments segment]
undirected-link-breed [tiges tige]   ;; os des bras et des jambes (traits epais)

globals [
  mur              ;; jeu de donnees GIS (data/mur.shp)
  noms-champs      ;; noms des champs de la table du shapefile
  formes-prises    ;; types de prises ayant une forme dediee
  cm-par-patch     ;; resolution : 1 patch = cm-par-patch cm de mur
  rayon-fond-cm    ;; rayon (cm) du fond noir autour d'une prise en devers
  liaison-max-cm   ;; distance max (cm) pour relier deux prises en devers (meme volume)
  taille-prise     ;; taille de base des prises (en patches)
  cg                 ;; la tortue "centre de gravite" du grimpeur
  portee-bras-cm     ;; distance max (cm) CG -> main
  portee-jambe-cm    ;; distance max (cm) CG -> pied
  hauteur-min-cg-cm  ;; le CG doit etre au moins a cette hauteur (cm) au-dessus des pieds
  sommet-y           ;; ycor de la prise autorisee la plus haute
  arrive?            ;; vrai quand le sommet est atteint

  ;; apparence du grimpeur (calculees dans calculer-apparence)
  afficher-liens?    ;; vrai : affiche aussi les liens CG -> membres (squelette de debug)
  taille-torse       ;; taille (patches) du shape "torse" (boite carree de 300 unites)
  taille-main        ;; taille (patches) du shape "main"
  taille-pied        ;; taille (patches) du shape "pied"
  epaisseur-bras     ;; epaisseur (patches) du trait des bras
  epaisseur-jambe    ;; epaisseur (patches) du trait des jambes
  longueur-bras      ;; longueur totale (patches) d'un bras, epaule -> main
  longueur-jambe     ;; longueur totale (patches) d'une jambe, hanche -> pied
]

prises-own [ couleur-nom cotation diff type-prise devers panneau voie ]
membres-own [ role prise-tenue attache coude ]   ;; role : "cg" "mg" "md" "pg" "pd"
;; attache = articulation epaule/hanche du membre, coude = articulation coude/genou (non utilises par le cg)

;; zoom (slider de l'interface) = nombre de pixels d'ecran par cm de mur
;; couleur-grimpeur (chooser de l'interface) = couleur de prises autorisee au grimpeur

to setup
  clear-all
  set cm-par-patch 2
  set rayon-fond-cm 40
  set liaison-max-cm 120
  set taille-prise 14
  set formes-prises ["jug" "grimp" "sloper" "pinch" "mono" "jib"]
  charger-mur
  creer-prises
  colorier-fond
  set portee-bras-cm 250
  set portee-jambe-cm 200
  set hauteur-min-cg-cm 20
  calculer-apparence
  creer-grimpeur
  afficher-diagnostic
  reset-ticks
end

;; change la taille d'affichage sans tout recharger
to appliquer-zoom
  set-patch-size zoom * cm-par-patch
end

;; ---------------------------------------------------------------
;; Charge le shapefile et adapte le monde NetLogo a la taille du mur
;; ---------------------------------------------------------------
to charger-mur
  set mur gis:load-dataset "data/mur.shp"
  set noms-champs gis:property-names mur
  let env gis:envelope-of mur                ;; [xmin xmax ymin ymax] en cm
  let marge 40
  let xmin (item 0 env) - marge
  let xmax (item 1 env) + marge
  let ymin (item 2 env) - marge
  let ymax (item 3 env) + marge
  let nb-x ceiling ((xmax - xmin) / cm-par-patch)
  let nb-y ceiling ((ymax - ymin) / cm-par-patch)
  resize-world 0 (nb-x - 1) 0 (nb-y - 1)
  set-patch-size zoom * cm-par-patch
  gis:set-world-envelope (list xmin (xmin + nb-x * cm-par-patch) ymin (ymin + nb-y * cm-par-patch))
end

;; ---------------------------------------------------------------
;; Cree une tortue par prise (forme = type, couleur = couleur saisie)
;; ---------------------------------------------------------------
to creer-prises
  foreach gis:feature-list-of mur [ f ->
    let sommets gis:vertex-lists-of f
    if not empty? sommets [
      let loc gis:location-of (first (first sommets))
      if not empty? loc [
        create-prises 1 [
          setxy (item 0 loc) (item 1 loc)
          set couleur-nom lire f "couleur" "COULEUR"
          set cotation    lire f "cotation" "COTATION"
          set diff        lire f "diff" "DIFF"
          set devers      lire f "devers" "DEVERS"
          set panneau     lire f "panneau" "PANNEAU"
          set voie        lire f "voie" "VOIE"
          let t0 lire f "type" "TYPE"
          set type-prise minuscules (word t0)
          ifelse member? type-prise formes-prises
            [ set shape type-prise ]
            [ set shape "circle" ]
          set color couleur-netlogo couleur-nom
          set size taille-prise * facteur-taille shape
        ]
      ]
    ]
  ]
end

;; ---------------------------------------------------------------
;; Fond : gris partout (devers 0 par defaut), noir autour des prises
;; en devers, et noir entre deux prises en devers proches (meme volume)
;; ---------------------------------------------------------------
to colorier-fond
  ask patches [ set pcolor gray ]
  let r rayon-fond-cm / cm-par-patch
  let pentes prises with [ en-devers? ]
  ask pentes [
    ask patches in-radius r [ set pcolor black ]
  ]
  ask pentes [
    let a self
    ask other pentes with [ who > [who] of a and panneau = [panneau] of a and distance a < liaison-max-cm / cm-par-patch ] [
      relier-fond ([xcor] of a) ([ycor] of a) xcor ycor r
    ]
  ]
end

;; noircit tous les patches situes a moins de r patches du segment (x1,y1)-(x2,y2)
to relier-fond [x1 y1 x2 y2 r]
  let vx x2 - x1
  let vy y2 - y1
  let l2 vx * vx + vy * vy
  ask patches with [ pxcor >= (min (list x1 x2)) - r and pxcor <= (max (list x1 x2)) + r and
                     pycor >= (min (list y1 y2)) - r and pycor <= (max (list y1 y2)) + r ] [
    let t 0
    if l2 > 0 [ set t max (list 0 (min (list 1 (((pxcor - x1) * vx + (pycor - y1) * vy) / l2)))) ]
    let qx x1 + t * vx
    let qy y1 + t * vy
    if sqrt ((pxcor - qx) ^ 2 + (pycor - qy) ^ 2) <= r [ set pcolor black ]
  ]
end

to-report en-devers?
  report (is-number? devers) and (devers != 0)
end

;; ---------------------------------------------------------------
;; GRIMPEUR : 5 agents (cg, mg, md, pg, pd) + un corps dessine autour
;; ---------------------------------------------------------------
to creer-grimpeur
  set arrive? false
  let permises prises-permises
  if count permises < 5 [
    user-message (word "Pas assez de prises de couleur " couleur-grimpeur " (il en faut au moins 5)")
    stop
  ]
  set sommet-y max [ycor] of permises
  let depart min-one-of permises [ycor]

  foreach ["cg" "mg" "md" "pg" "pd"] [ r ->
    create-membres 1 [
      set role r
      set prise-tenue nobody
      set attache nobody
      set coude nobody
      if r = "cg"             [ set shape "torse" set color pink    set size taille-torse ]
      if r = "mg" or r = "md" [ set shape "main"  set color cyan    set size taille-main ]
      if r = "pg" or r = "pd" [ set shape "pied"  set color magenta set size taille-pied ]
    ]
  ]
  set cg one-of membres with [ role = "cg" ]
  ask cg [ setxy ([xcor] of depart) ([ycor] of depart + 40 / cm-par-patch) ]

  ;; prise initiale : pieds sous le CG, mains au-dessus, les plus proches
  let cx [xcor] of cg
  let cy [ycor] of cg
  foreach ["pg" "pd" "mg" "md"] [ r ->
    let m one-of membres with [ role = r ]
    let libres permises with [ prise-libre? ]
    let filtre ifelse-value (pied? r)
      [ libres with [ ycor <= cy ] ]
      [ libres with [ ycor >= cy ] ]
    if not any? filtre [ set filtre libres ]
    let cible min-one-of filtre [ dist xcor ycor cx cy ]
    ask m [ set prise-tenue cible move-to cible ]
  ]
  recentrer-cg

  ;; liens CG -> membres (le squelette du modele ; caches par defaut)
  ask cg [
    create-segments-with other membres [ set color pink set hidden? (not afficher-liens?) ]
  ]

  ;; corps : articulations + os, puis premiere mise en place
  creer-corps
  dessiner-corps
end

;; ---------------------------------------------------------------
;; Boucle principale : un mouvement de membre par tick
;; ---------------------------------------------------------------
to go
  if arrive? [ stop ]
  ifelse faire-un-mouvement
    [
      tick
      if arrive? [ print (word "Sommet atteint en " ticks " mouvements") ]
    ]
    [
      print "Grimpeur bloque : aucune prise atteignable"
      stop
    ]
end

;; essaie de deplacer un membre (le plus bas d'abord) ; rapporte true si un mouvement a eu lieu
to-report faire-un-mouvement
  let ordre sort-on [ [ycor] of prise-tenue ] (membres with [ role != "cg" ])
  foreach ordre [ m ->
    let cur [ [ycor] of prise-tenue ] of m
    let cands prises-permises with [ prise-libre? and ycor > cur and valide? m self ]
    if any? cands [
      poser m (max-one-of cands [ ycor ])
      report true
    ]
  ]
  report false
end

to poser [m p]
  ask m [ set prise-tenue p move-to p ]
  recentrer-cg
  dessiner-corps
  if any? membres with [ (role = "mg" or role = "md") and [ycor] of prise-tenue >= sommet-y ] [
    set arrive? true
  ]
end

;; le CG est la moyenne des positions des 4 membres
to recentrer-cg
  let mb membres with [ role != "cg" ]
  let cx mean [xcor] of mb
  let cy mean [ycor] of mb
  ask cg [ setxy cx cy ]
end

;; ---------------------------------------------------------------
;; Regles du grimpeur
;; ---------------------------------------------------------------
;; le membre m peut-il se poser sur la prise p ? (portee + CG au-dessus des pieds)
to-report valide? [m p]
  let mb membres with [ role != "cg" ]
  let pts [ (list role
                  (ifelse-value (self = m) [ [xcor] of p ] [ [xcor] of prise-tenue ])
                  (ifelse-value (self = m) [ [ycor] of p ] [ [ycor] of prise-tenue ])) ] of mb
  let cx mean map [ pt -> item 1 pt ] pts
  let cy mean map [ pt -> item 2 pt ] pts
  let ok map [ pt ->
    (dist cx cy (item 1 pt) (item 2 pt)) <= (portee-patches (item 0 pt))
    and (ifelse-value (pied? (item 0 pt))
          [ cy - (item 2 pt) >= hauteur-min-cg-cm / cm-par-patch ]
          [ true ])
  ] pts
  report reduce [ [a b] -> a and b ] ok
end

;; une prise est autorisee si sa couleur est celle choisie dans le chooser
to-report prise-permise?
  report color = couleur-netlogo couleur-grimpeur
end

to-report prises-permises
  report prises with [ prise-permise? ]
end

;; une prise est libre si aucun membre du grimpeur ne la tient
to-report prise-libre?
  report not any? membres with [ prise-tenue = myself ]
end

to-report pied? [r]
  report r = "pg" or r = "pd"
end

to-report portee-patches [r]
  report (ifelse-value (pied? r) [ portee-jambe-cm ] [ portee-bras-cm ]) / cm-par-patch
end

;; distance euclidienne (evite le wrap du monde NetLogo)
to-report dist [x1 y1 x2 y2]
  report sqrt ((x1 - x2) ^ 2 + (y1 - y2) ^ 2)
end

;; ---------------------------------------------------------------
;; CORPS DU GRIMPEUR (partie purement visuelle, sans effet sur les regles)
;;   - cg      : shape "torse" (tronc + tete), toujours droit
;;   - mains   : shape "main", orientee dans le prolongement de l'avant-bras
;;   - pieds   : shape "pied", oriente dans le prolongement du tibia
;;   - epaules / hanches / coudes / genoux : tortues "articulations"
;;   - bras et jambes : liens epais (tiges) epaule -> coude -> main, hanche -> genou -> pied
;; ---------------------------------------------------------------
to calculer-apparence
  let rapport-torse 0.6      ;; taille du shape torse / portee d'un bras (a modifier pour un grimpeur plus gros ou plus petit)
  set afficher-liens? false  ;; true pour voir aussi les liens CG -> membres (refaire setup)
  set taille-torse rapport-torse * portee-bras-cm / cm-par-patch
  set taille-main  0.20 * taille-torse
  set taille-pied  0.24 * taille-torse
  set epaisseur-bras  0.07 * taille-torse
  set epaisseur-jambe 0.09 * taille-torse
  ;; un membre tendu au maximum (portee depuis le CG) doit encore atteindre sa prise depuis l'epaule/la hanche
  let decal-bras  decalage-attache \"mg\"
  let decal-jambe decalage-attache \"pg\"
  set longueur-bras  (portee-patches \"mg\") + (dist 0 0 (item 0 decal-bras) (item 1 decal-bras))
  set longueur-jambe (portee-patches \"pg\") + (dist 0 0 (item 0 decal-jambe) (item 1 decal-jambe))
end

;; cree les 8 articulations et les 8 os (une seule fois, dans setup)
to creer-corps
  foreach [\"mg\" \"md\" \"pg\" \"pd\"] [ r ->
    let m one-of membres with [ role = r ]
    let coul-membre ifelse-value (pied? r) [ magenta ] [ cyan ]
    let ep ifelse-value (pied? r) [ epaisseur-jambe ] [ epaisseur-bras ]
    let att creer-articulation (coul-membre + 2) (1.6 * ep)
    let cou creer-articulation (coul-membre + 2) (1.3 * ep)
    ask m [ set attache att set coude cou ]
    ask att [ create-tige-with cou [ set color coul-membre set thickness ep ] ]
    ask cou [ create-tige-with m   [ set color coul-membre set thickness ep ] ]
  ]
end

;; cree une articulation et la rapporte
to-report creer-articulation [coul diam]
  let a nobody
  create-articulations 1 [
    set shape \"articulation\"
    set color coul
    set size diam
    set a self
  ]
  report a
end

;; repositionne tout le corps d'apres la position du CG et des 4 membres
to dessiner-corps
  let cx [xcor] of cg
  let cy [ycor] of cg
  ask membres with [ role != \"cg\" ] [
    let cote cote-membre role
    let decalage decalage-attache role
    let ax cx + (item 0 decalage)
    let ay cy + (item 1 decalage)
    let longueur ifelse-value (pied? role) [ longueur-jambe ] [ longueur-bras ]
    ;; direction preferee du pli : vers l'exterieur, et vers le bas pour un coude / vers le haut pour un genou
    let pref-y ifelse-value (pied? role) [ 0.3 ] [ -0.5 ]
    let pos-coude position-coude ax ay xcor ycor longueur cote pref-y
    let coude-x item 0 pos-coude
    let coude-y item 1 pos-coude
    ask attache [ placer-borne ax ay ]
    ask coude   [ placer-borne coude-x coude-y ]
    ;; main / pied dans le prolongement de l'avant-bras / du tibia
    let vx xcor - coude-x
    let vy ycor - coude-y
    if (abs vx) + (abs vy) > 0.0001 [ set heading atan vx vy ]
  ]
end

;; position du coude (ou du genou) d'un membre a deux os egaux,
;; de l'attache (sx, sy) a l'extremite (tx, ty), pour une longueur totale donnee.
;; cote : -1 gauche / +1 droite ; (cote, pref-y) = direction preferee du pli
to-report position-coude [sx sy tx ty longueur cote pref-y]
  let vx tx - sx
  let vy ty - sy
  let d sqrt (vx * vx + vy * vy)
  let demi longueur / 2
  let milx (sx + tx) / 2
  let mily (sy + ty) / 2
  ;; membre tendu (ou trop court pour atteindre) : pas de pli, le coude est au milieu
  if d >= longueur [ report (list milx mily) ]
  let h sqrt (demi * demi - (d / 2) * (d / 2))     ;; fleche du pli
  ;; direction perpendiculaire (unitaire) au membre
  let px cote
  let py 0
  if d > 0.0001 [
    set px (-1 * vy) / d
    set py vx / d
  ]
  ;; des deux solutions, on garde celle qui va vers la direction preferee
  if (px * cote + py * pref-y) < 0 [
    set px (-1 * px)
    set py (-1 * py)
  ]
  report (list (milx + h * px) (mily + h * py))
end

;; -1 pour les membres de gauche, +1 pour ceux de droite
to-report cote-membre [r]
  report ifelse-value (r = \"mg\" or r = \"pg\") [ -1 ] [ 1 ]
end

;; decalage [dx dy] (en patches) de l'epaule / hanche par rapport au CG.
;; Valeurs lues sur le dessin du shape \"torse\" (boite 300 x 300, centre = CG) :
;;   epaules a +-62 en x et 56 au-dessus du centre, hanches a +-40 en x et 72 en dessous
to-report decalage-attache [r]
  let u taille-torse / 300
  let cote cote-membre r
  report ifelse-value (pied? r)
    [ (list (cote * 40 * u) (-72 * u)) ]
    [ (list (cote * 62 * u) (56 * u)) ]
end

;; borne v entre lo et hi
to-report borne [v lo hi]
  report max (list lo (min (list v hi)))
end

;; place la tortue en (x, y) sans sortir du monde (setxy hors du monde = erreur)
to placer-borne [x y]
  setxy (borne x min-pxcor max-pxcor) (borne y min-pycor max-pycor)
end

;; ---------------------------------------------------------------
;; Informations dans le Centre de commandes
;; ---------------------------------------------------------------
to afficher-diagnostic
  print (word count prises " prises chargees")
  print (word "couleurs lues : " remove-duplicates [couleur-nom] of prises)
  print (word "types lus : " remove-duplicates [type-prise] of prises)
  print (word "devers lus : " remove-duplicates [devers] of prises)
end

;; ---------------------------------------------------------------
;; Utilitaires
;; ---------------------------------------------------------------
;; lit un champ de la table (accepte minuscules ou majuscules)
to-report lire [f nom-min nom-maj]
  ifelse member? nom-min noms-champs
    [ report gis:property-value f nom-min ]
    [ ifelse member? nom-maj noms-champs
        [ report gis:property-value f nom-maj ]
        [ report "" ] ]
end

;; texte en minuscules, sans espaces
to-report minuscules [s]
  let haut "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
  let bas "abcdefghijklmnopqrstuvwxyz"
  let res ""
  foreach n-values length s [ i -> item i s ] [ c ->
    let p position c haut
    set res (word res (ifelse-value (p = false) [ c ] [ item p bas ]))
  ]
  report remove " " res
end

;; accepte jaune/Jaune/JAUNE, "rouge " etc. (on compare les 4 premieres lettres)
to-report couleur-netlogo [nom]
  let n minuscules (word nom)
  let d substring n 0 (min (list 4 length n))
  if d = "jaun" [ report yellow ]
  if d = "oran" [ report orange ]
  if d = "vert" [ report green ]
  if d = "bleu" [ report blue ]
  if d = "roug" [ report red ]
  if d = "noir" [ report black ]
  if d = "viol" [ report violet ]
  if d = "blan" [ report white ]
  if d = "rose" [ report pink ]
  report brown                                ;; couleur inconnue
end

;; les petites prises sont dessinees plus petites, les grosses plus grandes
to-report facteur-taille [forme]
  if forme = "jug"    [ report 1.3 ]
  if forme = "sloper" [ report 1.3 ]
  if forme = "pinch"  [ report 1.0 ]
  if forme = "grimp"  [ report 1.0 ]
  if forme = "mono"   [ report 0.8 ]
  if forme = "jib"    [ report 0.6 ]
  report 1.0
end
@#$#@#$#@
GRAPHICS-WINDOW
210
10
647
448
-1
-1
13.0
1
10
1
1
1
0
1
1
1
-16
16
-16
16
0
0
1
ticks
30.0

BUTTON
10
10
110
43
setup
setup
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

SLIDER
10
55
190
88
zoom
zoom
1
10
3.0
0.5
1
NIL
HORIZONTAL

BUTTON
10
100
190
133
appliquer le zoom
appliquer-zoom
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

CHOOSER
10
145
190
190
couleur-grimpeur
couleur-grimpeur
"jaune" "orange" "vert" "bleu" "rouge" "noir" "violet" "blanc"
0

BUTTON
10
200
100
233
go
go
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
105
200
190
233
pas
go
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

@#$#@#$#@
## EscalAgent - chargement du mur et grimpeur

Clique sur **setup** : le shapefile `data/mur.shp` est charge et le grimpeur est cree.

- forme de la prise = type (jug, grimp, sloper, pinch, mono, jib)
- couleur de la prise = couleur saisie dans QGIS (jaune, orange, vert, bleu, rouge, noir, violet, blanc)
- fond gris = devers 0 (par defaut), fond noir = devers different de 0
- deux prises en devers proches et du meme panneau sont reliees par une bande noire (meme volume)
- 1 patch = 2 cm de mur
- slider **zoom** = pixels par cm de mur ; "appliquer le zoom" change la taille sans recharger

## Grimpeur

- 5 agents : centre de gravite (rose), mains (cyan), pieds (magenta)
- le grimpeur est dessine avec un corps : torse + tete (shape "torse" sur le CG), mains et pieds (shapes "main" et "pied"), articulations (epaules, coudes, hanches, genoux) et os (liens epais). Ce corps est purement visuel : il suit les 5 agents et ne change aucune regle
- les coudes et genoux se plient automatiquement selon la distance epaule/hanche -> prise
- proportions du corps : voir calculer-apparence ; `afficher-liens?` = true affiche aussi les liens CG -> membres
- le chooser **couleur-grimpeur** donne la seule couleur de prises autorisee (refaire **setup** apres l'avoir change)
- bouton **go** : le grimpeur monte jusqu'a la prise autorisee la plus haute (ou jusqu'a etre bloque) ; bouton **pas** : un seul mouvement
- regles : un membre bouge par tick (le plus bas d'abord), vers la prise libre la plus haute a portee ; le CG est la moyenne des 4 membres ; pas de descente
- parametres (globales dans setup) : portee-bras-cm 70, portee-jambe-cm 90, hauteur-min-cg-cm 20

Ce fichier doit se trouver a la racine du projet (a cote du dossier `data`).
@#$#@#$#@
default
true
0
Polygon -7500403 true true 150 5 40 250 150 205 260 250

circle
false
0
Circle -7500403 true true 0 0 300

jug
false
0
Polygon -1 true false 300 158 286 209 263 260 205 278 150 298 93 282 36 261 16 208 0 158 12 106 39 57 94 35 150 14 207 34 259 59 284 108
Polygon -7500403 true true 288 158 271 203 250 249 199 265 150 283 99 269 48 250 30 203 12 158 26 112 50 68 100 48 150 29 201 47 248 70 270 113
Polygon -7500403 true false 232 118 224 135 201 149 168 157 132 157 99 149 76 135 68 118 76 101 99 87 132 79 168 79 201 87 224 101
Polygon -16777216 true false 201 118 196 129 182 137 161 142 139 142 118 137 104 129 99 118 104 107 118 99 139 94 161 94 182 99 196 107

grimp
false
0
Polygon -1 true false 0 122 30 93 270 93 300 122 300 178 270 207 30 207 0 178
Polygon -7500403 true true 15 125 45 100 255 100 285 125 285 175 255 200 45 200 15 175
Line -7500403 true 45 122 255 122
Line -7500403 true 60 175 240 175

sloper
false
0
Polygon -1 true false 300 255 299 205 283 159 259 119 227 88 190 69 150 63 110 69 73 88 41 119 17 159 1 205 0 255
Polygon -7500403 true true 290 245 285 200 271 158 249 121 220 93 186 76 150 70 114 76 80 93 51 121 29 158 15 200 10 245
Line -7500403 true 245 190 229 159
Line -7500403 true 229 159 206 135
Line -7500403 true 206 135 179 120
Line -7500403 true 179 120 150 115
Line -7500403 true 150 115 121 120
Line -7500403 true 121 120 94 135
Line -7500403 true 94 135 71 159
Line -7500403 true 71 159 55 190
Line -7500403 true 206 205 196 188
Line -7500403 true 196 188 182 176
Line -7500403 true 182 176 167 168
Line -7500403 true 167 168 150 165
Line -7500403 true 150 165 133 168
Line -7500403 true 133 168 118 176
Line -7500403 true 118 176 104 188
Line -7500403 true 104 188 94 205

pinch
false
0
Polygon -1 true false 111 0 189 0 223 32 223 268 189 300 111 300 77 268 77 32
Polygon -7500403 true true 115 15 185 15 215 45 215 255 185 285 115 285 85 255 85 45
Line -7500403 true 125 55 125 245
Line -7500403 true 175 55 175 245
Line -7500403 true 100 50 200 50

mono
false
0
Polygon -1 true false 32 77 77 32 223 32 268 77 268 223 223 268 77 268 32 223
Polygon -7500403 true true 45 85 85 45 215 45 255 85 255 215 215 255 85 255 45 215
Circle -7500403 true false 108 108 84
Circle -16777216 true false 118 118 64

jib
false
0
Polygon -1 true false 150 41 213 145 236 220 208 258 92 258 64 220 87 145
Polygon -7500403 true true 150 60 205 150 225 215 200 248 100 248 75 215 95 150
Circle -7500403 true false 130 170 40
Circle -16777216 true false 144 184 12

torse
false
0
Polygon -7500403 true true 132 60 168 60 172 86 128 86
Polygon -16777216 false false 132 60 168 60 172 86 128 86
Polygon -7500403 true true 82 80 218 80 198 238 102 238
Polygon -16777216 false false 82 80 218 80 198 238 102 238
Circle -1 true false 120 6 60
Circle -16777216 false false 120 6 60

main
true
0
Polygon -7500403 true true 92 240 88 62 116 62 116 140 121 140 121 32 147 32 147 140 153 140 153 38 179 38 179 140 184 140 184 56 210 56 210 240
Polygon -16777216 false false 92 240 88 62 116 62 116 140 121 140 121 32 147 32 147 140 153 140 153 38 179 38 179 140 184 140 184 56 210 56 210 240
Polygon -7500403 true true 92 205 42 165 60 135 102 170
Polygon -16777216 false false 92 205 42 165 60 135 102 170

pied
true
0
Polygon -7500403 true true 108 262 192 262 202 200 206 112 186 52 150 30 114 52 94 112 98 200
Polygon -16777216 false false 108 262 192 262 202 200 206 112 186 52 150 30 114 52 94 112 98 200
Polygon -1 true false 114 52 150 30 186 52 196 90 104 90
Polygon -16777216 false false 114 52 150 30 186 52 196 90 104 90

articulation
false
0
Circle -16777216 true false 0 0 300
Circle -7500403 true true 45 45 210


skin-torse
false
0
Polygon -2064490 true true 104 28 196 28 224 75 238 150 224 258 196 282 104 282 76 258 62 150 76 75
Polygon -16777216 false false 104 28 196 28 224 75 238 150 224 258 196 282 104 282 76 258 62 150 76 75
Polygon -2064490 true true 82 72 218 72 204 248 96 248
Polygon -16777216 false false 82 72 218 72 204 248 96 248

skin-tete
false
0
Circle -10066330 true true 48 30 204
Polygon -10066330 true true 62 120 75 62 120 28 184 34 232 76 238 135 208 168 91 164
Polygon -16777216 false false 62 120 75 62 120 28 184 34 232 76 238 135 208 168 91 164

skin-bras-haut
false
0
Polygon -2064490 true true 112 22 188 22 211 70 203 230 180 278 120 278 97 230 89 70
Polygon -16777216 false false 112 22 188 22 211 70 203 230 180 278 120 278 97 230 89 70

skin-avant-bras
false
0
Polygon -2064490 true true 120 18 180 18 205 70 195 230 174 282 126 282 105 230 95 70
Polygon -16777216 false false 120 18 180 18 205 70 195 230 174 282 126 282 105 230 95 70

skin-cuisse
false
0
Polygon -1143558 true true 91 18 209 18 222 78 204 225 180 282 120 282 96 225 78 78
Polygon -16777216 false false 91 18 209 18 222 78 204 225 180 282 120 282 96 225 78 78

skin-mollet
false
0
Polygon -1143558 true true 112 18 188 18 207 70 194 230 174 282 126 282 106 230 93 70
Polygon -16777216 false false 112 18 188 18 207 70 194 230 174 282 126 282 106 230 93 70

skin-main
false
0
Polygon -2064490 true true 92 252 85 100 103 52 127 65 132 145 141 35 163 35 169 145 179 47 201 50 203 152 211 79 232 90 219 252
Polygon -16777216 false false 92 252 85 100 103 52 127 65 132 145 141 35 163 35 169 145 179 47 201 50 203 152 211 79 232 90 219 252

skin-chausson
false
0
Polygon -1143558 true true 44 150 78 115 130 112 176 145 240 168 258 207 236 242 92 250 48 220
Polygon -16777216 false false 44 150 78 115 130 112 176 145 240 168 258 207 236 242 92 250 48 220
Polygon -1 true false 64 170 105 140 144 146 183 174 221 190 224 205 88 211

skin-baudrier
false
0
Polygon -10066330 true true 68 60 104 50 118 116 182 116 196 50 232 60 218 154 202 177 98 177 82 154
Polygon -10066330 false false 68 60 104 50 118 116 182 116 196 50 232 60 218 154 202 177 98 177 82 154
Polygon -1 true false 112 112 188 112 194 145 106 145
Polygon -1 true false 120 151 180 151 174 171 126 171

skin-t-shirt-detail
false
0
Polygon -1 false false 94 82 118 100 140 104
Polygon -1 false false 206 82 182 100 160 104

@#$#@#$#@
NetLogo 6.4.0
@#$#@#$#@

@#$#@#$#@

@#$#@#$#@

@#$#@#$#@

@#$#@#$#@
default
0.0
-0.2 0 0.0 1.0
0.0 1 1.0 0.0
0.2 0 0.0 1.0
link direction
true
0
Line -7500403 true 150 150 90 180
Line -7500403 true 150 150 210 180
@#$#@#$#@
0
@#$#@#$#@

