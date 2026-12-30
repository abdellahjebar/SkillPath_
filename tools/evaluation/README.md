# Outils d'évaluation (pilote)

Deux scripts qui servent à mesurer l'extraction de compétences sur le jeu annoté à la main.

## `pilote_extraction.py`

Compare un repérage de termes simple (libellé et alias FR/EN du référentiel, mot entier)
aux annotations d'une personne. Calcule précision, rappel et F1 par paire (phrase, compétence).

    python pilote_extraction.py annotations_A2.csv competences_annotables.csv

Sorties : `pilote_resultats.csv` et `pilote_erreurs.csv` (identifiants et libellés de
compétences seulement, aucun texte d'offre).

## `comparer_annotations.py`

Compare les annotations de deux personnes (accord entre annotateurs).

    python comparer_annotations.py annotations_A1.csv annotations_A2.csv

Sortie : `comparaison_annotations.csv`, identifiants seulement.

## À respecter (ADR-011)

- Les feuilles d'annotation contiennent le texte des offres : elles restent dans le stockage
  privé et ne sont **jamais** versionnées (`*_PRIVE.csv` et `*_PRIVE.xlsx` sont ignorés).
- Ces scripts ne recopient jamais la colonne `phrase` dans leurs sorties.

## Limites

- C'est une base de comparaison, pas l'extracteur du lot 8.
- Un pilote sur un petit lot annoté par une seule personne n'est **pas** un résultat validé.
- Le lot sur lequel on règle des paramètres (développement) ne doit pas servir à la mesure
  finale : celle-ci se fait sur le sous-ensemble de test, tiré sans filtre sur les compétences.
