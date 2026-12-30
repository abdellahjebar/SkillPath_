#!/usr/bin/env python3
"""Pilote : repérage de termes (baseline) contre l'annotation manuelle A2.

Usage : python pilote_extraction.py annotations_A2.csv competences_annotables.csv
Entrée annotation : CSV UTF-8, séparateur ';' (colonnes unite_id, phrase_n, phrase,
competence_id, ambigu, secondaire...).  Sortie : pilote_resultats.csv (SANS texte d'offre).
Méthode : une compétence est « trouvée » si un de ses termes (libellé, alias FR/EN)
apparaît dans la phrase comme mot entier. C'est une base de comparaison, pas l'extracteur du lot 8.
"""
import csv, re, sys, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    return ''.join(c for c in s if not unicodedata.combining(c)).lower()

def lire(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))

def termes(ref):
    out = []  # (terme_normalisé, id, sensible_casse, terme_original)
    for r in ref:
        cand = [r['libelle']] + r['alias_fr'].replace('|', ';').split(';') + r['alias_en'].replace('|', ';').split(';')
        for t in {c.strip() for c in cand if c.strip()}:
            if len(t) < 3 and not t.isupper():  # évite les fragments courts
                continue
            if len(t) <= 2:                      # R, C, Go : trop ambigus pour un repérage simple
                continue
            out.append((norm(t), r['id'], t))
    return out

def predire(phrase, T):
    p = norm(phrase); trouves = {}
    for t, i, orig in T:
        if re.search(r'(?<![a-z0-9+#])' + re.escape(t) + r'(?![a-z0-9+#])', p):
            trouves.setdefault(i, orig)
    # concept/outil : on garde tout ; pas de filtrage de spécificité (baseline simple)
    return trouves

def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f

def main(ann, comp):
    A = lire(ann); ref = lire(comp); T = termes(ref)
    src = {r['id']: r['source'] for r in ref}
    phrases = {}; gold = defaultdict(set); ambigu = set()
    for r in A:
        k = (r['unite_id'], r['phrase_n']); phrases[k] = r['phrase']
        cid = (r.get('competence_id') or '').strip()
        if cid:
            gold[k].add(cid)
            if (r.get('ambigu') or '').strip().lower() == 'oui': ambigu.add((k, cid))
    pred = {k: set(predire(ph, T)) for k, ph in phrases.items()}
    def mesurer(filtre=lambda k, c: True, sans_ambigu=False):
        tp = fp = fn = 0
        for k in phrases:
            g = {c for c in gold[k] if filtre(k, c) and not (sans_ambigu and (k, c) in ambigu)}
            p = {c for c in pred[k] if filtre(k, c)}
            tp += len(g & p); fp += len(p - g); fn += len(g - p)
        return tp, fp, fn
    lignes = []
    for nom, filtre, sa in [('toutes les compétences', lambda k, c: True, False),
                            ('sans les mentions ambiguës', lambda k, c: True, True),
                            ('ESCO seulement', lambda k, c: src.get(c) == 'ESCO', False),
                            ('liste locale seulement', lambda k, c: src.get(c) == 'liste_locale', False)]:
        tp, fp, fn = mesurer(filtre, sa); p, r, f = prf(tp, fp, fn)
        lignes.append((nom, tp, fp, fn, round(p, 3), round(r, 3), round(f, 3)))
    nb_off = len({k[0] for k in phrases}); nb_ph = len(phrases)
    print(f"Offres : {nb_off} | phrases : {nb_ph} | mentions annotées (paires) : {sum(len(v) for v in gold.values())}")
    print(f"{'mesure':32}{'TP':>5}{'FP':>6}{'FN':>5}{'préc.':>8}{'rappel':>8}{'F1':>7}")
    for l in lignes: print(f"{l[0]:32}{l[1]:>5}{l[2]:>6}{l[3]:>5}{l[4]:>8}{l[5]:>8}{l[6]:>7}")
    with open('pilote_resultats.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(['mesure', 'TP', 'FP', 'FN', 'precision', 'rappel', 'F1']); w.writerows(lignes)
    lib = {r['id']: r['libelle'] for r in ref}
    with open('pilote_erreurs.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(['unite_id', 'phrase_n', 'type', 'competence_id', 'libelle'])
        for k in phrases:
            for c in sorted(pred[k] - gold[k]): w.writerow([k[0], k[1], 'FAUX POSITIF (trouvé, pas annoté)', c, lib.get(c, '')])
            for c in sorted(gold[k] - pred[k]): w.writerow([k[0], k[1], 'MANQUÉ (annoté, pas trouvé)', c, lib.get(c, '')])
    print("Détails sans texte d'offre : pilote_erreurs.csv, pilote_resultats.csv")

if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
