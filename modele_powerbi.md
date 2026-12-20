# Modèle Power BI — tableau vivant d'un lieu culturel

Le pipeline Python de ce dépôt produit le modèle de données ; Power BI
le consomme tel quel. Ce document décrit les tables, leurs relations et
les mesures de référence : il sert de cahier de construction du fichier
`.pbix` en phase de service, et de spécification pour la couche
d'industrialisation de la phase 2.

## Tables

| Table | Rôle | Colonnes |
|---|---|---|
| `fait_frequentation` | Faits — une ligne par date × événement × canal | `date`, `evenement_id`, `canal`, `billets`, `recette_eur` |
| `dim_date` | Dimension temps | `date`, `jour_semaine`, `mois`, `semaine_iso`, `week_end` |
| `dim_canal` | Dimension canal de vente | `canal` |
| `dim_evenement` | Dimension événement | `evenement_id`, `titre`, `date`, `jauge` |

Formats : CSV dans tous les environnements ; `fait_frequentation.parquet`
dès que pyarrow est présent (types stables, lecture directe par Power BI
et par les moteurs analytiques).

## Relations

- `fait_frequentation[date]` → `dim_date[date]` (plusieurs à un)
- `fait_frequentation[canal]` → `dim_canal[canal]` (plusieurs à un)
- `fait_frequentation[evenement_id]` → `dim_evenement[evenement_id]` (plusieurs à un)

## Mesures DAX de référence

```dax
Fréquentation totale = SUM ( fait_frequentation[billets] )

Recette totale = SUM ( fait_frequentation[recette_eur] )

Recette moyenne par billet =
DIVIDE ( [Recette totale], [Fréquentation totale] )

Taux de remplissage =
DIVIDE (
    [Fréquentation totale],
    SUMX ( VALUES ( dim_evenement[evenement_id] ), MAX ( dim_evenement[jauge] ) )
)

Part du canal =
DIVIDE (
    [Fréquentation totale],
    CALCULATE ( [Fréquentation totale], REMOVEFILTERS ( dim_canal ) )
)
```

## Pages du tableau

1. **Saison** — cartes d'indicateurs (fréquentation, recette, remplissage),
   fréquentation par événement, part des canaux.
2. **Canaux** — évolution des parts par canal, recette moyenne par billet.
3. **Qualité des données** — complétude, doublons, lignes sans canal,
   fraîcheur : le tableau affiche l'état de ses propres données, chiffres
   produits par le pipeline (`output/indicateurs.json`).

## Phase 2 — industrialisation

Actualisation planifiée des exports (passerelle Power BI), pipelines de
données à grande échelle (PySpark, Databricks, Snowflake), alertes sur
seuils de qualité, publication et gouvernance des jeux de données :
la couche que Brendon Lucas Pereira da Silva construit dans le cadre du
service contracté — ses tableaux de bord Power BI de production et ses
pipelines de données en sont la pratique quotidienne.
