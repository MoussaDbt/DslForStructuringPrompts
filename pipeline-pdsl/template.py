import pystache
import re


def InstantiateTemplate(template, valeurs=None, variables_modele=None):
    """ La fonction suivante permet d'instancier un template en utilisant les valeurs fournies par l'utilisateur, sinon demande les valeurs à l'utilisateur. 
    Elle utilise la bibliothèque pystache pour effectuer le rendu du template avec les variables fournies."""
    noms = re.findall(r"\{{2}\s*(\w+)\s*\}{2}", template)
    variables = {}
    for nom in noms:
        if nom not in variables:
            if valeurs is not None and valeurs.get(nom) is not None:
                variables[nom] = valeurs[nom]
            else:
                info = {}
                for v in (variables_modele or []):
                    if v["name"] == nom:
                        info = v
                        break
                question = f"Entrez la valeur pour {nom}"
                if info.get("description"):
                    question += f" avec la description suivante: ({info['description']})"
                if info.get("default") is not None:
                    question += f". Si vous n'entrez rien, la valeur par défaut suivante sera utilisée: [defaut : {info['default']}]"
                reponse = input(question + ": ")
                if reponse == "" and info.get("default") is not None:
                    reponse = info["default"]
                variables[nom] = reponse
    renderer = pystache.Renderer(escape=lambda texte: texte)
    return renderer.render(template, variables)


if __name__ == "__main__":
    """ Permet d'exécuter le fichier en ligne de commande en lui passant en argument le prompt et le meta-prompt
    qui contient les variables mustaches et leurs descriptions."""
    import sys
    import json
    variables_modele = None
    if len(sys.argv) > 2:
        with open(sys.argv[2], encoding="utf-8") as f:
            variables_modele = json.load(f).get("MustacheInputs")
    with open(sys.argv[1], encoding="utf-8") as f:
        print(InstantiateTemplate(f.read(), variables_modele=variables_modele))
