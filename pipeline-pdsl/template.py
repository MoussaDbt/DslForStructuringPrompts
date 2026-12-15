import pystache
import re


def InstantiateTemplate(template, valeurs=None, variables_modele=None):
    noms = re.findall(r"\{{2}\s*(\w+)\s*\}{2}", template)
    variables = {}
    for nom in noms:
        if nom not in variables:
            if valeurs is not None:
                variables[nom] = valeurs[nom]
            else:
                info = {v["name"]: v for v in (variables_modele or [])}.get(nom, {})
                question = f"Entrez la valeur pour {nom}"
                if info.get("description"):
                    question += f" ({info['description']})"
                if info.get("default") is not None:
                    question += f" [defaut : {info['default']}]"
                reponse = input(question + ": ")
                if reponse == "" and info.get("default") is not None:
                    reponse = info["default"]
                variables[nom] = reponse
    renderer = pystache.Renderer(escape=lambda texte: texte)
    return renderer.render(template, variables)


if __name__ == "__main__":
    import sys
    import json
    variables_modele = None
    if len(sys.argv) > 2:
        with open(sys.argv[2], encoding="utf-8") as f:
            variables_modele = json.load(f).get("MustacheInputs")
    with open(sys.argv[1], encoding="utf-8") as f:
        print(InstantiateTemplate(f.read(), variables_modele=variables_modele))
