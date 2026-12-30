# Mini-démo : embeddings (EmbeddingGemma) pour SkillPath Audit

Ce que fait le script : transforme 10 compétences et 3 offres (fictives) en vecteurs,
calcule la similarité cosinus entre chaque phrase d'offre et chaque compétence, et
affiche pour chaque offre les compétences les plus proches. C'est le "tableau des
voisinages" demandé par M. Donati.

## Lancer

    pip install sentence-transformers pandas
    huggingface-cli login          # compte gratuit + accepter la licence du modèle
    python demo_embeddings.py --dim 512

Résultats : affichage dans le terminal + fichier `voisinages_512.csv`.

## À regarder pendant la démo

- Une offre qui dit "daily, sprint planning, rétrospective" est-elle proche de
  "méthodes agiles (Scrum)" alors que le mot Scrum n'apparaît pas ? (synonymes)
- Une offre qui dit "conteneuriserez" est-elle proche de "Docker" ?
- Le seuil (--seuil) : à quel niveau de cosinus les faux positifs apparaissent-ils ?
- Différence 768 vs 512 dimensions : lancer les deux et comparer.

## Limites (à dire honnêtement au prof)

- Les offres et compétences sont **fictives** : rien n'est encore mesuré sur de vraies offres.
- Le seuil par défaut (0.45) est un point de départ arbitraire, à fixer sur le jeu annoté.
- Un cosinus élevé indique une proximité de sens, pas une preuve que la compétence est exigée.

## Prochaines étapes

1. Remplacer les compétences par la liste du prof et un sous-ensemble d'ESCO.
2. Remplacer les offres fictives par de vraies offres collectées.
3. Mesurer précision/rappel sur le jeu annoté, comparer à une recherche de mots-clés.
