#!/usr/bin/env python3
"""Contrôle de cohérence des décisions d'un mois, tous pôles confondus.

Usage :
    python outils/coherence.py                 # dernier dossier decisions/mois-XX
    python outils/coherence.py mois-02         # un mois précis
    python outils/coherence.py mois-02 --sans-fichier   # n'écrit pas RAPPORT_coherence.md

Le rapport classe chaque constat en BLOQUANT (à corriger avant la saisie),
ATTENTION (à vérifier ou à arbitrer) ou INFO. Les calculs d'heures reprennent
les règles des guides ; ce sont des estimations, pas le moteur du jeu.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
POLES = ["dg", "commercial", "production", "rh", "progres", "finance", "controle_gestion"]
NOMS = {"dg": "DG", "commercial": "Commercial", "production": "Production", "rh": "RH",
        "progres": "Progrès", "finance": "Finance", "controle_gestion": "Contrôle de gestion"}
NIV = ["n1", "n2", "n3"]
ORDRE = {"BLOQUANT": 0, "ATTENTION": 1, "INFO": 2}


class Rapport:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []

    def add(self, niveau: str, poles: str, msg: str) -> None:
        self.items.append((niveau, poles, msg))


def eur(x) -> str:
    return f"{x:,.0f}".replace(",", "\u202f")


def num(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def somme(d) -> float:
    return sum(v for v in (d or {}).values() if num(v) is not None)


def champs_vides(obj, chemin=""):
    """Liste les champs laissés à null (les listes vides sont acceptées)."""
    vides = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            vides += champs_vides(v, f"{chemin}.{k}" if chemin else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            vides += champs_vides(v, f"{chemin}[{i}]")
    elif obj is None and not chemin.endswith("notes"):
        vides.append(chemin)
    return vides


def charger(dossier: Path):
    data = {}
    for p in POLES:
        f = dossier / f"{p}.yaml"
        if f.exists():
            with open(f, encoding="utf-8") as fh:
                data[p] = yaml.safe_load(fh) or {}
        else:
            data[p] = None
    return data


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower()
                  .translate(str.maketrans("éèêëàâîïôûùç", "eeeeaaiiouuc")))


def chercher(catalogue: dict, nom: str):
    n = norm(nom)
    for k, v in catalogue.items():
        if norm(k) == n:
            return k, v
    for k, v in catalogue.items():
        if n and (n in norm(k) or norm(k) in n):
            return k, v
    return None, None


def mois_de(dossier: Path) -> int:
    m = re.search(r"(\d+)$", dossier.name)
    return int(m.group(1)) if m else 0


def ventes_totales(commercial) -> dict:
    tot = {}
    for prod, marches in ((commercial or {}).get("ventes_prevues") or {}).items():
        vals = [v for v in (marches or {}).values() if num(v) is not None]
        tot[prod] = sum(vals) if vals else None
    return tot


def analyser(dossier: Path, P: dict) -> Rapport:
    R = Rapport()
    D = charger(dossier)
    mois = mois_de(dossier)
    prod_p = P["produits"]

    # ---------- A. Complétude ----------
    for p in POLES:
        d = D[p]
        if d is None:
            R.add("BLOQUANT", NOMS[p], f"Fichier `{p}.yaml` absent : copier `decisions/_modele/{p}.yaml`.")
            continue
        vides = champs_vides(d)
        if vides:
            ex = ", ".join(f"`{v}`" for v in vides[:6]) + (" …" if len(vides) > 6 else "")
            R.add("ATTENTION", NOMS[p], f"{len(vides)} champ(s) encore à remplir : {ex}")
        if d.get("statut") != "valide":
            R.add("INFO", NOMS[p], "Décisions encore en brouillon (`statut: brouillon`).")
    dg, com, pro, rh, prg, fin, cdg = (D[p] or {} for p in POLES)

    # ---------- B. Limites et catalogues ----------
    qual = prg.get("qualite") or []
    env = prg.get("environnement") or []
    maint = pro.get("maintenance") or []
    hs = rh.get("hygiene_securite") or []
    lim = P["limites_par_mois"]
    for liste, cle, nom, pole in [(qual, "actions_qualite", "qualité", "Progrès"),
                                  (env, "actions_environnement", "environnement", "Progrès"),
                                  (maint, "actions_maintenance", "maintenance", "Production"),
                                  (hs, "actions_hygiene_securite", "hygiène et sécurité", "RH")]:
        if len(liste) > lim[cle]:
            R.add("BLOQUANT", pole, f"{len(liste)} actions {nom} prévues pour {lim[cle]} autorisées par mois.")

    def resoudre(liste, catalogue, pole, nom):
        res = []
        for a in liste:
            k, v = chercher(catalogue, (a or {}).get("action", ""))
            if k is None:
                R.add("ATTENTION", pole, f"Action {nom} « {(a or {}).get('action')} » absente du catalogue : coûts et heures non comptés.")
            else:
                res.append((a, k, v))
        return res

    qual_r = resoudre(qual, P["catalogue_qualite"], "Progrès", "qualité")
    env_r = resoudre(env, P["catalogue_environnement"], "Progrès", "environnement")
    maint_r = resoudre(maint, P["catalogue_maintenance"], "Production", "de maintenance")
    hs_r = resoudre(hs, P["catalogue_hygiene_securite"], "RH", "hygiène et sécurité")

    vus = set()
    for a, k, _ in qual_r:
        cle = (k, a.get("produit"))
        if cle in vus:
            R.add("BLOQUANT", "Progrès", f"« {k} » est prévue deux fois sur {a.get('produit')}.")
        vus.add(cle)
        if a.get("produit") not in prod_p:
            R.add("ATTENTION", "Progrès", f"Action qualité « {k} » sans produit valide (`produit: Eos`, `Orion`…).")

    # R&D
    rd = prg.get("rd") or []
    themes = {}
    for r in rd:
        themes.setdefault(r.get("produit"), []).append(r.get("theme"))
        cout = P["rd"]["cout_par_theme"].get(r.get("produit"))
        if cout and num(r.get("budget")) and r["budget"] > cout:
            R.add("ATTENTION", "Progrès", f"R&D {r.get('produit')} {r.get('theme')} : {eur(r['budget'])} € prévus pour un stade à {eur(cout)} €.")
    for prod, th in themes.items():
        if len(th) > 1:
            R.add("BLOQUANT", "Progrès", f"Plusieurs thèmes R&D sur {prod} le même mois ({', '.join(map(str, th))}) : un seul autorisé.")
    trd = rh.get("techniciens_rd") or {}
    if all(num(trd.get(n)) is not None for n in NIV):
        budget_rd = sum(trd[n] * P["capacite"]["budget_rd_par_technicien"][n] for n in NIV)
        depense_rd = sum(num(r.get("budget")) or 0 for r in rd)
        if depense_rd > budget_rd:
            R.add("BLOQUANT", "Progrès / RH", f"R&D prévue {eur(depense_rd)} € pour un budget techniciens R&D de {eur(budget_rd)} €.")
        elif budget_rd - depense_rd > 0:
            R.add("ATTENTION", "Progrès", f"{eur(budget_rd - depense_rd)} € de budget R&D non utilisés : ils seront perdus (pas de report).")

    # ---------- C. Obligations du calendrier ----------
    if mois == 3:
        noms_hs = {k for _, k, _ in hs_r}
        for k, v in P["catalogue_hygiene_securite"].items():
            if v.get("obligatoire_avant_mois") == 3 and k not in noms_hs:
                R.add("BLOQUANT", "RH", f"« {k} » est obligatoire avant la fin de mars et n'est pas prévue (sauf si déjà faite en février).")
    if mois in (3, 6, 9) and not env:
        R.add("ATTENTION", "Progrès", f"Aucune action environnement alors que la taxe trimestrielle est payée le mois {mois + 1}.")
    if mois < 4:
        for prod, m in ((com.get("ventes_prevues") or {}).items()):
            if num((m or {}).get("export")):
                R.add("BLOQUANT", "Commercial", f"Ventes Export de {prod} prévues avant l'ouverture du marché Export (avril).")
    if num(((com.get("ventes_prevues") or {}).get("Orion") or {}).get("web")):
        R.add("BLOQUANT", "Commercial", "L'Orion n'est pas commercialisé sur le Web.")

    # ---------- D. Heures disponibles et besoins ----------
    ops = rh.get("operateurs") or {}
    tec = rh.get("techniciens_encadrement") or {}
    dispo = (pro.get("machines") or {}).get("disponibilites_pct") or []
    allure = num(pro.get("allure_pct"))
    cap = P["capacite"]
    plan = pro.get("plan_production") or {}
    besoin = {n: 0.0 for n in NIV}
    for prod, q in plan.items():
        if num(q) and prod in prod_p:
            besoin[f"n{prod_p[prod]['niveau']}"] += q * prod_p[prod]["temps_h"]

    induit = {n: 0.0 for n in NIV}
    detail_induit = []
    for groupe, nom in [(qual_r, "qualité"), (maint_r, "maintenance"), (hs_r, "H&S")]:
        h = [0, 0, 0]
        for _, _, v in groupe:
            for i in range(3):
                h[i] += v["heures"][i]
        for i, n in enumerate(NIV):
            induit[n] += h[i]
        if sum(h):
            detail_induit.append(f"{nom} {sum(h):.0f} h")

    if all(num(ops.get(n)) is not None for n in NIV) and all(num(tec.get(n)) is not None for n in NIV) and dispo and allure:
        enc = sum(tec[n] * cap["encadrement_par_technicien"][n] for n in NIV)
        postes = sum(cap["postes_par_machine"] * d / 100 for d in dispo)
        places = int(min(enc, postes))
        total_ops = sum(ops[n] for n in NIV)
        actifs = {}
        reste = places
        for n in reversed(NIV):            # le jeu fait travailler d'abord les plus qualifiés
            actifs[n] = min(ops[n], reste)
            reste -= actifs[n]
        if total_ops > places:
            limite = "l'encadrement" if enc < postes else "les postes machines"
            R.add("ATTENTION", "RH / Production",
                  f"{total_ops - places} opérateur(s) payé(s) mais inactif(s) : {places} places ({limite} limite ; encadrement {enc}, postes {postes:.0f}).")
        form = rh.get("operateurs_en_formation") or {}
        ouv = {n: actifs[n] * cap["heures_par_operateur"] - (form.get(n) or 0) * 0.7 * cap["heures_par_operateur"] for n in NIV}
        tot_ouv = sum(ouv.values()) or 1
        pannes = num(pro.get("pannes_absences_estimees_h")) or 0
        net = {n: max(0.0, (ouv[n] - induit[n] - pannes * ouv[n] / tot_ouv)) * allure / 100 for n in NIV}
        # Cascade : le temps de niveau 3 peut couvrir les niveaux 2 et 1, le niveau 2 couvre le niveau 1.
        manque = 0.0
        cumul_net = cumul_bes = 0.0
        for n in reversed(NIV):
            cumul_net += net[n]
            cumul_bes += besoin[n]
            if cumul_bes > cumul_net:
                manque = max(manque, cumul_bes - cumul_net)
        tot_net, tot_bes = sum(net.values()), sum(besoin.values())
        lignes = " ; ".join(f"{n} : {net[n]:.0f} h dispo / {besoin[n]:.0f} h" for n in NIV)
        R.add("INFO", "Production / RH",
              f"Temps d'ouverture {sum(ouv.values()):.0f} h, temps induit estimé {sum(induit.values()) + pannes:.0f} h "
              f"({', '.join(detail_induit + [f'pannes et absences {pannes:.0f} h'])}), allure {allure:.0f} %. "
              f"Temps net estimé {tot_net:.0f} h pour {tot_bes:.0f} h de fabrication prévues ({lignes}).")
        if manque > 0:
            hs_possible = tot_net * cap["heures_sup_max_pct"] / 100
            R.add("BLOQUANT", "Production / RH / Progrès",
                  f"Il manque environ {manque:.0f} h pour le plan de production. Heures sup. possibles : jusqu'à {hs_possible:.0f} h "
                  f"(+25 % de coût). Sinon : sous-traiter, reporter des actions qui consomment des heures ou réduire le plan.")
            for a, k, v in qual_r:
                if "temps +" in v["effets"]:
                    R.add("ATTENTION", "Progrès", f"« {k} » augmente le temps de fabrication ({v['effets']}) alors que les heures manquent.")
        elif tot_bes and tot_net - tot_bes > 0.05 * tot_net:
            R.add("ATTENTION", "Production", f"{tot_net - tot_bes:.0f} h de production payées mais non planifiées (> 5 %).")
    else:
        R.add("INFO", "RH / Production", "Calcul des heures impossible : effectifs, techniciens, disponibilités des machines ou allure manquants.")

    # ---------- E. Production et ventes ----------
    vt = ventes_totales(com)
    utilisees = pro.get("ventes_prevues_utilisees") or {}
    stock = pro.get("stock_initial") or {}
    st = pro.get("sous_traitance_achat") or {}
    for prod, v in vt.items():
        if v is None:
            continue
        u = utilisees.get(prod)
        if num(u) is not None and u != v:
            R.add("ATTENTION", "Commercial / Production", f"{prod} : la Production planifie sur {u} ventes, le Commercial en prévoit {v}.")
        if num(plan.get(prod)) is not None and num(stock.get(prod)) is not None:
            dispo_p = stock[prod] + plan[prod] * (1 - prod_p[prod]["rebuts_pct"] / 100) + (st.get(prod) or 0)
            if dispo_p < v:
                R.add("BLOQUANT", "Production / Commercial",
                      f"{prod} : {dispo_p:.0f} produits disponibles (stock + production nette des rebuts + sous-traitance) pour {v} ventes prévues : rupture de {v - dispo_p:.0f}.")
            elif v and dispo_p - v > v:
                R.add("ATTENTION", "Production", f"{prod} : stock final estimé {dispo_p - v:.0f}, plus d'un mois de ventes (coût de stockage, trésorerie immobilisée).")

    # ---------- F. Matières ----------
    mat = pro.get("matieres") or {}
    for m, cle in [("composants", "composants_kg"), ("polymere", "polymere_kg")]:
        besoin_m = sum((plan.get(p) or 0) * prod_p[p][cle] for p in plan if p in prod_p and num(plan.get(p)))
        d = mat.get(m) or {}
        if num(d.get("stock_initial_kg")) is not None and num(d.get("livraisons_du_mois_kg")) is not None and besoin_m:
            dispo_m = d["stock_initial_kg"] + d["livraisons_du_mois_kg"]
            if dispo_m < besoin_m:
                R.add("BLOQUANT", "Production", f"{m} : {dispo_m:.0f} kg disponibles pour {besoin_m:.0f} kg nécessaires (une commande du mois n'arrive jamais ce mois-ci).")
    for c in pro.get("commandes_matieres") or []:
        if num(c.get("mois_livraison")) and c["mois_livraison"] <= mois:
            R.add("BLOQUANT", "Production", f"Commande {c.get('matiere')} chez {c.get('fournisseur')} livrée le mois {c['mois_livraison']} : impossible avant le mois {mois + 1}.")
        if norm(c.get("fournisseur", "")) == "baillor" and "environnement" in norm(str(dg.get("valeurs_rse"))):
            R.add("ATTENTION", "DG / Production", "Commande chez Baillor (réputation sociale et environnementale négative) alors que la DG affiche des valeurs RSE.")

    # ---------- G. Prix plancher ----------
    prix_mat = {"composants_kg": 20, "polymere_kg": 6}
    for prod, marches in (com.get("prix") or {}).items():
        if prod not in prod_p:
            continue
        pp = prod_p[prod]
        cv = pp["composants_kg"] * prix_mat["composants_kg"] + pp["polymere_kg"] * prix_mat["polymere_kg"] + pp["cv_process"] + pp["cv_emballage"] + pp["cv_environnement"]
        for marche, prix in (marches or {}).items():
            if num(prix) and prix < cv:
                R.add("BLOQUANT", "Commercial / Contrôle de gestion", f"{prod} {marche} : prix {prix} € sous le coût variable de production (≈ {cv:.0f} €).")

    # ---------- H. Budgets du trimestre ----------
    depense = {
        "rd": sum(num(r.get("budget")) or 0 for r in rd),
        "qualite": sum(v["charge"] for _, _, v in qual_r),
        "environnement": sum(v["charge"] for _, _, v in env_r),
        "publicite": sum(num(a.get("cout")) or 0 for a in com.get("publicite") or []),
        "etudes": sum(num(a.get("cout")) or 0 for a in com.get("etudes") or []),
        "maintenance": sum(v["charge"] for _, _, v in maint_r),
        "hygiene_securite": sum(v["charge"] for _, _, v in hs_r),
    }
    bud = cdg.get("budget_trimestre") or {}
    cons = cdg.get("consomme_avant_ce_mois") or {}
    for poste, dep in depense.items():
        b = num(bud.get(poste))
        if b is None:
            continue
        reste = b - (num(cons.get(poste)) or 0)
        if dep > reste:
            R.add("ATTENTION", "Contrôle de gestion", f"Poste {poste} : {eur(dep)} € prévus ce mois pour {eur(reste)} € restants au budget du trimestre.")
    R.add("INFO", "Contrôle de gestion", "Charges du mois : " + ", ".join(f"{k} {eur(v)} €" for k, v in depense.items() if v) + ".")

    # ---------- I. Investissements et trésorerie ----------
    invest = []
    for groupe, nom in [(qual_r, "qualité"), (env_r, "environnement"), (maint_r, "maintenance"), (hs_r, "H&S")]:
        for a, k, v in groupe:
            if v.get("immo"):
                invest.append((f"{nom} : {k}", v["immo"]))
    for pi in prg.get("propriete_industrielle") or []:
        if norm(pi.get("decision", "")) == "brevet":
            invest.append((f"brevet {pi.get('produit')} {pi.get('theme')}", P["couts"]["brevet"]))
    machines = pro.get("machines") or {}
    if num(machines.get("achats")):
        R.add("INFO", "Production / Finance", f"{machines['achats']} machine(s) commandée(s) : paiement de {eur(machines['achats'] * (machines.get('prix_unitaire') or 100000))} € au mois {mois + 2} ; emprunt à demander ce mois-ci (80 % au maximum).")
    total_inv = sum(m for _, m in invest)
    finances = sum(num(i.get("montant")) or 0 for i in fin.get("investissements_finances") or [])
    if total_inv:
        liste = ", ".join(f"{n} {eur(m)} €" for n, m in invest)
        if finances < total_inv:
            R.add("ATTENTION", "Finance", f"Immobilisations prévues par les pôles : {eur(total_inv)} € ({liste}). La Finance n'en a prévu que {eur(finances)} € dans `investissements_finances`.")
        else:
            R.add("INFO", "Finance", f"Immobilisations du mois : {eur(total_inv)} € ({liste}), couvertes dans le plan de financement.")
    t0, e, dcs = num(fin.get("tresorerie_debut")), num(fin.get("encaissements_prevus")), num(fin.get("decaissements_prevus"))
    if None not in (t0, e, dcs):
        tfin = t0 + e - dcs
        dec = num(fin.get("decouvert_autorise")) or 0
        niveau = "BLOQUANT" if tfin < -dec else "INFO"
        R.add(niveau, "Finance", f"Trésorerie de fin de mois estimée {eur(tfin)} € (découvert autorisé {eur(dec)} €).")
    if num(fin.get("ratio_endettement_prevu_pct")) and fin["ratio_endettement_prevu_pct"] > P["couts"]["endettement_max_pct"]:
        R.add("BLOQUANT", "Finance", "Ratio d'endettement prévu au-dessus de 100 % : incident bancaire et pénalité au score.")

    # ---------- J. Propriété industrielle et veille ----------
    precedent = dossier.parent / f"mois-{mois - 1:02d}" / "commercial.yaml"
    etudes_prec = []
    if precedent.exists():
        etudes_prec = [norm(e.get("etude", "")) for e in (yaml.safe_load(open(precedent, encoding="utf-8")) or {}).get("etudes") or []]
    etudes_mois = [norm(e.get("etude", "")) for e in com.get("etudes") or []]
    if any(norm(pi.get("decision", "")) in ("brevet", "exploitation") for pi in prg.get("propriete_industrielle") or []):
        if not any("innovation" in e for e in etudes_prec):
            R.add("ATTENTION", "Progrès / Commercial", "Décision de propriété industrielle sans « État des innovations » commandé le mois précédent : possible (l'étude n'est pas obligatoire), mais on ne sait pas si l'innovation est déjà « connue » ou exploitée par un concurrent.")
    if not any("innovation" in e for e in etudes_mois):
        R.add("ATTENTION", "Commercial / Progrès", "« État des innovations » non commandé ce mois-ci : le pôle Progrès n'aura pas la veille du mois prochain.")

    # ---------- K. RH ----------
    for mv in rh.get("mouvements") or []:
        if norm(mv.get("type", "")) == "recrutement" and mv.get("niveau") not in (1, None):
            R.add("BLOQUANT", "RH", f"Recrutement au niveau {mv.get('niveau')} : on ne recrute qu'au niveau 1 (puis formation).")
        if norm(mv.get("type", "")) == "recrutement":
            cat = norm(mv.get("categorie", ""))
            d = P["delais"]["recrutement_arrivee"].get(cat)
            if d:
                R.add("INFO", "RH", f"Recrutement de {mv.get('nombre')} {mv.get('categorie')}(s) : arrivée au mois {mois + d}.")
    return R


def ecrire(R: Rapport, dossier: Path) -> str:
    n = {k: sum(1 for i in R.items if i[0] == k) for k in ORDRE}
    out = [f"# Cohérence des décisions — {dossier.name}", "",
           f"**{n['BLOQUANT']} bloquant(s), {n['ATTENTION']} point(s) d'attention, {n['INFO']} information(s).**", "",
           "Généré par `outils/coherence.py`. Les heures sont des estimations fondées sur les règles des guides.", ""]
    titres = {"BLOQUANT": "## 🔴 Bloquant : à corriger avant la saisie",
              "ATTENTION": "## 🟠 À vérifier ou arbitrer",
              "INFO": "## ⚪ Informations"}
    for niveau in ORDRE:
        lignes = [i for i in R.items if i[0] == niveau]
        if not lignes:
            continue
        out += [titres[niveau], "", "| Pôle(s) | Constat |", "|---|---|"]
        out += [f"| {p} | {m.replace('|', '/')} |" for _, p, m in lignes]
        out.append("")
    return "\n".join(out)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    base = RACINE / "decisions"
    if args:
        dossier = base / args[0]
    else:
        mois = sorted(p for p in base.glob("mois-*") if p.is_dir())
        if not mois:
            print("Aucun dossier decisions/mois-XX.")
            return 1
        dossier = mois[-1]
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}")
        return 1
    with open(RACINE / "donnees" / "parametres.yaml", encoding="utf-8") as fh:
        P = yaml.safe_load(fh)
    R = analyser(dossier, P)
    R.items.sort(key=lambda i: ORDRE[i[0]])
    texte = ecrire(R, dossier)
    if "--sans-fichier" not in sys.argv:
        (dossier / "RAPPORT_coherence.md").write_text(texte + "\n", encoding="utf-8")
    resume = os.environ.get("GITHUB_STEP_SUMMARY")
    if resume:
        with open(resume, "a", encoding="utf-8") as fh:
            fh.write(texte + "\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(texte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
