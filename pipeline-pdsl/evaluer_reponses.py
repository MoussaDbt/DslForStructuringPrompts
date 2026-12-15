import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from outils import mots_importants, normaliser, valeurs_par_defaut


def nombre_de_mots(texte):
    return len(re.findall(r"\w+(?:['’-]\w+)*", texte))


def contient(texte_element, mots_reponse, seuil):
    mots = mots_importants(texte_element)
    if not mots:
        return False
    return sum(1 for m in mots if m in mots_reponse) / len(mots) >= seuil


def extraire_code(reponse):
    bloc = re.search(r"```(?:python)?\s*\n(.*?)```", reponse, re.DOTALL)
    return bloc.group(1) if bloc else reponse


def lancer_tests(nom, reponse, valeurs):
    fichier_tests = Path("tests") / f"{nom}.py"
    with tempfile.TemporaryDirectory() as dossier:
        (Path(dossier) / "solution.py").write_text(extraire_code(reponse), encoding="utf-8")
        shutil.copy(fichier_tests, Path(dossier) / "tests.py")
        try:
            resultat = subprocess.run(
                [sys.executable, "tests.py", json.dumps(valeurs)],
                cwd=dossier, capture_output=True, text=True, timeout=10,
            )
        except subprocess.TimeoutExpired:
            return 0.0
    score = re.search(r"SCORE (\d+)/(\d+)", resultat.stdout)
    if not score:
        return 0.0
    return int(score.group(1)) / int(score.group(2))


def criteres(nom, spec, reponse, valeurs):
    """Renvoie un dictionnaire critere -> score entre 0 et 1."""
    scores = {}
    mots_reponse = set(normaliser(reponse).split())

    for contrainte in spec.get("Constraints", []):
        limite = re.search(r"(\d+)\s*mots", contrainte)
        if limite:
            scores["limite de mots"] = 1.0 if nombre_de_mots(reponse) <= int(limite.group(1)) else 0.0

    for technique in spec.get("PromptTechniques", []):
        if technique["type"] == "ContextManager":
            inclus = technique.get("include_items", [])
            exclus = technique.get("exclude_items", [])
            if inclus:
                scores["elements inclus presents"] = sum(
                    contient(i, mots_reponse, 0.6) for i in inclus) / len(inclus)
            if exclus:
                scores["elements exclus absents"] = sum(
                    not contient(e, mots_reponse, 1.0) for e in exclus) / len(exclus)

    if spec.get("Output") == "Code":
        scores["bloc de code"] = 1.0 if "```" in reponse else 0.0

    if (Path("tests") / f"{nom}.py").exists():
        scores["tests unitaires"] = lancer_tests(nom, reponse, valeurs)

    if scores:
        scores["score global"] = sum(scores.values()) / len(scores)
    return scores


def main():
    lignes = []
    for dossier in sorted(Path("reponses").iterdir()):
        nom = dossier.name
        spec = json.loads((Path("meta_prompts") / f"{nom}.json").read_text(encoding="utf-8"))
        fichier_valeurs = Path("valeurs") / f"{nom}.json"
        valeurs = valeurs_par_defaut(spec)
        if fichier_valeurs.exists():
            valeurs.update(json.loads(fichier_valeurs.read_text(encoding="utf-8")))
        for fichier in sorted(dossier.glob("*_[0-9]*.txt")):
            version, essai = fichier.stem.rsplit("_", 1)
            reponse = fichier.read_text(encoding="utf-8")
            for critere, score in criteres(nom, spec, reponse, valeurs).items():
                lignes.append([nom, version, essai, critere, round(score, 2)])

    Path("resultats").mkdir(exist_ok=True)
    with open("resultats/reponses.csv", "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(["instance", "version", "essai", "critere", "score"])
        ecrivain.writerows(lignes)

    moyennes = {}
    for nom, version, _, critere, score in lignes:
        moyennes.setdefault((nom, critere), {}).setdefault(version, []).append(score)

    resume = [["instance", "critere", "structure", "classique"]]
    print(f"\n{'instance':<22}{'critere':<28}{'structure':>10}{'classique':>10}")
    for (nom, critere), par_version in moyennes.items():
        s = sum(par_version.get("structure", [0])) / len(par_version.get("structure", [1]))
        c = sum(par_version.get("classique", [0])) / len(par_version.get("classique", [1]))
        resume.append([nom, critere, round(s, 2), round(c, 2)])
        print(f"{nom:<22}{critere:<28}{s:>10.2f}{c:>10.2f}")

    with open("resultats/resume.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(resume)
    print("\nDetails : resultats/reponses.csv   Resume : resultats/resume.csv")


if __name__ == "__main__":
    main()
