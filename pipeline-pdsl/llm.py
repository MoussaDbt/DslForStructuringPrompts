# Point d'accès unique au LLM : tous les scripts passent par appeler_llm().
import os
import time
from openai import OpenAI

# Groq suit le format de l'API OpenAI : on utilise la bibliothèque openai avec l'adresse de Groq.
# La clé est lue dans la variable d'environnement GROQ_API_KEY, jamais écrite dans le code.
client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

# Un seul modèle pour tout le projet
MODELE = "openai/gpt-oss-120b"


def appeler_llm(prompt, temperature=0.7):
    """ Cette fonction permet d'appeler le llm avec le prompt fourni.
    Plusieurs essais sont effectués afin d'eviter les erreurs
    si le llm ne répond pas aprés 5 essais, une exception est levée sinon
    on retourne la réponse des que le llm répond."""
    for essai in range(5):
        try:
            reponse = client.chat.completions.create(
                model=MODELE,
                # Un seul message utilisateur : nos prompts sont en un seul tour (single-turn)
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            return reponse.choices[0].message.content
        # Erreur 429 (trop de requêtes) ou problème réseau : on attend 20 s puis on réessaie
        except Exception as erreur:
            print(f"Erreur (essai {essai + 1}/5) : {erreur}")
            time.sleep(20)
    raise RuntimeError("Le LLM ne repond pas apres 5 essais")
