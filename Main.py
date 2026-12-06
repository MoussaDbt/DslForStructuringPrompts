import json 
from openai import OpenAI
import os
from pathlib import Path

input_folder = Path("meta_prompts")
output_folder = Path("prompt_finaux")


with open("meta_prompts/P21_AnimationStopMotion.json") as f:
    prompt = json.load(f)


client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

response = client.responses.create(
   input=(
               "Tu es un expert en ingénierie des prompts."
               "Analyse le fichier JSON fournit afin d'extraire les informations pertinentes et rédige un prompt optimal pour un llm."
               "Assure toi de respecter les objectifs et contraintes spécifiés dans le fichier JSON ci dessous." 
               "Formule le prompt de maniére claire pour optimiser la performance du llm"
               "Préserve les variables mustaches si elles sont présentes ."
               "Retourne uniquement le prompt en francais sans explication et commentaire.\n"
               + json.dumps(prompt)
               ),
    model="openai/gpt-oss-120b",
)
print(response.output_text)
with open("prompts_finaux/P21_AnimationStopMotion.txt", "w") as f:
    f.write(response.output_text)