# Évaluation A1 : vérifie, élément par élément, que le prompt final contient ce que le modèle exige.
import csv
import json
from pathlib import Path

from outils import (MOTS_FORMAT, elements_du_modele, mots_importants,
                    normaliser, placeholders)

# Un élément est présent si au moins 60 % de ses mots importants sont dans le prompt.
# Le LLM reformule toujours un peu : une égalité exacte serait trop stricte.
SEUIL = 0.6


def element_present(texte_element, mots_du_prompt):
    """ Cette fonction permet de vérifier si un élément (les mots des élémets du json) du 
    modèle est présent dans le prompt généré."""
    mots = mots_importants(texte_element)
    if not mots:
        return True, 1.0
    trouves = [m for m in mots if m in mots_du_prompt]
    taux = len(trouves) / len(mots)
    return taux >= SEUIL, taux


def verifier(nom):
    """ Permet de vérifier si tous les éléments du modèle sont présents dans le prompt 
    généré pour une instance donnée."""
    spec = json.loads((Path("meta_prompts") / f"{nom}.json").read_text(encoding="utf-8"))
    prompt = (Path("prompts_finaux") / f"{nom}.txt").read_text(encoding="utf-8")
    mots_du_prompt = set(normaliser(prompt).split())

    lignes = []
    for categorie, texte in elements_du_modele(spec):
        present, taux = element_present(texte, mots_du_prompt)
        lignes.append([nom, categorie, texte, present, round(taux, 2)])

    # Les variables doivent survivre au passage par le LLM : ici, la correspondance doit être exacte
    for variable in placeholders(json.dumps(spec, ensure_ascii=False)):
        present = variable in placeholders(prompt)
        lignes.append([nom, "Placeholder", "{{" + variable + "}}", present, 1.0 if present else 0.0])

    format_sortie = spec.get("Output")
    # Text est le format par défaut : le LLM ne le mentionne presque jamais, on ne le vérifie pas
    if format_sortie and format_sortie != "Text":
        mots_cles = MOTS_FORMAT.get(format_sortie, [format_sortie.lower()])
        present = any(m in mots_du_prompt for m in mots_cles)
        lignes.append([nom, "Format de sortie", format_sortie, present, 1.0 if present else 0.0])
    return lignes


def main():
    """ Cette fonction principale permet de vérifier la présence de tous les éléments(mots de chaque catégorie)
    du modèle dans les prompts générés pour toutes les instances."""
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
