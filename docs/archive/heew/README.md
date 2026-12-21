# Archive — premier cadrage (dataset HEEW)

Le Groupe 4 a d'abord cadré le projet sur le dataset HEEW (Hierarchical Energy, Emissions and Weather, Arizona State University). Ce dossier conserve les livrables de cette première phase, sans modification.

Le projet a ensuite été repositionné sur ENTSO-E Actual Load (`hsilvosa/entsoe-day-ahead`, configuration `actual_load`). Les raisons tiennent au format de la source : Parquet déjà normalisé sur Hugging Face, historique 2015–2026, plusieurs dizaines de zones et un grain zone × horodatage adapté au partitionnement temporel. HEEW était livré en CSV, en hiérarchie bâtiment / communauté / région, avec des règles d'agrégation plus contraignantes.

| Fichier | Contenu |
|---------|---------|
| `01_Fiche_de_cadrage_Groupe4_HEEW.docx` | Fiche de cadrage initiale |
| `02_Architecture_globale_Groupe4_HEEW.docx` | Document d'architecture initial |
| `architecture_globale_heew.png` | Schéma d'architecture initial |
| `ENTSOE_AUDIT_AND_PLAN.md` | Audit et plan de bascule HEEW → ENTSO-E |
| `audit_depot_heew.md` | Audit du dépôt à l'époque HEEW |

Le code, la documentation et le dashboard actuels portent uniquement sur ENTSO-E. Rien dans ce dossier n'est utilisé par le pipeline.
