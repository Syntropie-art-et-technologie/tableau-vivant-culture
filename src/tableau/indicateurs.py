"""Indicateurs du lieu et qualité de ses données.

Le tableau vivant affiche deux familles de chiffres, avec le même
sérieux : l'activité (fréquentation, remplissage, canaux, recette) et
la qualité des données qui la décrivent (complétude, doublons,
fraîcheur). Un tableau qui montre l'état de ses propres données rend
ses chiffres discutables au bon sens du terme : vérifiables.
"""
import csv
from datetime import date

CHAMPS_VENTES = ["date", "evenement_id", "canal", "billets", "recette_eur"]


def charger_csv(chemin):
    with open(chemin, newline="", encoding="utf-8") as flux:
        return [dict(l) for l in csv.DictReader(flux)]


def qualite_donnees(ventes):
    cellules = len(ventes) * len(CHAMPS_VENTES)
    remplies = sum(1 for v in ventes for c in CHAMPS_VENTES if v.get(c, "") != "")
    vus, doublons = set(), 0
    for v in ventes:
        signature = tuple(v.get(c, "") for c in CHAMPS_VENTES)
        if signature in vus:
            doublons += 1
        vus.add(signature)
    dates = [v["date"] for v in ventes if v.get("date")]
    return {
        "lignes": len(ventes),
        "completude_pct": round(100.0 * remplies / cellules, 2) if cellules else 100.0,
        "doublons": doublons,
        "lignes_sans_canal": sum(1 for v in ventes if not v.get("canal")),
        "fraicheur_derniere_date": max(dates) if dates else None,
    }


def calculer(ventes, evenements):
    jauges = {e["evenement_id"]: int(e["jauge"]) for e in evenements}
    billets_total = sum(int(v["billets"]) for v in ventes if v.get("billets"))
    recette_totale = sum(float(v["recette_eur"]) for v in ventes if v.get("recette_eur"))
    par_canal = {}
    for v in ventes:
        canal = v.get("canal") or "(sans canal)"
        par_canal[canal] = par_canal.get(canal, 0) + (int(v["billets"]) if v.get("billets") else 0)
    par_evenement = {}
    for v in ventes:
        par_evenement[v["evenement_id"]] = par_evenement.get(v["evenement_id"], 0) + (
            int(v["billets"]) if v.get("billets") else 0)
    taux = [
        round(100.0 * total / jauges[eid], 1)
        for eid, total in par_evenement.items() if jauges.get(eid)
    ]
    return {
        "frequentation_totale": billets_total,
        "recette_totale_eur": round(recette_totale, 2),
        "recette_moyenne_par_billet_eur": round(recette_totale / billets_total, 2)
        if billets_total else 0.0,
        "taux_remplissage_moyen_pct": round(sum(taux) / len(taux), 1) if taux else 0.0,
        "part_par_canal_pct": {
            canal: round(100.0 * total / billets_total, 1)
            for canal, total in sorted(par_canal.items())
        } if billets_total else {},
        "evenements": len(par_evenement),
    }
