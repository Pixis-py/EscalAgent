#!/usr/bin/env python3

"""
Script pour exécuter toutes les expériences définies dans le fichier XML avec NetLogo en mode headless.
nécessaire car sinon NetLogo n'execute que la première expérience du XML.
Les résultats sont enregistrés dans le répertoire ./results et les logs dans ./results/logs.
"""

import xml.etree.ElementTree as ET
import subprocess
from pathlib import Path
import re
import sys

# Config des fichier
NETLOGO = Path("../netlogo/NetLogo 7.0.4/netlogo-headless.sh")
MODEL = Path("./model/escalagent.nlogox")
XML = Path("./experiences/experiences.xml")
OUTPUT_DIR = Path("./results")
LOG_DIR = OUTPUT_DIR / "logs"

# sortie
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Vérification des fichiers
for path in [NETLOGO, MODEL, XML]:
    if not path.exists():
        sys.exit(f"Fichier introuvable : {path}")

# Lecture du XML
root = ET.parse(XML).getroot()

experiments = [
    element.attrib["name"]
    for element in root
    if element.tag.split("}")[-1] == "experiment"
]

print(f"{len(experiments)} expériences détectées.")

# Variable de run
success = []
failed = []

for index, name in enumerate(experiments, 1):
    # on récupère tout les nom d'expériences depuis le XML et les exécute une par une

    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", name)

    output = OUTPUT_DIR / f"{safe_name}.csv"
    log = LOG_DIR / f"{safe_name}.log"

    command = [
        str(NETLOGO),
        "--model", str(MODEL),
        "--setup-file", str(XML),
        "--experiment", name,
        "--spreadsheet", str(output),
        "--headless"
    ] # headless important sinon sa crache sur cluster

    print(f"\n[{index}/{len(experiments)}] {name}")

    try:
        with open(log, "w") as logfile:
            subprocess.run(
                command,
                stdout=logfile,
                stderr=subprocess.STDOUT,
                check=True
            )

        success.append(name)
        print(f"OK : {output}")

    except subprocess.CalledProcessError:
        failed.append(name)
        print(f"ERREUR : consulter {log}")

# Bilan
print("\n========== BILAN ==========")
print(f"Réussies : {len(success)}")
print(f"Echouées  : {len(failed)}")

if failed:
    print("Expériences en erreur :")
    for name in failed:
        print(f" - {name}")
    sys.exit(1)

print("Toutes les expériences sont terminées.")
