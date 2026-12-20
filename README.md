# Tableau vivant culture — le tableau de bord qui montre aussi l'état de ses données

*Un projet du laboratoire public de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com*

---

## Français

### Ce que démontre ce projet

La méthode **DS17 (observatoires dynamiques et intelligence culturelle)** du chantier « Science des données × Ingénierie de systèmes » de Syntropie, dans sa forme la plus directement vendable à un lieu : un **tableau de bord vivant** qui transforme les exports de billetterie d'un lieu culturel fictif en indicateurs de pilotage — fréquentation, recette, taux de remplissage, parts de canaux — et en **modèle de données en étoile prêt pour Power BI**.

Le tableau affiche deux familles de chiffres avec le même sérieux : l'activité, et la qualité des données qui la décrivent. La saison d'exemple (12 événements, 50 lignes de vente, données synthétiques à graine fixe) contient deux défauts volontaires, tels que les exports réels les livrent : une ligne dupliquée et une ligne sans canal. Le pipeline les signale dans les indicateurs eux-mêmes — complétude 99,6 %, 1 doublon, 1 ligne sans canal — pour que chaque chiffre du tableau reste discutable au bon sens du terme : vérifiable. Les exports portent le modèle complet : table de faits et trois dimensions en CSV, export Parquet dès que pyarrow est présent, et le document `modele_powerbi.md` décrit les relations et les mesures DAX de référence du fichier Power BI.

### Le service vendable

Le tableau de bord vivant comme produit d'entrée des lieux culturels : pipeline d'indicateurs branché sur les exports du lieu, modèle Power BI documenté, page qualité des données intégrée. Ce démonstrateur prolonge deux propositions adressées le 20 décembre 2026 par Syntropie : **« Rapports de fréquentation prêts à brancher »** à DEAPDATA et **« Données citoyennes, tableaux vivants »** à La Paillasse — le code public tient lieu de portfolio pour ces services, et pour l'observatoire culturel de la méthode DS17 à plus grande échelle.

### Phasage

- **Phase 1 — Jackson Cardoso Leite + IA (ce démonstrateur).** Pipeline d'indicateurs, contrôles de qualité, modèle en étoile CSV/Parquet, spécification Power BI complète (tables, relations, mesures DAX), maquette du tableau : le dispositif se branche sur les exports du lieu.
- **Phase 2 — Brendon Lucas Pereira da Silva, data scientist senior, dans le cadre d'un service contracté à rémunération garantie.** Ses compétences portent la couche de production : tableaux de bord **Power BI** connectés et actualisés (sa pratique quotidienne, du Centro de Operações Rio à ses missions actuelles), pipelines de données à grande échelle (**PySpark, Databricks, Snowflake**), règles de qualité industrielles sur les flux, alertes sur seuils, gouvernance des jeux de données publiés. Son intervention démarre à la signature du contrat de service.

### Architecture

```
tableau-vivant-culture/
├── generer_donnees.py        # saison synthétique du lieu fictif (graine fixe, 2 défauts volontaires)
├── data/                     # evenements.csv, ventes.csv
├── modele_powerbi.md         # tables, relations, mesures DAX, pages du tableau
├── src/tableau/
│   ├── indicateurs.py        # KPI d'activité + qualité des données (complétude, doublons, fraîcheur)
│   ├── modele.py             # modèle en étoile : faits, dimensions, export Parquet conditionnel
│   └── affichage.py          # maquette HTML du tableau
├── run.py                    # indicateurs, exports, maquette
├── tests/                    # 4 tests : KPI exacts sur fixture, qualité, modèle en étoile
└── output/                   # indicateurs.json, fait_frequentation.csv (+ .parquet si pyarrow),
                              # dim_date.csv, dim_canal.csv, dim_evenement.csv, tableau.html
```

### Utilisation

```bash
python generer_donnees.py
python run.py
python -m unittest discover -s tests -v
```

### Licence

MIT — voir `LICENSE`. Données synthétiques ; aucune donnée personnelle.
