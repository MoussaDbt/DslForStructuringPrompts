# Prépare le fichier CSV à importer dans le Tabular Data Node de ChainForge (évaluation B).
import csv
from pathlib import Path

# Instance à exporter : changer ce nom pour une autre instance
nom = "SecuriteReseau"
dossier = Path("reponses") / nom

with open(f"chainforge_{nom}.csv", "w", newline="", encoding="utf-8") as f:
    ecrivain = csv.writer(f)
    # La colonne version sert à regrouper les résultats dans les graphiques (structure / classique)
    ecrivain.writerow(["version", "prompt"])
    for version in ["structure", "classique"]:
        # Prompts déjà instanciés par executer.py, avec les variables remplies
        prompt = (dossier / f"prompt_{version}.txt").read_text(encoding="utf-8")
        ecrivain.writerow([version, prompt])

print(f"Fichier chainforge_{nom}.csv cree")
