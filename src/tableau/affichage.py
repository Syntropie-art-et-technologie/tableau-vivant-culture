"""Maquette HTML du tableau vivant : les indicateurs en cartes lisibles."""
import html


def ecrire_html(indicateurs, qualite, chemin):
    cartes = [
        ("Fréquentation totale", "{:,} billets".format(indicateurs["frequentation_totale"])),
        ("Recette totale", "{:,.2f} €".format(indicateurs["recette_totale_eur"])),
        ("Recette moyenne par billet", "{:.2f} €".format(indicateurs["recette_moyenne_par_billet_eur"])),
        ("Taux de remplissage moyen", "{} %".format(indicateurs["taux_remplissage_moyen_pct"])),
        ("Complétude des données", "{} %".format(qualite["completude_pct"])),
        ("Doublons détectés", str(qualite["doublons"])),
    ]
    blocs = "".join(
        '<div style="border:1px solid #9db4d0;padding:1rem;min-width:11rem">'
        '<div style="color:#0b3d91">{}</div><strong style="font-size:1.3rem">{}</strong></div>'.format(
            html.escape(nom), html.escape(valeur))
        for nom, valeur in cartes)
    barres = ""
    for canal, part in indicateurs["part_par_canal_pct"].items():
        barres += (
            '<tr><td>{}</td><td>{} %</td>'
            '<td><div style="background:#0b3d91;height:10px;width:{:.0f}%"></div></td></tr>'.format(
                html.escape(canal), part, part * 3))
    page = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>Tableau vivant — lieu culturel fictif</title>
<style>body{{font-family:Georgia,serif;margin:2rem auto;max-width:62rem;color:#14213d}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #9db4d0;padding:.35rem .5rem;text-align:left}}
h1,h2{{color:#0b3d91}}</style></head><body>
<h1>Tableau vivant — saison du lieu culturel fictif</h1>
<div style="display:flex;flex-wrap:wrap;gap:.8rem">{cartes}</div>
<h2>Part de la fréquentation par canal</h2>
<table><tr><th>Canal</th><th>Part</th><th>Niveau</th></tr>
{barres}</table>
<p>Qualité des données : {lignes} lignes de vente, complétude {completude} %,
{doublons} doublon(s), {sans_canal} ligne(s) sans canal, dernière date {fraicheur}.
Le modèle en étoile complet (faits et dimensions, CSV et Parquet) se trouve
dans le dossier de sortie, prêt pour Power BI.</p>
<p>Syntropie — démonstrateur de la méthode DS17. Données synthétiques.</p>
</body></html>""".format(
        cartes=blocs, barres=barres, lignes=qualite["lignes"],
        completude=qualite["completude_pct"], doublons=qualite["doublons"],
        sans_canal=qualite["lignes_sans_canal"], fraicheur=qualite["fraicheur_derniere_date"])
    with open(chemin, "w", encoding="utf-8") as flux:
        flux.write(page)
    return chemin
