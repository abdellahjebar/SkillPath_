"""
Compare les annotations de deux personnes sur les mêmes phrases (lot 15, première tâche).

Usage :  python comparer_annotations.py annotations_A1.csv annotations_A2.csv

Chaque fichier suit la feuille d'annotation (séparateur « ; », UTF-8) : une ligne par
compétence trouvée dans une phrase, une ligne à competence_id vide pour une phrase sans
compétence. Colonnes lues : unite_id, competence_id, mention_citee.
Une compétence absente de la liste (competence_id vide mais mention_citee remplie) est
comparée d'après le texte de la mention, en minuscules.

Écrit comparaison_annotations.csv : uniquement des IDENTIFIANTS (aucune phrase), donc partageable.
La colonne « phrase » des feuilles n'est JAMAIS lue ni recopiée.
"""
import csv
import sys
from collections import defaultdict


def lire(chemin):
    par_unite = defaultdict(set)
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            u = (r.get("unite_id") or "").strip()
            if not u:
                continue
            par_unite[u]  # crée l'unité même sans compétence
            cid = (r.get("competence_id") or "").strip()
            mention = (r.get("mention_citee") or "").strip().lower()
            if cid:
                par_unite[u].add(cid)
            elif mention:
                par_unite[u].add("mention:" + mention)
    return par_unite


def kappa(a, b):
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pa1, pb1 = sum(a) / n, sum(b) / n
    pe = pa1 * pb1 + (1 - pa1) * (1 - pb1)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def main(fa, fb):
    A, B = lire(fa), lire(fb)
    unites = sorted(set(A) | set(B), key=lambda x: (len(x), x))
    manque = [u for u in unites if u not in A or u not in B]
    commun = [u for u in unites if u in A and u in B]
    lignes, accord = [], 0
    vp = fp = fn = 0
    bin_a, bin_b = [], []
    for u in commun:
        a, b = A[u], B[u]
        ok = a == b
        accord += ok
        vp += len(a & b)
        fp += len(b - a)
        fn += len(a - b)
        bin_a.append(1 if a else 0)
        bin_b.append(1 if b else 0)
        lignes.append([u, len(a), len(b), "oui" if ok else "non",
                       ";".join(sorted(a - b)), ";".join(sorted(b - a))])
    with open("comparaison_annotations.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["unite_id", "nb_A1", "nb_A2", "accord_exact", "seulement_A1", "seulement_A2"])
        w.writerows(lignes)
    n = len(commun)
    print(f"Unités comparées : {n}" + (f" (absentes d'un des deux fichiers : {', '.join(manque)})" if manque else ""))
    if n:
        print(f"Unités avec exactement les mêmes compétences : {accord}/{n} ({100 * accord / n:.0f} %)")
        print(f"Accord « y a-t-il au moins une compétence ? » : kappa = {kappa(bin_a, bin_b):.2f}")
        tot = vp + fp + fn
        print(f"Mentions : en commun {vp}, seulement A1 {fn}, seulement A2 {fp}"
              + (f", recouvrement (Jaccard) {vp / tot:.2f}" if tot else ""))
    print("Détail par unité (identifiants seulement) : comparaison_annotations.csv")
    print("Attention : avec peu d'unités, ces chiffres sont indicatifs. Regardez surtout")
    print("les unités en désaccord, pour corriger le guide.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
