import csv
import json
from pathlib import Path

from outils import (MOTS_FORMAT, elements_du_modele, mots_importants,
                    normaliser, placeholders)

SEUIL = 0.6


def element_present(texte_element, mots_du_prompt):
    mots = mots_importants(texte_element)
    if not mots:
        return True, 1.0
    trouves = [m for m in mots if m in mots_du_prompt]
    taux = len(trouves) / len(mots)
    return taux >= SEUIL, taux


def verifier(nom):
    spec = json.loads((Path("meta_prompts") / f"{nom}.json").read_text(encoding="utf-8"))
    prompt = (Path("prompts_finaux") / f"{nom}.txt").read_text(encoding="utf-8")
    mots_du_prompt = set(normaliser(prompt).split())

    lignes = []
    for categorie, texte in elements_du_modele(spec):
        present, taux = element_present(texte, mots_du_prompt)
        lignes.append([nom, categorie, texte, present, round(taux, 2)])

    for variable in placeholders(json.dumps(spec, ensure_ascii=False)):
        present = variable in placeholders(prompt)
        lignes.append([nom, "Placeholder", "{{" + variable + "}}", present, 1.0 if present else 0.0])

    format_sortie = spec.get("Output")
    if format_sortie and format_sortie != "Text":
        mots_cles = MOTS_FORMAT.get(format_sortie, [format_sortie.lower()])
        present = any(m in mots_du_prompt for m in mots_cles)
        lignes.append([nom, "Format de sortie", format_sortie, present, 1.0 if present else 0.0])
    return lignes


def main():
    Path("resultats").mkdir(exist_ok=True)
    toutes = []
    for fichier in sorted(Path("prompts_finaux").glob("*.txt")):
        lignes = verifier(fichier.stem)
        toutes.extend(lignes)
        trouves = sum(1 for l in lignes if l[3])
        print(f"\n=== {fichier.stem} : {trouves}/{len(lignes)} elements retrouves "
              f"({100 * trouves / len(lignes):.0f} %)")
        for _, categorie, texte, present, taux in lignes:
            marque = "OK " if present else "MANQUE"
            print(f"  [{marque}] {categorie} : {texte}  ({taux})")

    with open("resultats/structure.csv", "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(["instance", "categorie", "element", "present", "taux_mots"])
        ecrivain.writerows(toutes)
    print("\nDetails enregistres dans resultats/structure.csv")


if __name__ == "__main__":
    main()
