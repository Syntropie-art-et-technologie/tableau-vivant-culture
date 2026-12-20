"""Tests du tableau vivant : indicateurs exacts, qualité signalée, modèle en étoile."""
import csv
import os
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, RACINE)

from tableau import indicateurs  # noqa: E402
import run as lanceur  # noqa: E402


class TestIndicateurs(unittest.TestCase):
    def test_calcul_sur_fixture_connue(self):
        ventes = [
            {"date": "2027-02-06", "evenement_id": "E1", "canal": "en_ligne",
             "billets": "100", "recette_eur": "1600"},
            {"date": "2027-02-06", "evenement_id": "E1", "canal": "guichet",
             "billets": "50", "recette_eur": "800"},
        ]
        evenements = [{"evenement_id": "E1", "titre": "Test", "date": "2027-02-06", "jauge": "200"}]
        kpis = indicateurs.calculer(ventes, evenements)
        self.assertEqual(kpis["frequentation_totale"], 150)
        self.assertEqual(kpis["recette_totale_eur"], 2400.0)
        self.assertEqual(kpis["recette_moyenne_par_billet_eur"], 16.0)
        self.assertEqual(kpis["taux_remplissage_moyen_pct"], 75.0)
        self.assertEqual(kpis["part_par_canal_pct"]["en_ligne"], 66.7)

    def test_qualite_sur_fixture(self):
        ventes = [
            {"date": "2027-02-06", "evenement_id": "E1", "canal": "en_ligne",
             "billets": "10", "recette_eur": "160"},
            {"date": "2027-02-06", "evenement_id": "E1", "canal": "en_ligne",
             "billets": "10", "recette_eur": "160"},
            {"date": "2027-02-07", "evenement_id": "E1", "canal": "",
             "billets": "5", "recette_eur": "80"},
        ]
        q = indicateurs.qualite_donnees(ventes)
        self.assertEqual(q["doublons"], 1)
        self.assertEqual(q["lignes_sans_canal"], 1)
        self.assertLess(q["completude_pct"], 100.0)
        self.assertEqual(q["fraicheur_derniere_date"], "2027-02-07")


class TestDonneesDuDepot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = os.path.join(RACINE, "data")
        cls.ventes = indicateurs.charger_csv(os.path.join(data, "ventes.csv"))
        cls.evenements = indicateurs.charger_csv(os.path.join(data, "evenements.csv"))

    def test_defauts_volontaires_signales(self):
        q = indicateurs.qualite_donnees(self.ventes)
        self.assertEqual(q["doublons"], 1)
        self.assertEqual(q["lignes_sans_canal"], 1)

    def test_modele_en_etoile(self):
        with tempfile.TemporaryDirectory() as tmp:
            document = lanceur.executer(os.path.join(RACINE, "data"), tmp)
            for nom in ("fait_frequentation.csv", "dim_date.csv",
                        "dim_canal.csv", "dim_evenement.csv", "indicateurs.json"):
                self.assertTrue(os.path.exists(os.path.join(tmp, nom)), nom)
            with open(os.path.join(tmp, "fait_frequentation.csv"),
                      newline="", encoding="utf-8") as flux:
                lecteur = csv.DictReader(flux)
                self.assertEqual(lecteur.fieldnames,
                                 ["date", "evenement_id", "canal", "billets", "recette_eur"])
                lignes = list(lecteur)
            self.assertEqual(len(lignes), len(self.ventes))
            self.assertIn("parquet", document["exports"])


if __name__ == "__main__":
    unittest.main()
