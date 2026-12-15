# Production

**Source :** `4 - Autres pôles/Production/`, `1 - Commun/Drone_Temps_Ouverture.pdf`, `1 - Commun/Drone_La_Periode_2.pdf`

## Rôle
Acheter les matières (ou sous-traiter des produits), gérer le parc de machines (achats, cessions, maintenance, allure) et planifier la fabrication pour livrer en période 2.

## Décisions de la période 1
| Décision | Règle clé |
|---|---|
| Commandes de matières | Passées en période 1 uniquement, jamais livrées le mois de la commande. Le prix est celui du mois de la commande. Voir `donnees/parametres.yaml` (fournisseurs). |
| Sous-traitance | Échange de produits ou de matières avec un concurrent, en période 1. Seul l'acheteur saisit, le vendeur valide. |
| Allure | Entre 80 et 100 % (référence : 85 %). Plus elle est haute, plus il y a de temps, mais l'usure et le climat social se dégradent. |
| Machines | Livrées et payées 2 mois après la commande, disponibles à 100 %. 20 postes par machine. Cession au prix de la valeur nette comptable, via l'animateur. Prévenir la Finance (emprunt jusqu'à 80 %). |
| Maintenance | 3 actions au maximum par mois. Les heures sont prises sur le mois courant. Effet le mois même. |

## Période 2
Plan de production (voir « Produire les besoins nets »), heures sup. ou intérimaires si le temps manque, puis livraison des clients. Les commandes non livrées sont perdues.

## Calcul du temps disponible
- Opérateurs au travail = min(opérateurs, capacité d'encadrement des techniciens, postes des machines × disponibilité).
- Temps d'ouverture = opérateurs au travail × 150 h, par niveau. Le temps de niveau 3 peut fabriquer des produits de niveau 1 et 2.
- Temps net ≈ (ouverture − qualité − H&S − maintenance − pannes − absences) × allure.

**Janvier 2021 :** 5 250 h d'ouverture, 940 h induites, allure de 85 %, soit 3 663 h nettes. **3 660 h consommées : l'atelier est saturé.** 1 000 Eos ont été sous-traités. Une 4e machine, commandée en janvier, arrive en mars.

## À fournir aux autres pôles
Plan de production et besoin d'heures par niveau (RH), heures restantes (Progrès), achats et mois de paiement (Finance), coûts de production (Contrôle de gestion).
