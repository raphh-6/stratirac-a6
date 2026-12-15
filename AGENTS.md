# Guide pour les assistants IA

Ce fichier s'adresse aux IA (Claude, ChatGPT, Copilot, Cursor…) qui consultent ou modifient ce dépôt. Les humains liront plutôt le [README](README.md).

## Contexte
- Jeu d'entreprise **StratiRAC « Drone »** (Strat&Logic), Centrale Lille, semaine du 14 au 18 décembre 2026.
- Équipe **A6** (« A6_Lill au drone »), 7 pôles : DG, Commercial, Production, RH, Progrès (qualité, R&D, environnement), Finance, Contrôle de gestion.
- Chaque mois du jeu se joue en deux temps : **période 1** (décisions) puis **période 2** (production et livraison). Le jeu va du mois 2 au mois 11.
- Calendrier : J1 = mois 2 ; J2 = mois 3 à 5 ; J3 = mois 6 et 7 ; J4 = mois 8 et 9 ; J5 = mois 10 et 11.
- But du dépôt : que chaque pôle écrive ses décisions avant la période 1, et vérifier qu'elles sont **cohérentes entre elles** avant la saisie dans le jeu.
- Langue : **répondre et écrire en français**, sans jargon inutile.

## Où trouver quoi
| Fichier | Rôle |
|---|---|
| `donnees/parametres.yaml` | Règles et catalogues du jeu (produits, capacités, délais, limites, actions qualité, environnement, maintenance, hygiène et sécurité, fournisseurs, situation de janvier). **Source de vérité** pour les calculs. |
| `poles/0X_*.md` | Une fiche par pôle : rôle, décisions, règles chiffrées, informations à échanger. |
| `poles/00_matrice_echanges.md` | Qui a besoin de quelle information, venant de qui. |
| `decisions/_modele/*.yaml` | Fichiers vierges, un par pôle. |
| `decisions/mois-XX/*.yaml` | Décisions du mois XX (deux chiffres). Le dossier le plus récent est le mois en cours. |
| `decisions/mois-XX/RAPPORT_coherence.md` | Rapport produit par le script. Ne pas le modifier à la main. |
| `outils/coherence.py` | Contrôle de cohérence (BLOQUANT / ATTENTION / INFO). |

## Examiner la cohérence d'un mois
1. `pip install -r requirements.txt`, puis `python outils/coherence.py` (dernier mois) ou `python outils/coherence.py mois-02`.
2. Lire le rapport, puis **ajouter votre propre analyse** : le script ne voit pas les arbitrages (produit à prioriser, trésorerie contre gain, risque concurrentiel).
3. Rendre un compte rendu court, classé par gravité, en nommant pour chaque point **le pôle qui doit agir** et la valeur à changer.
4. Sur Windows, lancer Python avec `PYTHONIOENCODING=utf-8` pour éviter les erreurs d'encodage des accents.

## Règles du jeu qui piègent souvent
- **Toujours vérifier le mois en cours** sur le site du jeu (« Cycle 2-1 » = mois 2, période 1) plutôt que de le déduire du calendrier.
- **R&D** : un seul thème (matière, process, emballage) par produit et par mois. Le budget vient des techniciens R&D (5 k€, 10 k€ ou 20 k€ selon le niveau) et **le budget non dépensé est perdu**.
- **Brevet** : 30 k€, amorti sur 10 ans, déposé sur la page **Innovation** (choix « Br. ») le mois qui suit la fin d'une recherche. C'est la première équipe qui dépose qui gagne. L'« État des innovations » (1 k€, livré le mois suivant) **n'est pas obligatoire** pour déposer : il sert à surveiller les concurrents et seul il prouve une contrefaçon. Si une équipe a déjà exploité l'innovation sans brevet, elle est « connue » et le dépôt échoue (guide « Gestion des innovations »).
- **Piège du site** : sur la page Innovation, les choix « Br. » et « Expl. » s'affichent **même si la recherche n'est pas terminée**. Avant de proposer un brevet, vérifier que l'avancement est à **100 %** dans le « Portefeuille PI » du dernier dossier mensuel. En mars, un dépôt a été refusé pour cette raison (matière de l'Eos à 50 %).
- **Catalogue qualité** : une case « - - » signifie une **hausse**, pas une baisse (4 actions augmentent un coût ou un temps).
- **Actions qualité** : 3 au maximum par mois. Elles consomment des heures le mois de leur lancement.
- **Environnement** : 3 actions au maximum par mois. La taxe (20 k€ par trimestre) se paie aux mois 1, 4, 7 et 10.
- **Hygiène et sécurité** : 3 actions obligatoires avant la fin de mars (Document Unique, visite médicale, plan d'évacuation). Elles ont été lancées en février.
- **Marchés** : Web dès février, Cronos dès mars, Export dès avril, Atlas dès juin. L'Orion n'est **jamais** vendu sur le Web.
- **Délais** : une matière commandée n'arrive jamais le mois même ; une machine est livrée et payée 2 mois après ; un opérateur recruté arrive le mois suivant, un technicien 2 mois après, un commercial 3 mois après.
- **Atelier saturé** (janvier : 3 660 h consommées sur 3 666 h utiles) : une heure libérée vaut environ 43 € de marge, car elle évite de sous-traiter.
- Les études de marché « globales » donnent la demande du **marché entier** (toutes les équipes), pas celle de l'équipe.

## Comment travailler ici
- **Noms d'actions** : reprendre exactement ceux de `donnees/parametres.yaml`, sinon le script ne retrouve ni les coûts ni les heures.
- **Valeurs inventées** : toute valeur qui ne vient pas du jeu ou d'un guide est une **hypothèse**. L'écrire en commentaire YAML (`# hypothèse : …`) ou dans le compte rendu. Une valeur relevée dans le jeu l'emporte toujours sur une estimation.
- **`statut`** : ne passer un fichier en `statut: valide` que si le pôle concerné l'a décidé. Une IA ne valide pas les décisions d'un pôle à sa place.
- **Nouveau mois** : copier `decisions/_modele/` vers `decisions/mois-XX/`, sans écraser un dossier existant.
- **Modifier `parametres.yaml` ou `coherence.py`** seulement si une règle du jeu est confirmée (guide ou animateur), en citant la source dans le commit. Relancer ensuite le script sur le dernier mois.
- **Commits** : messages en français, un sujet par commit.

## Ce qu'il ne faut pas faire
- Ne pas publier les **documents officiels du jeu** (PDF des guides) : ils restent en local, ce dépôt est public.
- Ne mettre **aucune donnée personnelle** (e-mails, numéros, identifiants de connexion au jeu).
- Ne pas saisir ni enregistrer de décision dans le jeu StratiRAC : ce dépôt prépare la saisie, il ne la remplace pas.
- Le dépôt est **public** : les autres équipes peuvent le lire. Ne pas y écrire de stratégie confidentielle sans l'accord de l'équipe.

## Liens utiles
- Site du jeu (connexion de l'équipe requise) : http://stratirac.stratelogic.net
- Fiche de décision du pôle Progrès : https://claude.ai/artifact/DuGdxUkkXc7GxHsyXYJ5Lr (privée tant qu'elle n'est pas partagée)
