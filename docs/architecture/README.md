# Documentation d’architecture

Ce dossier regroupe les décisions et schémas d’architecture du projet **Smart Energy Analytics**.

| Document | Contenu |
|----------|---------|
| [`02_architecture_globale_smart_energy.docx`](02_architecture_globale_smart_energy.docx) | Référence Word d’architecture globale (cadrage Groupe 4) |
| [`architecture_globale.png`](architecture_globale.png) | Diagramme des flux et des 6 couches Modern Data Stack |
| [`overview.md`](overview.md) | Vue d’ensemble Markdown (alignée vision métier RDC / terrain UK) |
| [`medallion.md`](medallion.md) | Convention Bronze / Silver / Gold et mapping dbt |

Documents prévus aux phases suivantes :

- `data-contract.md` — après inspection réelle du dataset
- `decisions.md` — ADR (Architecture Decision Records)
- captures lineage dbt / dashboard

## Cohérence

Le document Word, le PNG et les fichiers Markdown de ce dossier doivent rester alignés avec le `README.md` racine  
(distinction explicite **données londoniennes** / **orientation métier RDC–SNEL**).
