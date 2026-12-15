# StratiRAC « Drone » — équipe A6

Dépôt de travail de l'équipe : une fiche par pôle, les décisions de chaque mois au format YAML et un contrôle automatique de cohérence entre les pôles.

Vous êtes une IA ? Lisez d'abord [AGENTS.md](AGENTS.md).

## Organisation
```
poles/                  fiches de synthèse : rôle, décisions, règles chiffrées, informations à échanger
  00_matrice_echanges.md   qui a besoin de quoi, venant de qui (tableau vu en cours)
donnees/parametres.yaml  règles et catalogues du jeu (produits, capacités, délais, actions…)
decisions/
  _modele/               un fichier vierge par pôle
  mois-02/               décisions du mois 2 (février), un fichier par pôle + RAPPORT_coherence.md
outils/coherence.py      contrôle de cohérence
```

## Déroulé de chaque mois (avant la période 1)
1. **Créer le dossier du mois** : copier `decisions/_modele/` vers `decisions/mois-XX/` (XX sur deux chiffres). Une seule personne s'en charge.
2. **Chaque pôle remplit son fichier** (`commercial.yaml`, `production.yaml`…). Ça se fait directement sur GitHub : ouvrir le fichier, cliquer sur le crayon, puis « Commit changes ». On commence par les informations attendues par les autres pôles (voir [la matrice](poles/00_matrice_echanges.md)) : ventes prévues, temps d'ouverture, budget restant.
3. **Contrôle automatique** : à chaque modification, l'onglet **Actions** lance `coherence.py` et affiche le rapport dans le résumé de l'exécution.
4. **Corriger les points 🔴 bloquants**, arbitrer les points 🟠 (DG), puis passer chaque fichier en `statut: valide`.
5. **Saisie unique** dans StratiRAC, à partir des fichiers validés.

Les noms d'actions (qualité, environnement, maintenance, hygiène et sécurité) doivent reprendre ceux de `donnees/parametres.yaml`. Le script en déduit les coûts et les heures consommées.

## Ce que vérifie `coherence.py`
- **Complétude** : champs non remplis, fichiers encore en brouillon.
- **Limites du jeu** : 3 actions qualité, 3 actions environnement, 3 actions de maintenance et 5 actions H&S par mois ; un thème R&D par produit ; pas de doublon d'action qualité sur un même produit.
- **Heures** : opérateurs réellement au travail (encadrement, postes), temps net par niveau (avec le temps pris par la qualité, la sécurité, la maintenance et les pannes) comparé au plan de production, avec le report du niveau 3 vers les niveaux 2 et 1.
- **Production et ventes** : risques de rupture, accord entre les ventes du Commercial et celles de la Production, surstock, matières suffisantes, délais de livraison des fournisseurs.
- **Prix** : prix inférieur au coût variable de production.
- **Calendrier** : Export avant avril, Orion sur le Web, actions H&S obligatoires avant fin mars, taxe environnement du trimestre.
- **Argent** : budget R&D (techniciens R&D) utilisé ou perdu, budgets du trimestre (Contrôle de gestion), immobilisations prévues par les pôles mais absentes du plan de la Finance, trésorerie de fin de mois, endettement.
- **Veille** : « État des innovations » commandé chaque mois (surveillance des concurrents ; pas obligatoire pour déposer un brevet).

Les calculs d'heures sont des **estimations** tirées des guides, pas le moteur du jeu. Une valeur de jeu différente l'emporte toujours.

## Lancer le contrôle sur son ordinateur
```
pip install -r requirements.txt
python outils/coherence.py            # dernier mois
python outils/coherence.py mois-02    # un mois précis
```

## Liens
- Documents officiels du jeu : à garder en local (non publiés ici).
- Fiche de décision du pôle Progrès (février) : https://claude.ai/artifact/DuGdxUkkXc7GxHsyXYJ5Lr (page privée tant qu'elle n'est pas partagée)
