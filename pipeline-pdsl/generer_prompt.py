# Le LLM 1 transforme chaque méta-prompt JSON (produit par EGL) en prompt final.
# Le prompt final garde les variables {{...}} : c'est un template réutilisable.
import json
from pathlib import Path

from llm import appeler_llm

# Instruction fixe placée avant le JSON. Les règles 2 et 3 sont essentielles :
# sans elles, le LLM ajoutait des exigences et remplaçait les variables
INSTRUCTION = """Tu es un expert en prompt engineering.
On te donne la specification d'un prompt au format JSON. Elle a ete produite a partir d'un modele ecrit dans notre DSL.

Redige le prompt final en francais, en texte clair, pret a etre envoye a un LLM.

Regles :
1. Integre TOUS les elements de la specification : la tache, chaque contrainte, chaque technique de prompt avec toutes ses valeurs, chaque exemple et le format de sortie.
2. Garde le sens exact de chaque element. Ne retire rien et n'ajoute pas de nouvelle exigence.
3. Garde les variables de la forme {{nom}} exactement telles quelles. Ne les remplace pas et ne les traduis pas.
4. N'execute pas la tache. Ecris seulement le prompt.
5. Reponds uniquement avec le texte du prompt, sans introduction ni commentaire.

Signification des techniques :
- Persona : le LLM doit adopter ce role.
- ContextManager : limiter la reponse au contexte donne, traiter les elements de include_items, ignorer ceux de exclude_items.
- ChainOfThought : demander au LLM de raisonner etape par etape, avec l'indication donnee dans reasoning_cue.
- PlanSolve : demander au LLM de suivre ce plan avant de repondre.
- FewShot : donner les exemples tels quels comme modeles de reponse.

Signification des entrees :
- Inputs : fichiers joints qui seront envoyes avec le prompt (document, image, audio...). Fais-y reference par leur nom, par exemple "l'article joint", sans inventer leur contenu.
- MustacheInputs : variables du template. Garde chaque {{nom}} tel quel dans le prompt. La description sert seulement a comprendre a quoi sert la variable.

Specification JSON :
"""


def main():
    Path("prompts_finaux").mkdir(exist_ok=True)
    for fichier in sorted(Path("meta_prompts").glob("*.json")):
        specification = json.loads(fichier.read_text(encoding="utf-8"))
        # Méta-prompt = instruction + spécification JSON
        meta_prompt = INSTRUCTION + json.dumps(specification, ensure_ascii=False, indent=2)
        sortie = Path("prompts_finaux") / f"{fichier.stem}.txt"
        # Un prompt déjà généré n'est pas refait : supprimer le .txt pour le régénérer
        if sortie.exists():
            continue
        print(f"Generation du prompt final pour {fichier.stem}...")
        # Température 0 : résultat stable et reproductible
        prompt_final = appeler_llm(meta_prompt, temperature=0)
        sortie.write_text(prompt_final.strip(), encoding="utf-8")
        


if __name__ == "__main__":
    main()
