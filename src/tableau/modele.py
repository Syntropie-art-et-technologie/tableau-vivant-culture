"""Modèle de données en étoile, prêt pour Power BI.

Le pipeline transforme les exports plats du lieu en un modèle en
étoile : une table de faits (les ventes) et trois dimensions (date,
canal, événement). Les CSV portent le modèle dans n'importe quel
environnement ; l'export Parquet, produit dès que pyarrow est présent,
alimente Power BI et les moteurs analytiques avec des types stables.
Les relations et les mesures DAX de référence sont documentées dans
modele_powerbi.md, à la racine du dépôt.
"""
import csv
import os
from datetime import date

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def _ecrire_csv(lignes, colonnes, chemin):
    with open(chemin, "w", newline="", encoding="utf-8") as flux:
        ecr = csv.DictWriter(flux, fieldnames=colonnes)
        ecr.writeheader()
        ecr.writerows(lignes)
    return chemin


def construire(ventes, evenements, dossier_sortie):
    os.makedirs(dossier_sortie, exist_ok=True)
    faits = [{
        "date": v["date"], "evenement_id": v["evenement_id"],
        "canal": v.get("canal") or "(sans canal)",
        "billets": int(v["billets"]) if v.get("billets") else 0,
        "recette_eur": float(v["recette_eur"]) if v.get("recette_eur") else 0.0,
    } for v in ventes]
    dates = sorted({v["date"] for v in ventes if v.get("date")})
    dim_date = []
    for d in dates:
        dt = date.fromisoformat(d)
        dim_date.append({
            "date": d, "jour_semaine": JOURS[dt.weekday()],
            "mois": dt.strftime("%Y-%m"), "semaine_iso": dt.isocalendar()[1],
            "week_end": 1 if dt.weekday() >= 5 else 0,
        })
    dim_canal = [{"canal": c} for c in sorted({f["canal"] for f in faits})]
    dim_evenement = [{
        "evenement_id": e["evenement_id"], "titre": e["titre"],
        "date": e["date"], "jauge": int(e["jauge"]),
    } for e in evenements]

    chemins = {}
    chemins["fait_frequentation"] = _ecrire_csv(
        faits, ["date", "evenement_id", "canal", "billets", "recette_eur"],
        os.path.join(dossier_sortie, "fait_frequentation.csv"))
    chemins["dim_date"] = _ecrire_csv(
        dim_date, ["date", "jour_semaine", "mois", "semaine_iso", "week_end"],
        os.path.join(dossier_sortie, "dim_date.csv"))
    chemins["dim_canal"] = _ecrire_csv(
        dim_canal, ["canal"], os.path.join(dossier_sortie, "dim_canal.csv"))
    chemins["dim_evenement"] = _ecrire_csv(
        dim_evenement, ["evenement_id", "titre", "date", "jauge"],
        os.path.join(dossier_sortie, "dim_evenement.csv"))

    chemins["parquet"] = _essayer_parquet(faits, dossier_sortie)
    return chemins


def _essayer_parquet(faits, dossier_sortie):
    """Export Parquet si pyarrow est disponible ; sinon, le fait est consigné."""
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError:
        return "non produit : pyarrow absent de cet environnement (les CSV portent le modèle)"
    table = pa.table({
        "date": [f["date"] for f in faits],
        "evenement_id": [f["evenement_id"] for f in faits],
        "canal": [f["canal"] for f in faits],
        "billets": [f["billets"] for f in faits],
        "recette_eur": [f["recette_eur"] for f in faits],
    })
    chemin = os.path.join(dossier_sortie, "fait_frequentation.parquet")
    pq.write_table(table, chemin)
    return chemin
