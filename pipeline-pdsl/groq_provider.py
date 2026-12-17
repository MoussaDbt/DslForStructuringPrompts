# Fournisseur personnalisé pour ChainForge : permet de choisir Groq dans le Prompt Node.
# Le fichier est autonome (pas d'import de llm.py), car ChainForge le copie dans son propre dossier.
import os
import time
from openai import OpenAI
from chainforge.providers import provider

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

# rate_limit="sequential" : les requêtes partent une par une (limites de l'offre gratuite).
# Même température par défaut que llm.py, pour que ChainForge et les scripts restent comparables.
@provider(name="Groq", models=["openai/gpt-oss-120b"], rate_limit="sequential")
def groq_completion(prompt: str, model: str, temperature: float = 0.7, **kwargs) -> str:
    """ Cette fonction permet d'appeler le llm avec le prompt fourni."""
    for essai in range(5):
        try:
            reponse = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            return reponse.choices[0].message.content
        except Exception as erreur:
            print(f"Erreur (essai {essai + 1}/5) : {erreur}")
            time.sleep(20)
    raise RuntimeError("Le LLM ne repond pas apres 5 essais")
