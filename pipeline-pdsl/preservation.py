# Évaluation A2 : compare le sens du méta-prompt JSON et du prompt final avec BERTScore.
# Rappel = ce que le LLM a gardé du modèle ; précision = ce qu'il a ajouté.
import json
from bert_score import BERTScorer
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def jsonValues_to_string(data, json_string=""):
    """
    Convertit les valeurs d'un fichier JSON en une chaîne de caractères.

    Args:
        data (dict): les données JSON.

    Returns:
        str: les valeurs du fichier JSON concaténées en une seule chaîne.
    """
    for key, value in data.items():
        # type, path et default sont exclus : ils n'ont pas à apparaître dans le prompt final
        # (une valeur par défaut n'est jamais écrite dans un template)
        if key not in ("type", "path", "default"):
            if isinstance(value, str):
                json_string+= f"\n{value}"
            elif isinstance(value,dict):
                json_string += jsonValues_to_string(value)
            elif isinstance(value,list):
                for item in value:
                    if isinstance(item,dict):
                        json_string += jsonValues_to_string(item)
                    elif isinstance(item,str):
                        json_string += f"\n{item}"
    return json_string


input_folder = Path("meta_prompts")
output_folder = Path("prompts_finaux")
StructurePreservationFolder = Path("resultats") 
StructurePreservationFolder.mkdir(parents=True, exist_ok=True)

references = []
candidates = []
names = []

def SaveMPromptsAndFPrompts():
    """ 
    Cette fonction parcourt tous les fichiers JSON dans le dossier d'entrée, 
    lit les valeurs de chaque fichier JSON et les convertit en une chaîne de caractères. 
    Ensuite, elle lit le fichier candidat correspondant dans le dossier de sortie et ajoute les références et les candidats aux listes respectives. 
    Si le fichier candidat n'existe pas, un message est affiché. 
    """ 
    for file in input_folder.glob("*.json"):

        candidate_file = output_folder / f"{file.stem}.txt"

        if candidate_file.exists():
            with open(file, "r", encoding="utf8") as f:
                data = json.load(f)
            reference = jsonValues_to_string(data)
            references.append(reference)

            with open(candidate_file, "r", encoding="utf8") as f:
                candidate = f.read()
            candidates.append(candidate)
            names.append(file.stem)

        else:
            print(f"Le fichier {candidate_file} n'existe pas.")    

SaveMPromptsAndFPrompts()
print(f"Number of references: {len(references)}")
print(f"Number of candidates: {len(candidates)}")


# BERT multilingue, car les textes sont en français. Le modèle (~700 Mo) est téléchargé au premier lancement
scorer = BERTScorer(model_type='bert-base-multilingual-cased')
# Les scores descendent rarement sous 0,6 : les comparer entre eux plutôt que les lire comme des pourcentages
P, R, F1 = scorer.score(candidates, references)
print(f"BERTScore Precision: {P.mean():.4f}, Recall: {R.mean():.4f}, F1: {F1.mean():.4f}")


df = pd.DataFrame({
    "Prompt": names,
    "precision": P.tolist(),
    "recall": R.tolist(),
    "f1": F1.tolist()
})

df.to_csv(StructurePreservationFolder / "BERTScore_results.csv", index=False)
print(df)

#Diagramme en barres pour le rappel
plt.figure(figsize=(20, 6))

plt.bar(df["Prompt"], df["recall"], color='blue')
plt.title("BERTScore Recall for Each Prompt")
plt.xlabel("Prompt")
plt.ylabel("Recall")
plt.xticks(rotation=90)
plt.tight_layout()
plt.savefig(StructurePreservationFolder / "BERTScore_recall.png")
