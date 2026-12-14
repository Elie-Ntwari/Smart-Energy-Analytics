# Smart Energy Analytics

![UPC-FASI](https://img.shields.io/badge/UPC-FASI-0B3A5C?style=flat-square)
![Master 1](https://img.shields.io/badge/Master%201-Big%20Data%20Analytics-1B6CA8?style=flat-square)
![Groupe 4](https://img.shields.io/badge/Groupe-4-2E8B57?style=flat-square)
![Energie](https://img.shields.io/badge/Domaine-Energie-C47A11?style=flat-square)
![2026](https://img.shields.io/badge/Annee-2026-34495E?style=flat-square)
![HEEW](https://img.shields.io/badge/Dataset-HEEW-6B4C9A?style=flat-square)
![Phase 1](https://img.shields.io/badge/Phase-1%20Cadrage-yellow?style=flat-square)

**Plateforme Big Data pour l'analyse, la prévision et l'optimisation de la consommation énergétique des bâtiments**

Orientation stratégique : valorisation pour les bâtiments en **République Démocratique du Congo**  
Terrain expérimental : dataset **HEEW** (Arizona State University, États-Unis) — *non assimilé à des mesures congolaises*

![Architecture HEEW — Modern Data Stack](docs/architecture/architecture_globale_heew.png)

*Figure — Flux batch reproductible (streaming facultatif). Diagramme officiel Groupe 4.*

---

## 1. Présentation du projet

**Smart Energy Analytics** vise à concevoir une plateforme de données capable de :

- comprendre les **profils énergétiques** des bâtiments ;
- analyser les **facteurs associés** à la consommation (calendrier, météo, multi-énergies) ;
- anticiper les **périodes de forte demande** ;
- évaluer la contribution de la **production photovoltaïque** ;
- préparer des **stratégies de gestion énergétique** transposables méthodologiquement aux bâtiments en RDC.

Secteurs potentiellement concernés (valorisation RDC) : universités et écoles, hôpitaux, administrations, commerces, bureaux, installations solaires et micro-réseaux.

> Ce n'est **pas** une plateforme de pilotage du réseau de distribution SNEL.  
> C'est un **outil analytique** de compréhension, prévision et aide à la décision à l'échelle des **bâtiments**.

**Phase actuelle : Phase 1 — Cadrage & Architecture.**  
Aucun pipeline opérationnel, modèle dbt exécutable ou dashboard fonctionnel n'est livré à ce stade.

---

## 2. Contexte académique (UPC)

| Élément | Détail |
|---------|--------|
| Université | Université Protestante au Congo (**UPC**) |
| Faculté | Sciences Informatiques (**FASI**) |
| Niveau | Master 1 |
| Cours | Big Data Analytics |
| Type | Capstone — examen pratique de fin de semestre |
| Année | 2026 |
| Titulaire | Professeur **Mukenze N.J.** |
| Guide | [`guide-examen-big-data-upc-2026.pdf`](guide-examen-big-data-upc-2026.pdf) |

Le Capstone exige une plateforme **end-to-end** Modern Data Stack : IaC, conteneurisation, ingestion/orchestration, Data Lake, Data Warehouse, dbt et restitution décisionnelle.

---

## 3. Groupe 4 — Membres

| # | Nom complet |
|---|-------------|
| 1 | **LUMPUNGU YAKAUMBU JOEL STONE** |
| 2 | **NTWARI BENITO ELIE** |
| 3 | **SEDOU LEGBIANDE DIANE** |

Domaine retenu : **Énergie**.

---

## 4. Contexte énergétique et intérêt pour la RDC

Les universités, hôpitaux, administrations et bâtiments commerciaux ont besoin d'une alimentation électrique **planifiée**. En RDC, les enjeux d'accès, de continuité de service et de contraintes d'infrastructure rendent utile une meilleure connaissance des profils de demande.

À l'échelle d'un **bâtiment**, des données horaires peuvent aider à :

- repérer les pointes de consommation ;
- réduire les usages non essentiels ;
- planifier les équipements de secours (groupes électrogènes) ;
- évaluer l'apport potentiel du solaire ;
- améliorer la gestion énergétique globale du site.

La [Banque mondiale](https://documents.worldbank.org/curated/en/104841647238131573/pdf/Democratic-Republic-of-Congo-Expanding-Access-to-Electricity-and-Services.pdf) décrit les défis structurels du secteur électrique congolais. Ce contexte **justifie l'intérêt** d'outils de mesure et de planification, **sans** signifier que HEEW décrit le réseau ou les bâtiments de la RDC.

---

## 5. Problématique métier

> **Comment une plateforme Big Data exploitant des données temporelles multi-énergies, météorologiques et photovoltaïques de bâtiments peut-elle aider les gestionnaires d'infrastructures à comprendre les facteurs de consommation, anticiper les périodes de forte demande, évaluer la contribution de la production solaire et concevoir des stratégies de gestion énergétique adaptées aux bâtiments en RDC ?**

**Question opérationnelle :** peut-on caractériser et prévoir la demande horaire d'un bâtiment à partir de son historique énergétique, du calendrier et des conditions météorologiques, puis simuler des scénarios d'efficacité énergétique ou d'autoconsommation solaire ?

### Ce que le projet cherche à démontrer

| Objectif d'aide à la décision | Non-objectif |
|-------------------------------|--------------|
| Réduire le gaspillage électrique au niveau bâtiment | Décider automatiquement des coupures ménages/réseau |
| Planifier l'utilisation des équipements | Piloter en temps réel le réseau SNEL |
| Identifier les périodes de forte consommation | Détecter surcharges de transformateurs SNEL |
| Améliorer la gestion énergétique des bâtiments | Remplacer les données locales congolaises |
| Planifier groupes électrogènes et panneaux solaires | Affirmer des résultats RDC à partir de données ASU |
| Anticiper les besoins énergétiques | Inventer des mesures d'incidents / incendies |

---

## 6. Objectifs

### Objectifs généraux

1. Centraliser et historiser les mesures énergétiques et météorologiques horaires.
2. Comparer les profils de consommation entre bâtiments et communautés.
3. Identifier les périodes de pointe et les profils atypiques.
4. Étudier les relations entre consommation, météo, refroidissement et production photovoltaïque.
5. Prévoir la demande à court terme et évaluer les erreurs de prévision.
6. Simuler des scénarios de gestion des usages et de contribution photovoltaïque.
7. Concevoir une architecture reproductible et extensible à des données congolaises.

### Objectifs spécifiques (Capstone)

| # | Objectif | Horizon |
|---|----------|---------|
| 1 | Cadrage, dataset HEEW, architecture et dépôt Git | Jours 1–2 |
| 2 | Terraform + Docker Compose | Jours 3–4 |
| 3 | Ingestion HEEW → Lake Bronze (Parquet) + chargement DWH | Jours 5–7 |
| 4 | dbt Silver/Gold, tests, partitionnement/clustering | Jours 8–10 |
| 5 | Dashboard Streamlit (≥ 2 visualisations métiers) | Jours 11–12 |
| 6 | Industrialisation, vidéo, soumission | Jour 13 |

---

## 7. Dataset officiel — HEEW

| Caractéristique | Description |
|-----------------|-------------|
| Nom | **HEEW** — Hierarchical Energy, Emissions and Weather Dataset |
| Publication | Dong et al. (2025), *Scientific Data*, Nature |
| Article | https://doi.org/10.1038/s41597-025-06010-8 |
| Téléchargement | https://doi.org/10.6084/m9.figshare.28425647 |
| Code auteurs | https://github.com/hanjiang98/HEEW-dataset |
| Volume annoncé | **11 987 328** enregistrements |
| Périmètre | **147** bâtiments, **4** communautés agrégées, **1** niveau régional |
| Période | 1er janvier 2014 – 31 décembre 2022 |
| Fréquence | **Horaire** |
| Organisation | **152** fichiers selon la publication |
| Origine | Arizona State University (États-Unis) + météo National Weather Service |

---

## 8. Variables et richesse multidimensionnelle

Variables documentées par la publication (disponibilité **non garantie** pour tous les bâtiments) :

| Dimension | Variables | Analyses possibles |
|-----------|-----------|-------------------|
| Temps | Year, Month, Day, Hour, Weekday | Saisonnalité, profils horaires, pointes |
| Bâtiment / communauté | Building ID, Community ID, niveau régional | Comparaisons et agrégations hiérarchiques |
| Énergie | Electricity (kW), Cooling (Ton), Heat (mmBtu), Total Energy | Demande multi-énergie |
| Production | PV (kW) | Production solaire et contribution |
| Météo | Température, point de rosée, humidité, vent, rafales, pression, précipitations | Facteurs météorologiques |
| Environnement | Émissions nettes estimées de GES | Empreinte estimée (non mesurée bâtiment par bâtiment) |

**Aucune colonne inventée.** Le dictionnaire physique sera figé après inspection réelle des fichiers HEEW.

---

## 9. Limites et précautions scientifiques

1. **Géographie :** HEEW = bâtiments ASU (USA), pas la RDC.
2. **Hiérarchie :** les 11 987 328 enregistrements incluent bâtiments + communautés + région. **Ne jamais additionner** ces niveaux comme des entités indépendantes (double comptage).
3. **Disponibilité partielle :** PV, chauffage et refroidissement dépendent des équipements installés.
4. **Météo :** souvent disponible au niveau communauté/région, pas nécessairement par bâtiment.
5. **Imputations :** distinguer mesures **observées**, valeurs **imputées**, valeurs **corrigées** et **absences structurelles**.
6. **GES :** émissions **estimées**, pas une mesure directe par bâtiment.
7. **Climat :** Arizona ≠ Kinshasa — aucun transfert de modèle sans données locales et recalibrage.

---

## 10. Applications potentielles en RDC

| Secteur | Application potentielle | Données locales nécessaires |
|---------|-------------------------|-----------------------------|
| Universités | Comparer bâtiments, horaires, salles, laboratoires | Compteurs, calendrier, inventaire équipements |
| Hôpitaux | Prévoir besoins ; planifier secours/solaire pour charges critiques | Mesures par service, équipements de secours |
| Administrations | Identifier usages élevés ; optimiser horaires d'équipements | Compteurs, horaires, surfaces |
| Commerces / bureaux | Optimiser climatisation, éclairage, occupation | Sous-comptage, occupation |
| Micro-réseaux solaires | Correspondance production PV / demande | PV local, batteries, météo, réseau |

### Données locales à constituer pour une vraie application RDC

- Compteurs électriques par bâtiment et sous-compteurs
- Caractéristiques des bâtiments et horaires d'occupation
- Température et humidité locales
- Production photovoltaïque, batteries, groupes électrogènes
- Tarifs et historiques d'interruption électrique

Les résultats calculés sur HEEW resteront des résultats **américains (ASU)**, même si la valorisation stratégique vise la RDC.

---

## 11. KPIs métier envisagés

Aucune valeur chiffrée n'est inventée. Les formules seront confirmées après inspection des unités et conventions HEEW.

| KPI | Définition proposée |
|-----|---------------------|
| Consommation électrique moyenne | Moyenne de Electricity (kW), après confirmation sémantique |
| Puissance maximale observée | Maximum horaire de Electricity (kW) |
| Énergie électrique estimée | Intégration puissance horaire (kW × 1 h), si l'unité le confirme |
| Production photovoltaïque | PV (kW), selon périmètre disponible |
| Taux de couverture PV | PV / demande, uniquement si périmètres compatibles |
| Ratio pointe / moyenne | Puissance max / puissance moyenne |
| Consommation par bâtiment | Agrégation par Building ID |
| Relation météo–consommation | Analyse statistique charge ↔ variables météo |
| MAE de prévision | Erreur absolue moyenne observé vs prédit |
| Taux de complétude | Observé / attendu, en distinguant les imputations |

---

## 12. Architecture technique — Modern Data Stack

Conformité au guide UPC 2026 :

| Couche | Technologies | Responsabilités |
|--------|--------------|-----------------|
| 1. Infrastructure & IaC | **Terraform**, **Docker Compose**, GCS/S3, BigQuery | Provisionner, isoler secrets, reproductibilité |
| 2. Ingestion & orchestration | **Python/Pandas**, **Kestra** (ou Airflow) | Inventaire, validation, ingestion, traçabilité |
| 3. Data Lake Bronze | **GCS/S3**, **Parquet** | Préserver sources et provenance |
| 4. Warehouse Silver/Gold | **BigQuery** | Nettoyage, typage, unités, hiérarchie |
| 5. Analytics Engineering | **dbt** | Faits/dimensions, tests, lineage |
| 6. BI | **Streamlit** | Profils, météo, solaire, prévisions, scénarios |
| Option | Kafka / Redpanda | Simulation streaming facultative |

---

## 13. Diagramme d'architecture

[Voir le diagramme d'architecture HEEW](docs/architecture/architecture_globale_heew.png)

![Architecture globale HEEW](docs/architecture/architecture_globale_heew.png)

```text
HEEW (Figshare) — énergie, PV, météo, émissions
        │
        ▼
 Ingestion Python/Pandas  +  Orchestration Kestra
        │
        ▼
 Bronze — GCS/S3 (CSV préservés + Parquet)
        │
        ▼
 Silver — BigQuery (nettoyage, unités, statut observé/imputé)
        │
        ▼
 Gold — BigQuery marts dbt (faits & dimensions)
        │
        ▼
 Streamlit — profils, météo, solaire, prévisions, scénarios
```

---

## 14. Modèle dimensionnel envisagé (cadrage)

Proposition conceptuelle de star schema.  
Ces noms sont des **modèles analytiques proposés**, pas des colonnes sources garanties.

| Table | Grain | Contenu envisagé |
|-------|-------|------------------|
| `fact_building_energy_hourly` | Bâtiment × heure | Electricity, PV, Cooling, Heat, Total Energy, GHG estimé, clés, provenance |
| `fact_community_energy_hourly` | Communauté × heure | Agrégats de contrôle (ne pas additionner aux bâtiments) |
| `fact_weather_hourly` | Communauté × heure | Température, humidité, vent, pression, précipitations |
| `dim_time` | Une ligne par heure | Timestamp, année, mois, jour, heure, weekday |
| `dim_building` | Une ligne par bâtiment | Building ID, Community ID, attributs disponibles |
| `dim_community` | Une ligne par communauté | Community ID, niveau d'agrégation |
| `dim_energy_metric` | Une ligne par mesure | Nom, unité, description, disponibilité |

**Règle météo :** ne pas dupliquer artificiellement les observations météo pour prétendre disposer de mesures individuelles par bâtiment si elles n'existent qu'au niveau communauté/région.

**Règle hiérarchie :**

| Niveau | Traitement |
|--------|------------|
| Bâtiment | Niveau principal d'analyse |
| Communauté | Agrégat de contrôle — ne pas l'ajouter aux bâtiments |
| Région | Agrégat global — ne pas l'ajouter aux deux autres |

---

## 15. Arborescence du dépôt

Arborescence alignée sur le **guide UPC 2026** :

```text
├── .github/workflows/       # (Optionnel) Pipeline CI/CD GitHub Actions
├── config/                  # Fichiers de configuration généraux
├── dbt/                     # Projet dbt (models, macros, tests, dbt_project.yml)
│   ├── models/
│   │   ├── staging/         # Nettoyage et typage (stg_)
│   │   └── marts/           # Faits et dimensions (fact_, dim_)
│   └── tests/               # Tests dbt personnalisés
├── orchestration/           # DAGs Kestra / Airflow
├── streaming/               # Option streaming (Kafka / Redpanda)
├── terraform/               # main.tf, variables.tf, outputs.tf
├── dashboard/               # Streamlit
├── docs/                    # Cadrage, architecture, diagrammes
│   ├── cadrage/
│   │   └── 01_Fiche_de_cadrage_Groupe4_HEEW.docx
│   └── architecture/
│       ├── 02_Architecture_globale_Groupe4_HEEW.docx
│       └── architecture_globale_heew.png
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Makefile
└── README.md
```

Détail : [`docs/folders.md`](docs/folders.md).

---

## 16. Documentation du projet

| Document | Rôle | Lien |
|----------|------|------|
| Fiche de cadrage HEEW | Vision métier, problématique, dataset, KPIs, limites | [Consulter la fiche de cadrage](docs/cadrage/01_Fiche_de_cadrage_Groupe4_HEEW.docx) |
| Architecture globale HEEW | Couches MDS, modèle dimensionnel, qualité, flux | [Consulter l'architecture globale](docs/architecture/02_Architecture_globale_Groupe4_HEEW.docx) |
| Diagramme | Schéma visuel des 6 couches | [Voir le diagramme](docs/architecture/architecture_globale_heew.png) |
| Vue d'ensemble Markdown | Synthèse technique | [`docs/architecture/overview.md`](docs/architecture/overview.md) |
| Médallion | Bronze / Silver / Gold | [`docs/architecture/medallion.md`](docs/architecture/medallion.md) |
| Guide UPC 2026 | Exigences pédagogiques | [`guide-examen-big-data-upc-2026.pdf`](guide-examen-big-data-upc-2026.pdf) |

---

## 17. Installation et démarrage (Phase 1)

```bash
git clone https://github.com/Elie-Ntwari/Smart-Energy-Analytics.git
cd Smart-Energy-Analytics

cp .env.example .env
# Éditer .env — ne jamais committer de secrets

python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

docker compose config
```

Les cibles `make up`, `make ingest`, `make dbt-run`, `make dashboard` seront activées aux phases suivantes.  
**Ne pas télécharger automatiquement l'intégralité du dataset HEEW** dans cette phase.

---

## 18. Sécurité et reproductibilité

- `.env` ignoré ; seul `.env.example` (sans secrets) est versionné.
- Interdit dans Git : credentials, CSV/Parquet volumineux HEEW, states Terraform sensibles.
- Documenter DOI, licence, date d'accès et empreintes des fichiers lors de l'ingestion.
- Reproductibilité cible (Jour 13) : clone vierge → config → Terraform → pipeline → dbt → Streamlit.
- Intégrité académique : attribution obligatoire ; tolérance zéro sur le plagiat (guide UPC).

---

## 19. Feuille de route (14 jours)

| Jours | Phase | Statut |
|------:|-------|--------|
| 1–2 | Cadrage & architecture (HEEW) | **En cours (Phase 1)** |
| 3–4 | Infrastructure Terraform + Docker Compose | À venir |
| 5–7 | Ingestion HEEW & Data Lake + chargement DWH | À venir |
| 8–10 | dbt, partitionnement, clustering, tests | À venir |
| 11–12 | Dashboard Streamlit | À venir |
| 13 | Industrialisation, vidéo, soumission | À venir |
| 14 | Peer reviewing | À venir |

---

## 20. Références scientifiques et techniques

1. Dong et al. (2025). *A hierarchical dataset on multiple energy consumption and PV generation with emissions and weather information.* Scientific Data 12, 1727. https://doi.org/10.1038/s41597-025-06010-8
2. Dataset HEEW (Figshare) : https://doi.org/10.6084/m9.figshare.28425647
3. Code HEEW : https://github.com/hanjiang98/HEEW-dataset
4. Banque mondiale — DRC Expanding Access to Electricity and Services : https://documents.worldbank.org/curated/en/104841647238131573/pdf/Democratic-Republic-of-Congo-Expanding-Access-to-Electricity-and-Services.pdf
5. Guide du Capstone Big Data Analytics — UPC-FASI 2026 (`guide-examen-big-data-upc-2026.pdf`)

---

## Licence & mention académique

Projet académique **UPC-FASI 2026 — Groupe 4**.  
Usage pédagogique. Toute communication doit rappeler la distinction **données HEEW (ASU / USA) / contexte de valorisation RDC**.
