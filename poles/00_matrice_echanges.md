# Matrice des échanges entre pôles

C'est le tableau demandé dans le support « Processus décisionnel » : chaque ligne indique ce qu'un pôle **doit recevoir** des autres avant de décider. En lisant une colonne, on voit ce qu'un pôle **doit fournir** aux autres.

Règle d'équipe : au début de la période 1, chaque pôle publie d'abord ses informations sortantes (dans son fichier `decisions/mois-XX/<pôle>.yaml`). Il valide ensuite ses décisions.

| Reçoit ↓ / de → | Commercial | Production | RH | Finance | Progrès | Contrôle de gestion | DG |
|---|---|---|---|---|---|---|---|
| **Commercial** | | Capacité de production, stocks de produits finis, ruptures possibles | Nombre de commerciaux disponibles | Délais de paiement acceptables pour la trésorerie | Niveaux qualité et technologie, innovations, licences | Coût de revient, prix plancher, budget pub et études | Positionnement par produit et marché |
| **Production** | Ventes prévues sur 2 à 3 mois par produit | | Temps d'ouverture par niveau, heures sup., intérimaires, H&S prévues | Financement des machines, trésorerie pour les matières | Heures des actions qualité, nouveaux temps et coûts variables | Budget maintenance et matières | Choix d'investir ou de sous-traiter |
| **RH** | Recrutement de commerciaux | Besoin d'heures par niveau, machines (postes), allure | | Enveloppe salariale | Besoin en techniciens R&D | Budget de personnel | Politique sociale, effectif cible |
| **Finance** | Chiffre d'affaires et délais de paiement par produit et marché | Achats de matières (montant, mois de paiement), machines | Salaires, recrutements, licenciements, immobilisations H&S | | Brevet, immobilisations qualité et environnement | Budgets par poste, résultat prévu | Objectifs d'endettement, priorités d'investissement |
| **Progrès** | Volumes prévus, « État des innovations », étude « Produits » | Saturation, temps d'ouverture restant, heures H&S et maintenance | Techniciens R&D (budget), opérateurs par niveau | Trésorerie pour le brevet et les investissements | | Budget Progrès restant (R&D, qualité, environnement) | Produits prioritaires |
| **Contrôle de gestion** | CA prévu | Coûts de production, stocks | Masse salariale | Trésorerie, frais financiers | Charges et gains attendus des actions | | Objectif de résultat du trimestre |
| **DG** | Prévisions, parts de marché, concurrence | Capacité, TRS, besoin de machines | Climat social, sécurité | Cotation bancaire, trésorerie, endettement | Portefeuille d'innovations, taxe environnement | Résultat par produit, écarts au budget | |

## Enchaînements à respecter (tâches successives)
1. **Commercial → Production → RH** : ventes prévues, puis plan de production, puis heures et effectif nécessaires. Les recrutements de techniciens et les machines demandent 2 mois de délai, d'où des prévisions sur 2 à 3 mois.
2. **RH + Production → Progrès** : temps disponible par niveau, puis choix des actions qualité. Une action consomme des heures le mois où elle est lancée.
3. **Progrès + Production + RH → Production** : les heures consommées par la qualité, la maintenance et la sécurité réduisent le temps de fabrication du mois.
4. **Tous → Contrôle de gestion → Finance** : charges et investissements, puis budget et résultat, puis trésorerie, emprunts et escompte.
5. **DG** : arbitre en dernier, vérifie la cohérence avec la stratégie, puis l'équipe saisit sur un seul poste.
