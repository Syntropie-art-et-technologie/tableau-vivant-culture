#!/usr/bin/env python3
"""Point d'entrée : indicateurs, modèle en étoile, maquette du tableau."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from tableau import affichage, indicateurs, modele


def executer(dossier_data, dossier_sortie):
    os.makedirs(dossier_sortie, exist_ok=True)
    ventes = indicateurs.charger_csv(os.path.join(dossier_data, "ventes.csv"))
    evenements = indicateurs.charger_csv(os.path.join(dossier_data, "evenements.csv"))
    kpis = indicateurs.calculer(ventes, evenements)
    qualite = indicateurs.qualite_donnees(ventes)
    chemins = modele.construire(ventes, evenements, dossier_sortie)
    document = {"indicateurs": kpis, "qualite_donnees": qualite, "exports": chemins}
    with open(os.path.join(dossier_sortie, "indicateurs.json"), "w", encoding="utf-8") as flux:
        json.dump(document, flux, ensure_ascii=False, indent=2)
    affichage.ecrire_html(kpis, qualite, os.path.join(dossier_sortie, "tableau.html"))
    return document


def main():
    ici = os.path.dirname(os.path.abspath(__file__))
    parseur = argparse.ArgumentParser(description="Tableau vivant culture — Syntropie (DS17)")
    parseur.add_argument("--data", default=os.path.join(ici, "data"))
    parseur.add_argument("--output-dir", default=os.path.join(ici, "output"))
    args = parseur.parse_args()
    document = executer(args.data, args.output_dir)
    print(json.dumps(document, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
