import pystache
import re

template = """
Tu es un expert en {{domain}}.

Ta mission est de présenter {{subject}}.

Contraintes :
- Limiter la réponse à {{max_words}} mots.
- Utiliser un langage {{style}}.
"""

variables = {}

def InstantiateTemplate(template):
    variables= re.findall(r"\{{2}\s*(\w+)\s*\}{2}", template)
    for variable in variables:
        variables[variable]= input(f"Entrez la valeur pour {variable}: ")
    return pystache.render(template, variables)
final_prompt = InstantiateTemplate(template)
print(final_prompt)