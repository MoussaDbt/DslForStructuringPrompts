import json
import sys

import solution

valeurs = json.loads(sys.argv[1])
fonction = getattr(solution, valeurs["nom_fonction"], None)

cas = [
    (("Le chat et le chien. Le chat dort.", 2), [("chat", 2), ("chien", 1)]),
    (("Bonjour bonjour BONJOUR monde", 1), [("bonjour", 3)]),
    (("Pomme, poire! Pomme? Poire; pomme.", 2), [("pomme", 3), ("poire", 2)]),
    (("un un un deux deux de de de de", 1), [("deux", 2)]),
    (("zebre abeille zebre abeille lion", 3), [("abeille", 2), ("zebre", 2), ("lion", 1)]),
    (("été été café", 2), [("été", 2), ("café", 1)]),
    (("arbre arbre", 5), [("arbre", 2)]),
    (("", 3), []),
]

reussis = 0
total = len(cas)

if fonction is not None:
    for (texte, n), attendu in cas:
        try:
            resultat = [tuple(x) for x in fonction(texte, n)]
            if resultat == attendu:
                reussis += 1
        except Exception:
            pass

print(f"SCORE {reussis}/{total}")
