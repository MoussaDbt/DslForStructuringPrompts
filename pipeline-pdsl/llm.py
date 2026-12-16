import os
import time
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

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
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            return reponse.choices[0].message.content
        except Exception as erreur:
            print(f"Erreur (essai {essai + 1}/5) : {erreur}")
            time.sleep(20)
    raise RuntimeError("Le LLM ne repond pas apres 5 essais")
