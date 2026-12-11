#!/usr/bin/env bash
# EscalAgent - étape 2 : lancer les expériences BehaviorSpace sans interface (headless).
#
# Lit les plans d'expériences de experiences/experiences.xml et écrit un CSV par expérience
# dans results/ (format « table » de BehaviorSpace), lu ensuite par 03_analyse_resultats.py.
#
# Usage (depuis la racine du dépôt) :
#   analyse/02_lancer_experiences.sh                      # toutes les expériences
#   analyse/02_lancer_experiences.sh verification-graine  # une ou plusieurs expériences nommées
#
# Variables d'environnement facultatives :
#   NETLOGO_DIR  dossier d'installation de NetLogo (défaut : le premier trouvé parmi
#                ~/NetLogo 7.0.4, /opt/NetLogo 7.0.4 (Linux) et /Applications/NetLogo 7.0.4 (macOS))
#   THREADS      nombre de simulations en parallèle (défaut : nombre de cœurs - 1, au plus 4 :
#                chaque simulation garde en mémoire un monde de 320 000 patches)
#
# NetLogo est lancé sans interface par netlogo-headless.sh (comme dans le CM3),
# ou à défaut par NetLogo_Console --headless.

set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -z "${NETLOGO_DIR:-}" ]]; then
  for dossier in "$HOME/NetLogo 7.0.4" "/opt/NetLogo 7.0.4" "/Applications/NetLogo 7.0.4"; do
    if [[ -d "$dossier" ]]; then NETLOGO_DIR="$dossier"; break; fi
  done
fi
NETLOGO_DIR="${NETLOGO_DIR:-$HOME/NetLogo 7.0.4}"
if [[ -x "$NETLOGO_DIR/netlogo-headless.sh" ]]; then
  NETLOGO=("$NETLOGO_DIR/netlogo-headless.sh")
  # sous macOS, Java fourni avec NetLogo (réglage du CM3)
  if [[ -z "${JAVA_HOME:-}" && -d "$NETLOGO_DIR/runtime/Contents/Home" ]]; then
    export JAVA_HOME="$NETLOGO_DIR/runtime/Contents/Home"
  fi
elif [[ -x "$NETLOGO_DIR/NetLogo_Console" ]]; then
  NETLOGO=("$NETLOGO_DIR/NetLogo_Console" --headless)
else
  echo "NetLogo introuvable dans : $NETLOGO_DIR (indiquer le dossier d'installation avec NETLOGO_DIR=...)"; exit 1
fi
COEURS=$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 2)
PAR_DEFAUT=$(( COEURS > 1 ? COEURS - 1 : 1 ))
THREADS="${THREADS:-$(( PAR_DEFAUT > 4 ? 4 : PAR_DEFAUT ))}"

DEPOT="$PWD"                                      # chemins absolus : NetLogo est lancé depuis son propre dossier
MODELE="$DEPOT/model/escalagent.nlogox"
PLANS="$DEPOT/experiences/experiences.xml"
# Si les expériences ont été importées dans le modèle (BehaviorSpace > Import, puis enregistrer),
# on utilise celles du modèle ; sinon on les lit dans le fichier XML.
if grep -q "<experiments" "$MODELE"; then
  SOURCE=()
  echo "Expériences : celles enregistrées dans le modèle"
else
  SOURCE=(--setup-file "$PLANS")
  echo "Expériences : $PLANS"
fi
TOUTES=$(grep -o '<experiment name="[^"]*"' "$PLANS" | sed 's/<experiment name="//; s/"$//')
EXPERIENCES=("$@")
if [[ ${#EXPERIENCES[@]} -eq 0 ]]; then
  read -r -a EXPERIENCES <<< "$(echo $TOUTES)"
fi

echo "NetLogo : ${NETLOGO[0]}"
mkdir -p results

for exp in "${EXPERIENCES[@]}"; do
  echo "== $exp ($THREADS simulations en parallèle)"
  debut=$(date +%s)
  # le lanceur de NetLogo cherche sa configuration à partir du dossier courant :
  # on le lance depuis le dossier de NetLogo, avec des chemins absolus vers le dépôt
  ( cd "$NETLOGO_DIR" && "${NETLOGO[@]}" --model "$MODELE" ${SOURCE[@]+"${SOURCE[@]}"} --experiment "$exp" \
                                         --table "$DEPOT/results/$exp.csv" --threads "$THREADS" )
  echo "   terminé en $(( $(date +%s) - debut )) s -> results/$exp.csv"
done
