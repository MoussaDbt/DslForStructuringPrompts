# Fonctions partagées par verifier_structure.py, executer.py et evaluer_reponses.py.
import re
import unicodedata

# Mots ignorés dans les comparaisons, car ils n'apportent pas de sens
MOTS_VIDES = {
    "le", "la", "les", "un", "une", "des", "de", "du", "d", "l", "a", "au", "aux",
    "et", "ou", "en", "pour", "par", "sur", "dans", "avec", "sans", "que", "qui",
    "ce", "cet", "cette", "ces", "son", "sa", "ses", "leur", "leurs", "chaque",
    "est", "sont", "the", "of", "and", "to", "in",
}

# Mots qui montrent qu'un format de sortie est mentionné dans le prompt final
MOTS_FORMAT = {
    "Text": ["texte", "text"],
    "Code": ["code"],
    "Image": ["image"],
    "Document": ["document"],
    "Video": ["video"],
    "Audio": ["audio"],
}

def normaliser(texte):
    """ Cette fonction permet de normaliser un texte en supprimant les accents, les caractères spéciaux et en le mettant en minuscules."""
    # œ et æ ne sont pas décomposés par NFD : sans cette ligne, « bœuf » ne correspondrait jamais à « boeuf »
    texte = texte.replace("œ", "oe").replace("Œ", "OE").replace("æ", "ae").replace("Æ", "AE")
    # Retire les accents : le DSL écrit « securite », le LLM écrit « sécurité »
    texte = unicodedata.normalize("NFD", texte)
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    texte = texte.lower()
    # On garde { } et _ pour reconnaître les variables {{nom_variable}}
    return re.sub(r"[^a-z0-9{}_]+", " ", texte)


def mots_importants(texte):
    """ cette fonction permet de récupérer les mots importants d'un texte en supprimant les mots vides du texte."""
    return [m for m in normaliser(texte).split() if m not in MOTS_VIDES and len(m) > 1]


def placeholders(texte):
    """Cette fonction permet de récupérer les variables mustaches d'un texte."""
    return sorted(set(re.findall(r"\{{2}\s*(\w+)\s*\}{2}", texte)))


def elements_du_modele(spec):
    """Liste (categorie, texte) de tous les elements du modele presents dans le JSON."""

    elements = [("Tache", spec["Task"])]
    # Un fichier joint doit être cité dans le prompt final, par exemple « l'article joint »
    for fichier in spec.get("Inputs", []):
        if isinstance(fichier, dict):
            elements.append(("Fichier joint", fichier["name"]))
    for contrainte in spec.get("Constraints", []):
        elements.append(("Contrainte", contrainte))
    for technique in spec.get("PromptTechniques", []):
        type_technique = technique["type"]
        if type_technique == "Persona":
            elements.append(("Persona", technique["role"]))
        elif type_technique == "ContextManager":
            if technique.get("context"):
                elements.append(("ContextManager : contexte", technique["context"]))
            for item in technique.get("include_items", []):
                elements.append(("ContextManager : inclus", item))
            for item in technique.get("exclude_items", []):
                elements.append(("ContextManager : exclus", item))
        elif type_technique == "ChainOfThought":
            elements.append(("ChainOfThought", technique["reasoning_cue"]))
        elif type_technique == "PlanSolve":
            elements.append(("PlanSolve", technique["plan"]))
        elif type_technique == "FewShot":
            for exemple in technique.get("Exemples", []):
                elements.append(("FewShot : exemple", exemple))
    return elements


def valeurs_par_defaut(spec):
    """Valeurs par defaut des variables Mustache declarees dans le modele."""
    # Seules les variables qui ont une valeur par défaut sont retournées
    return {v["name"]: v["default"] for v in spec.get("MustacheInputs", []) if v.get("default") is not None}
