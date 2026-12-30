"""
Mini-démo SkillPath Audit : tableau de voisinages offres x compétences
avec EmbeddingGemma et la similarité cosinus (piste proposée par M. Donati).

Usage :
    pip install sentence-transformers pandas
    python demo_embeddings.py              # dimension 768 (défaut)
    python demo_embeddings.py --dim 512    # dimension 512, comme dans le mail du prof
    python demo_embeddings.py --seuil 0.5  # change le seuil de détection

Le modèle google/embeddinggemma-300m est "gated" sur Hugging Face :
1. créer un compte sur huggingface.co
2. accepter la licence sur la page du modèle
3. se connecter : huggingface-cli login
"""
import argparse
import csv
import re
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

DOSSIER = Path(__file__).parent


def lire_csv(nom, colonne):
    with open(DOSSIER / nom, encoding="utf-8") as f:
        return [(ligne["id"], ligne[colonne]) for ligne in csv.DictReader(f)]


def decouper_phrases(texte):
    """Découpage simple d'une offre en phrases."""
    morceaux = re.split(r"(?<=[.!?])\s+|\n+", texte)
    return [m.strip() for m in morceaux if len(m.strip()) > 15]


def normaliser(m):
    return m / np.linalg.norm(m, axis=1, keepdims=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dim", type=int, default=768, choices=[128, 256, 512, 768])
    p.add_argument("--seuil", type=float, default=0.45)
    p.add_argument("--top", type=int, default=3)
    args = p.parse_args()

    # truncate_dim applique la réduction Matryoshka (768 -> 512, etc.)
    modele = SentenceTransformer("google/embeddinggemma-300m", truncate_dim=args.dim)

    competences = lire_csv("competences.csv", "competence")
    offres = lire_csv("offres_exemple.csv", "texte")

    # 1. Compétences -> vecteurs
    noms = [c[1] for c in competences]
    vec_comp = normaliser(modele.encode_document(noms))

    print(f"Dimension des vecteurs : {vec_comp.shape[1]}  |  seuil : {args.seuil}\n")

    # 2. Pour chaque offre : phrases -> vecteurs -> cosinus avec chaque compétence
    lignes_csv = []
    for id_offre, texte in offres:
        phrases = decouper_phrases(texte)
        vec_phr = normaliser(modele.encode_query(phrases))
        sim = vec_phr @ vec_comp.T  # cosinus car vecteurs normalisés

        # score d'une compétence pour l'offre = meilleure phrase
        meilleur = sim.max(axis=0)
        phrase_pour = sim.argmax(axis=0)
        ordre = np.argsort(-meilleur)

        print(f"=== Offre {id_offre} ===")
        for rang, j in enumerate(ordre[: args.top], start=1):
            marque = "OUI" if meilleur[j] >= args.seuil else "non"
            print(f"  {rang}. {noms[j]:<45} cos={meilleur[j]:.2f}  [{marque}]")
            print(f"       phrase : {phrases[phrase_pour[j]][:90]}")
        print()

        for j in range(len(noms)):
            lignes_csv.append(
                [id_offre, noms[j], round(float(meilleur[j]), 4),
                 int(meilleur[j] >= args.seuil), phrases[phrase_pour[j]]]
            )

    sortie = DOSSIER / f"voisinages_{args.dim}.csv"
    with open(sortie, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["offre", "competence", "cosinus", "detectee", "phrase"])
        w.writerows(lignes_csv)
    print(f"Tableau complet écrit dans {sortie.name}")


if __name__ == "__main__":
    main()
