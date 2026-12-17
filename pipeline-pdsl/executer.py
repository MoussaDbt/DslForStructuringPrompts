""" Ce fichier permet d'evaluer les prompts générés pour certaines instances pour l'évaluation B
(evaluation de la qualité des réponses du llm) en comparant les prompts générés avec les prompts 
classiques(sans passer par notre solution).
Nous avons choisi 5 instances pour cette évaluation : SecuriteReseau, RomainVersEntier, FrequenceMots, RecetteVegetarienne et ResumeArticle.
Pour chaque instance, nous générons deux prompts : le prompt généré par notre solution et le prompt classique (sans passer par notre solution). 
Ensuite, nous envoyons ces prompts au llm et nous enregistrons les réponses dans le dossier reponses/nom_instance/prompt_version_essai.txt."""

import json
import time
from pathlib import Path

from llm import appeler_llm
from outils import valeurs_par_defaut
from template import InstantiateTemplate

# 5 essais par prompt, car le LLM (température 0.7) ne répond pas toujours pareil
NB_ESSAIS = 5
# Pause en secondes entre deux appels, pour respecter les limites de l'offre gratuite de Groq
PAUSE = 3
INSTANCES_EVALUATION_B = ["SecuriteReseau", "RomainVersEntier",
                          "FrequenceMots", "RecetteVegetarienne", "ResumeArticle"]
# Types de fichiers joints envoyables comme texte : gpt-oss-120b ne lit pas les images ni l'audio
TYPES_LISIBLES = ["Text", "Code", "Document"]

def main():
    for fichier in sorted(Path("prompts_finaux").glob("*.txt")):
        nom = fichier.stem
        if nom not in INSTANCES_EVALUATION_B:
            continue
        spec = json.loads((Path("meta_prompts") / f"{nom}.json").read_text(encoding="utf-8"))
        fichier_valeurs = Path("valeurs") / f"{nom}.json"
        # D'abord les valeurs par défaut du modèle, puis celles de valeurs/<nom>.json si le fichier existe
        valeurs = valeurs_par_defaut(spec)
        if fichier_valeurs.exists():
            valeurs.update(json.loads(fichier_valeurs.read_text(encoding="utf-8")))

        # Les fichiers joints sont ajoutés à la fin des DEUX prompts, pour que la comparaison reste juste
        pieces_jointes = ""
        for joint in spec.get("Inputs", []):
            if not isinstance(joint, dict) or not joint.get("path"):
                continue
            if joint["type"] not in TYPES_LISIBLES:
                print(f"Attention : {joint['name']} ({joint['type']}) ne peut pas etre envoye a un modele texte, il est ignore")
                continue
            contenu = Path(joint["path"]).read_text(encoding="utf-8")
            pieces_jointes += (f"\n\n--- Fichier joint : {joint['name']} ---\n"
                               f"{contenu}\n--- Fin du fichier joint ---")

        # Structuré : prompt final rédigé par le LLM 1. Classique : la tâche seule, sans notre DSL
        prompts = {
            "structure": InstantiateTemplate(fichier.read_text(encoding="utf-8"), valeurs) + pieces_jointes,
            "classique": InstantiateTemplate(spec["Task"], valeurs) + pieces_jointes,
        }
        # Enregistrement des prompts et generation des reponses du llm pour chaque prompt
        # Nous génerons 5 réponses pour chaque prompt afin d'avoir une meilleure évaluation de la qualité des réponses du llm.
        dossier = Path("reponses") / nom
        dossier.mkdir(parents=True, exist_ok=True)
        for version, prompt in prompts.items():
            (dossier / f"prompt_{version}.txt").write_text(prompt, encoding="utf-8")
            for essai in range(1, NB_ESSAIS + 1):
                sortie = dossier / f"{version}_{essai}.txt"
                # Une réponse déjà enregistrée est gardée : on peut relancer le script après une erreur
                if sortie.exists():
                    continue
                print(f"{nom} / {version} / essai {essai}...")
                sortie.write_text(appeler_llm(prompt), encoding="utf-8")
                time.sleep(PAUSE)
    print("Toutes les reponses sont dans le dossier reponses/")


if __name__ == "__main__":
    main()
