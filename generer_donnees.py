#!/usr/bin/env python3
"""Génère les données synthétiques du lieu fictif pour le tableau vivant.

Douze événements d'une saison (février-avril 2027), leurs ventes par
canal, leurs jauges. Deux défauts volontaires reproduisent l'état réel
des exports d'un lieu : une ligne de vente dupliquée et une ligne au
canal manquant — le module qualité du pipeline les signale, le tableau
les affiche. Graine fixe : régénération à l'identique.
"""
import csv
import os
import random

GRAINE = 20270411
EVENEMENTS = [
    ("EVT-101", "Resonances — exposition", "2027-02-06", 300),
    ("EVT-102", "Concert Machines sensibles", "2027-02-13", 450),
    ("EVT-103", "Atelier Cartographie vivante", "2027-02-20", 80),
    ("EVT-104", "Projection Futurs perdus", "2027-02-27", 120),
    ("EVT-105", "Performance Reseaux morphiques", "2027-03-06", 300),
    ("EVT-106", "Conference Systeme et creation", "2027-03-13", 450),
    ("EVT-107", "Nocturne des machines", "2027-03-18", 380),
    ("EVT-108", "Atelier Donnees citoyennes", "2027-03-20", 80),
    ("EVT-109", "Lecture Poésie et systèmes", "2027-03-25", 150),
    ("EVT-110", "Exposition Atelier ouvert", "2027-03-27", 300),
    ("EVT-111", "Concert Fin de saison", "2027-04-03", 450),
    ("EVT-112", "Journée Portes ouvertes", "2027-04-10", 600),
]
CANAUX = ["en_ligne", "guichet", "partenaire", "membres"]
TARIFS = {"en_ligne": 16, "guichet": 16, "partenaire": 13, "membres": 9}


def generer():
    rng = random.Random(GRAINE)
    ventes = []
    for eid, _titre, _date, jauge in EVENEMENTS:
        cible = int(jauge * rng.uniform(0.55, 0.95))
        parts = [rng.uniform(0.3, 0.5), rng.uniform(0.2, 0.35),
                 rng.uniform(0.08, 0.2), rng.uniform(0.1, 0.25)]
        total_parts = sum(parts)
        reste = cible
        for i, canal in enumerate(CANAUX):
            if i < len(CANAUX) - 1:
                billets = int(round(cible * parts[i] / total_parts))
                reste -= billets
            else:
                billets = reste
            ventes.append({
                "date": _date, "evenement_id": eid, "canal": canal,
                "billets": billets, "recette_eur": billets * TARIFS[canal],
            })
    # Défauts volontaires, signalés par le module qualité :
    ventes.append(dict(ventes[5]))                    # ligne dupliquée
    ventes.append({"date": "2027-03-18", "evenement_id": "EVT-107",
                   "canal": "", "billets": 14, "recette_eur": 224})  # canal manquant
    return ventes


def main():
    ici = os.path.dirname(os.path.abspath(__file__))
    dossier = os.path.join(ici, "data")
    os.makedirs(dossier, exist_ok=True)
    with open(os.path.join(dossier, "evenements.csv"), "w", newline="", encoding="utf-8") as flux:
        ecr = csv.writer(flux)
        ecr.writerow(["evenement_id", "titre", "date", "jauge"])
        ecr.writerows(EVENEMENTS)
    ventes = generer()
    with open(os.path.join(dossier, "ventes.csv"), "w", newline="", encoding="utf-8") as flux:
        ecr = csv.DictWriter(flux, fieldnames=["date", "evenement_id", "canal", "billets", "recette_eur"])
        ecr.writeheader()
        ecr.writerows(ventes)
    print("donnees ecrites :", len(EVENEMENTS), "evenements,", len(ventes), "lignes de vente")


if __name__ == "__main__":
    main()
