import csv
from pathlib import Path

nom = "SecuriteReseau"
dossier = Path("reponses") / nom

with open(f"chainforge_{nom}.csv", "w", newline="", encoding="utf-8") as f:
    ecrivain = csv.writer(f)
    ecrivain.writerow(["version", "prompt"])
    for version in ["structure", "classique"]:
        prompt = (dossier / f"prompt_{version}.txt").read_text(encoding="utf-8")
        ecrivain.writerow([version, prompt])

print(f"Fichier chainforge_{nom}.csv cree")