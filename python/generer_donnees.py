"""Génère des données biomédicales FICTIVES pour le projet MongoDB + Neo4j.

Aucune donnée réelle : tous les noms sont inventés.
Résultat : 4 fichiers JSON dans le dossier data/.
"""
import json
import os
import random

random.seed(42)  # même résultat à chaque exécution

NB_MALADIES = 100
NB_SYMPTOMES = 150
NB_MEDICAMENTS = 150
NB_CLASSES = 20
NB_SOURCES = 80
NB_INTERACTIONS = 600  # total documents = 100+150+150+520 = 920 -> on ajoute des marges ci-dessous

GRAVITES = ["faible", "moderee", "elevee"]


def source_aleatoire():
    """Une source fictive, imbriquée dans chaque fiche."""
    num = random.randint(1, NB_SOURCES)
    return {
        "source_id": f"SRC{num:03d}",
        "titre": f"Source fictive {num}",
        "annee": random.randint(2015, 2026),
    }


def generer():
    symptomes = [
        {
            "symptome_id": f"SYM{i:03d}",
            "nom": f"Symptome {i}",
            "zone_corps": random.choice(["tete", "thorax", "abdomen", "membres", "peau"]),
            "source": source_aleatoire(),
        }
        for i in range(1, NB_SYMPTOMES + 1)
    ]

    maladies = [
        {
            "maladie_id": f"MAL{i:03d}",
            "nom": f"Maladie {i}",
            "categorie": random.choice(["infectieuse", "chronique", "inflammatoire", "metabolique"]),
            # référence : liste d'identifiants de symptômes
            "symptomes": [
                f"SYM{n:03d}"
                for n in random.sample(range(1, NB_SYMPTOMES + 1), random.randint(3, 6))
            ],
            "source": source_aleatoire(),
        }
        for i in range(1, NB_MALADIES + 1)
    ]

    medicaments = [
        {
            "medicament_id": f"MED{i:03d}",
            "nom": f"Medicament {i}",
            "classe": f"CLS{random.randint(1, NB_CLASSES):02d}",
            # référence : liste d'identifiants de maladies traitées
            "traite": [
                f"MAL{n:03d}"
                for n in random.sample(range(1, NB_MALADIES + 1), random.randint(1, 4))
            ],
            "source": source_aleatoire(),
        }
        for i in range(1, NB_MEDICAMENTS + 1)
    ]

    interactions = []
    paires = set()
    while len(interactions) < NB_INTERACTIONS:
        a, b = random.sample(range(1, NB_MEDICAMENTS + 1), 2)
        cle = tuple(sorted((a, b)))
        if cle in paires:
            continue  # pas de doublon de paire
        paires.add(cle)
        interactions.append(
            {
                "interaction_id": f"INT{len(interactions) + 1:04d}",
                "medicament_a": f"MED{cle[0]:03d}",
                "medicament_b": f"MED{cle[1]:03d}",
                "gravite": random.choice(GRAVITES),
                "description": "Interaction fictive a but pedagogique.",
                "source": source_aleatoire(),
            }
        )

    return {
        "symptomes": symptomes,
        "maladies": maladies,
        "medicaments": medicaments,
        "interactions": interactions,
    }


def main():
    os.makedirs("data", exist_ok=True)
    donnees = generer()
    total = 0
    for nom, docs in donnees.items():
        chemin = os.path.join("data", f"{nom}.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(docs, f, ensure_ascii=False, indent=2)
        print(f"{chemin} : {len(docs)} documents")
        total += len(docs)
    print(f"Total : {total} documents")


if __name__ == "__main__":
    main()