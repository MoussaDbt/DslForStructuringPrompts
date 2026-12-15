import json
import sys

import solution

valeurs = json.loads(sys.argv[1])
fonction = getattr(solution, valeurs["nom_fonction"], None)

cas = [
    ("I", 1), ("IV", 4), ("IX", 9), ("XIV", 14), ("XL", 40),
    ("XC", 90), ("CD", 400), ("MCMXCIV", 1994), ("MMXXVI", 2026),
    ("xiv", 14), ("mcmxciv", 1994),
]
erreurs_attendues = ["", "ABC", "X1", "XIZ"]

reussis = 0
total = len(cas) + len(erreurs_attendues)

if fonction is not None:
    for entree, attendu in cas:
        try:
            if fonction(entree) == attendu:
                reussis += 1
        except Exception:
            pass
    for entree in erreurs_attendues:
        try:
            fonction(entree)
        except ValueError:
            reussis += 1
        except Exception:
            pass

print(f"SCORE {reussis}/{total}")
