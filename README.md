# Smart Energy Analytics

[![UPC](https://img.shields.io/badge/UPC-FASI-0B3A5C?style=for-the-badge)](https://github.com/Elie-Ntwari/Smart-Energy-Analytics)
[![Master 1](https://img.shields.io/badge/Master%201-Big%20Data%20Analytics-1B6CA8?style=for-the-badge)](https://github.com/Elie-Ntwari/Smart-Energy-Analytics)
[![Groupe 4](https://img.shields.io/badge/Groupe-4-2E8B57?style=for-the-badge)](https://github.com/Elie-Ntwari/Smart-Energy-Analytics)
[![Domaine](https://img.shields.io/badge/Domaine-Energie-C47A11?style=for-the-badge)](https://github.com/Elie-Ntwari/Smart-Energy-Analytics)
[![Annee](https://img.shields.io/badge/Annee-2026-34495E?style=for-the-badge)](https://github.com/Elie-Ntwari/Smart-Energy-Analytics)
[![Phase](https://img.shields.io/badge/Phase-1%20Cadrage-yellow?style=for-the-badge)](https://github.com/Elie-Ntwari/Smart-Energy-Analytics)

**Plateforme Big Data d'aide à la décision pour une gestion intelligente de la demande électrique**

Orientation stratégique : défis énergétiques de la **République Démocratique du Congo** (référence métier : **SNEL**)

Terrain expérimental : données **London SmartMeter** (Royaume-Uni) — *non assimilées à des données congolaises*.

<p align="center">
  <img src="docs/assets/illustrations/smart_meter_itron_openway.jpg" alt="Compteur intelligent (illustration generique)" width="280" />
  <img src="docs/assets/illustrations/electricity_pylons.jpg" alt="Lignes electriques (illustration generique)" width="320" />
</p>

<p align="center">
  <em>Illustrations generiques (Wikimedia Commons, copies locales — voir <a href="docs/assets/illustrations/ATTRIBUTION.md">attribution</a>). Elles ne representent pas d'infrastructures SNEL ni le reseau de Kinshasa.</em>
</p>

<p align="center">
  <img src="docs/architecture/architecture_globale.png" alt="Diagramme d'architecture Smart Energy Analytics" width="900" />
</p>

---

## 1. Présentation du projet

**Smart Energy Analytics** vise à concevoir une plateforme Modern Data Stack permettant à un opérateur électrique de :

- comprendre la consommation des ménages **par tranche horaire** ;
- identifier les **périodes de forte demande** ;
- analyser les **profils de consommation** ;
- anticiper les **pointes** et prévoir les besoins à court terme ;
- simuler des **stratégies de déplacement de charge** vers les heures moins sollicitées ;
- appuyer la **planification de la distribution** au regard de l’énergie disponible et des capacités d’infrastructure.

> Il ne s’agit **pas** d’un système de coupure automatique des ménages.  
> Il s’agit d’un **outil analytique d’aide à la planification, à la prévision et à la gestion de la demande**.

**Phase actuelle : Phase 1 — Cadrage & initialisation du dépôt.**  
Aucun pipeline opérationnel, aucun modèle ML et aucune donnée métier fictive ne sont livrés à ce stade.

---

## 2. Contexte académique (UPC)

| Élément | Détail |
|---------|--------|
| Université | Université Protestante au Congo (**UPC**) |
| Faculté | Sciences Informatiques (**FASI**) |
| Niveau | Master 1 |
| Cours | Big Data Analytics |
| Type de livrable | Capstone — examen pratique de fin de semestre |
| Année | 2026 |
| Titulaire | Professeur **Mukenze N.J.** |
| Guide de référence | `guide-examen-big-data-upc-2026.pdf` |

Le Capstone exige une plateforme **end-to-end** conforme à la Modern Data Stack : IaC, conteneurisation, ingestion/orchestration, Data Lake, Data Warehouse, dbt et restitution décisionnelle.

---

## 3. Groupe 4 — Membres

| # | Nom complet | Rôle dans le Capstone |
|---|-------------|------------------------|
| 1 | **LUMPUNGU YAKAUMBU JOEL STONE** | Membre Groupe 4 |
| 2 | **NTWARI BENITO ELIE** | Membre Groupe 4 |
| 3 | **SEDOU LEGBIANDE DIANE** | Membre Groupe 4 |

Domaine retenu : **Énergie**.

---

## 4. Contexte énergétique & justification métier (RDC)

En RDC, particulièrement dans les grandes agglomérations comme **Kinshasa**, la gestion de la demande électrique constitue un enjeu structurant. Les difficultés de planification et de connaissance fine de la consommation compliquent l’équilibrage entre l’énergie disponible et les besoins des consommateurs.

Conséquences possibles d’une mauvaise anticipation de la demande :

- périodes de forte sollicitation ;
- contraintes et surcharges des lignes et transformateurs ;
- détérioration d’équipements et de câbles ;
- interruptions de fourniture ;
- dommages matériels et risques d’incendie liés à des installations défaillantes ;
- difficulté à anticiper les besoins des ménages.

La **SNEL** sert de **référence métier** pour illustrer l’utilité d’une telle plateforme d’aide à la décision — sans prétendre disposer aujourd’hui de données opérationnelles SNEL dans ce dépôt.

---

## 5. Problématique métier

> **Comment une plateforme Big Data exploitant les données de consommation électrique par ménage et par tranche horaire peut-elle aider un opérateur tel que la SNEL à mieux anticiper les pointes de demande, comprendre les profils de consommation, planifier la distribution et concevoir des mécanismes de gestion intelligente de l’énergie, tout en tenant compte des contraintes physiques des infrastructures électriques ?**

### Intérêt pour la RDC

La problématique place au centre la **connaissance de la courbe de charge**, l’**anticipation des pointes** et la **planification** — leviers utiles pour un opérateur confronté à des tensions offre/demande et à des contraintes d’infrastructure.

### Justification du terrain expérimental britannique

Le dataset londonien fournit un volume massif, une granularité temporelle fine (30 minutes) et une richesse analytique (ménages, tarification dynamique expérimentale) permettant de **prototyper** les méthodes (ingestion, lakehouse, KPIs, restitution).  
Les résultats obtenus sur Londres **ne sont pas** des résultats congolais ; le transfert vers la RDC nécessiterait des **données locales** (SNEL ou équivalent).

---

## 6. Objectifs

### Objectifs généraux

1. Concevoir une plateforme Big Data d’**aide à la décision** pour la gestion intelligente de la demande électrique.
2. Démontrer une architecture Modern Data Stack **reproductible**, conforme au guide UPC 2026.
3. Produire des indicateurs et visualisations utiles à la **planification** et à l’**anticipation des pointes**.

### Objectifs spécifiques

| # | Objectif | Horizon Capstone |
|---|----------|------------------|
| 1 | Initialiser un dépôt Git professionnel (Phase 1) | Jours 1–2 |
| 2 | Provisionner l’infrastructure Cloud via Terraform + Docker Compose | Jours 3–4 |
| 3 | Ingérer le dataset London SmartMeter vers un Lake Bronze (Parquet) | Jours 5–7 |
| 4 | Modéliser Silver/Gold avec dbt (faits & dimensions) + tests qualité | Jours 8–10 |
| 5 | Restituer les KPIs dans un dashboard Streamlit | Jours 11–12 |
| 6 | Documenter limites, reproductibilité et capsule de démonstration | Jour 13 |

---

## 7. Dataset — London SmartMeter Energy Consumption

| Caractéristique | Valeur indicative |
|-----------------|-------------------|
| Nom | SmartMeter Energy Consumption Data in London Households |
| Producteur | UK Power Networks |
| Source principale | [London Datastore](https://data.london.gov.uk/dataset/smartmeter-energy-consumption-data-in-london-households-vqm0d) |
| Catalogue complémentaire | [data.gov.uk](https://www.data.gov.uk/dataset/df8e55d4-c6d0-498e-abd8-f4c678766cbe/smartmeter-energy-consumption-data-in-london-households1) |
| Volume | ≈ **167 millions** de lignes |
| Ménages | ≈ **5 567** |
| Fréquence | **30 minutes** |
| Période | novembre 2011 – février 2014 |
| Grandeur | consommation électrique en **kWh** |
| Particularité | expérimentation de **tarification dynamique** pour une partie des ménages |
| Variante retenue | archive répartie en **168 fichiers CSV** |

### Règles absolues sur les données

- Le dataset **complet n’est jamais versionné** dans GitHub.
- **Aucune colonne n’est inventée** avant inspection réelle des fichiers.
- Le dataset **NYC TLC Taxi** est formellement **proscrit** par le guide d’examen.

---

## 8. Pourquoi ce dataset pour un projet Big Data ?

| Critère Capstone | Couverture par London SmartMeter |
|------------------|----------------------------------|
| Volume massif | ~167 M lignes — justifie lake + warehouse cloud |
| Dimension temporelle | Horodatage à 30 min — courbes de charge & pointes |
| Variables catégorielles / quantitatives | Ménages, groupes tarifaires, kWh |
| Cas d’usage métier crédible | Gestion de la demande, profils, anticipation |
| Faisabilité technique | CSV partitionnés → Parquet → BigQuery → dbt → Streamlit |

---

## 9. Limites des données — distinction Londres / RDC

| Ce que le dataset **est** | Ce que le dataset **n’est pas** |
|---------------------------|----------------------------------|
| Données de consommation de ménages **londoniens** (Royaume-Uni) | Données de consommation des ménages **congolais** |
| Terrain expérimental pour méthodes analytiques | Mesures SCADA du réseau RDC |
| Base pour prototyper KPIs de demande | Capacités des lignes / transformateurs SNEL |
| Jeu public documenté (London Datastore) | Incidents, coupures ou incendies électriques de Kinshasa |
| Expérimentation tarifaire UK Power Networks | Coordonnées d’actifs du réseau SNEL |

**Principe de communication (soutenance, README, vidéo) :**  
toujours indiquer que les analyses portent sur des données **britanniques**, utilisées pour développer une approche **adaptable** à la RDC **si** des données locales deviennent disponibles.  
**Ne jamais** présenter des résultats londoniens comme des résultats congolais, ni inventer de données SNEL.

---

## 10. KPIs métier envisagés

Les indicateurs ci-dessous constituent le **cadrage analytique**.  
**Aucune valeur chiffrée n’est inventée** : les calculs interviendront après ingestion, validation qualité et modélisation dbt.

| KPI | Intention analytique |
|-----|----------------------|
| Consommation énergétique totale (kWh) | Volume global sur la période d’étude |
| Consommation moyenne par ménage | Référence de comparaison inter-ménages |
| Puissance moyenne estimée (kW) | Intensité moyenne de demande (dérivée du kWh / durée d’intervalle) |
| Puissance maximale observée | Amplitude des pointes |
| Heure de pointe de consommation | Localisation temporelle des pics |
| Ratio pointe / moyenne | Mesure de l’irrégularité de la courbe de charge |
| Facteur de charge | Efficacité d’utilisation de la capacité sollicitée |
| Part de consommation en heures de pointe | Concentration de la demande |
| Comparaison des groupes tarifaires | Effet éventuel de la tarification dynamique (UK) |
| MAE de prévision de la demande | Qualité d’un modèle de prévision à court terme *(phase ultérieure, si retenue)* |
| Taux de complétude des données | Fiabilité du pipeline et couverture temporelle |

---

## 11. Architecture technique — Modern Data Stack

Conformité au guide d’examen UPC 2026 (6 couches logiques) :

| Couche | Rôle | Technologie retenue |
|--------|------|---------------------|
| 1 | IaC & environnement | **Terraform** + **Docker Compose** |
| 2 | Ingestion & orchestration | **Kestra** (alternative : Airflow) + **Python/Pandas** |
| 3 | Data Lake Bronze | **GCS** (ou S3) — **Parquet** |
| 4 | Data Warehouse | **Google BigQuery** (Silver / Gold) |
| 5 | Analytics Engineering | **dbt** (staging → intermediate → marts) |
| 6 | Restitution | **Streamlit** |
| Option | Simulation streaming | **Kafka / Redpanda** (`streaming/`) |

---

## 12. Diagramme d’architecture

[Voir le diagramme d’architecture](docs/architecture/architecture_globale.png)

![Architecture globale Smart Energy Analytics](docs/architecture/architecture_globale.png)

Flux logique :

```text
London Datastore (CSV SmartMeter UK)
        │
        ▼
 Ingestion Python/Pandas  +  Orchestration Kestra
        │
        ▼
 Bronze — GCS/S3 (Parquet)
        │
        ▼
 Silver — BigQuery (dbt staging / intermediate)
        │
        ▼
 Gold — BigQuery marts (faits & dimensions)
        │
        ▼
 Streamlit — aide à la décision (demande / pointes / profils)
```

Documentation complémentaire : [`docs/architecture/overview.md`](docs/architecture/overview.md) · [`docs/architecture/medallion.md`](docs/architecture/medallion.md)

---

## 13. Modèle dimensionnel envisagé (cadrage)

Proposition **conceptuelle** de star schema (à confirmer après inspection réelle du schéma source — **aucune colonne physique inventée**).

| Type | Entité conceptuelle | Rôle métier |
|------|---------------------|-------------|
| Fait | Consommation énergétique (grain : ménage × intervalle 30 min) | Mesure du kWh / demande |
| Dimension | Temps (date, heure, jour semaine, mois, saison) | Analyse des pointes et profils horaires |
| Dimension | Ménage | Profils et comparaisons |
| Dimension | Groupe tarifaire / programme | Comparaison dynamique vs standard (UK) |
| Dimension éventuelle | Période de pointe (oui/non, fenêtre horaire) | Part de consommation en pointe |

Les noms physiques des colonnes, clés et tables dbt (`stg_`, `fact_`, `dim_`) seront fixés **uniquement** après lecture des CSV sources.

---

## 14. Arborescence du dépôt

```text
├── config/                      # Configuration non secrète
├── data/
│   ├── raw/                     # Extractions locales (non versionnées)
│   ├── bronze/                  # Cache Bronze local (non versionné)
│   ├── silver/                  # Cache Silver local (non versionné)
│   └── gold/                    # Cache Gold local (non versionné)
├── ingestion/                   # Jobs d’ingestion (Phase 3)
├── orchestration/               # Flows Kestra / DAGs Airflow (Phase 3)
├── streaming/                   # Extension streaming (option)
├── terraform/                   # IaC Cloud (Phase 2)
├── dbt/
│   ├── models/staging/
│   ├── models/intermediate/
│   ├── models/marts/
│   ├── macros/
│   └── tests/
├── dashboard/                   # Streamlit (Phase 5)
├── docs/
│   ├── cadrage/                 # Fiche de cadrage (Word)
│   └── architecture/            # Architecture (Word + diagramme PNG)
├── tests/                       # pytest
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Makefile
├── requirements.txt
└── README.md
```

Détail des responsabilités : [`docs/folders.md`](docs/folders.md).

---

## 15. Documentation du projet

| Document | Rôle | Lien |
|----------|------|------|
| Fiche de cadrage | Vision métier, problématique, objectifs, dataset, KPIs, limites RDC/Londres | [Consulter la fiche de cadrage](docs/cadrage/01_fiche_cadrage_smart_energy.docx) |
| Architecture globale | Architecture technique, flux, couches Modern Data Stack | [Consulter l’architecture globale](docs/architecture/02_architecture_globale_smart_energy.docx) |
| Diagramme d’architecture | Schéma visuel des flux et des 6 couches | [Voir le diagramme d’architecture](docs/architecture/architecture_globale.png) |
| Vue d’ensemble (Markdown) | Synthèse architecture maintenue dans le dépôt | [`docs/architecture/overview.md`](docs/architecture/overview.md) |
| Médallion Bronze/Silver/Gold | Conventions lakehouse / dbt | [`docs/architecture/medallion.md`](docs/architecture/medallion.md) |
| Guide d’examen UPC 2026 | Exigences pédagogiques officielles | [`guide-examen-big-data-upc-2026.pdf`](guide-examen-big-data-upc-2026.pdf) |

> Les documents Word sont les **références de cadrage** du groupe. Ils doivent rester cohérents avec ce README.  
> S’ils ne sont pas encore déposés localement, placez-les dans les chemins ci-dessus avant le premier commit distant.

---

## 16. Démarrage rapide (Phase 1)

```bash
# 1. Cloner le dépôt
git clone <URL_DU_REPO>
cd "Smart Energy Analytics"

# 2. Préparer l’environnement
cp .env.example .env
# Éditer .env — ne jamais committer de secrets

# 3. Environnement Python (optionnel en Phase 1)
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 4. Valider le squelette Docker Compose
docker compose config
```

Les cibles `make up`, `make ingest`, `make dbt-run`, `make dashboard` seront activées aux phases suivantes.

---

## 17. Sécurité & reproductibilité

- `.env` est ignoré ; seul `.env.example` (sans secrets) est versionné.
- Interdit dans Git : credentials JSON, clés API, dataset CSV/ZIP/Parquet volumineux, states Terraform sensibles.
- Reproductibilité cible (Jour 13) : `git clone` vierge → configuration → Terraform → pipeline → dbt → Streamlit.
- Intégrité académique : attribution obligatoire de tout code tiers ; **tolérance zéro** sur le plagiat (guide UPC).

---

## 18. Feuille de route (14 jours)

| Jours | Phase | Statut |
|------:|-------|--------|
| 1–2 | Cadrage & initialisation du dépôt | **En cours (Phase 1)** |
| 3–4 | Infrastructure Terraform + Docker Compose | À venir |
| 5–7 | Ingestion & Data Lake (Parquet → GCS) + chargement DWH | À venir |
| 8–10 | dbt (staging / marts), partitionnement, clustering, tests | À venir |
| 11–12 | Dashboard Streamlit (≥ 2 visualisations métiers) | À venir |
| 13 | Industrialisation, README final, capsule vidéo, soumission | À venir |
| 14 | Peer reviewing | À venir |

---

## 19. Sources & références

1. Guide du Capstone Big Data & Data Engineering — UPC-FASI, Professeur Mukenze N.J., 2026 (`guide-examen-big-data-upc-2026.pdf`).
2. London Datastore — *SmartMeter Energy Consumption Data in London Households* : https://data.london.gov.uk/dataset/smartmeter-energy-consumption-data-in-london-households-vqm0d
3. data.gov.uk — catalogue complémentaire : https://www.data.gov.uk/dataset/df8e55d4-c6d0-498e-abd8-f4c678766cbe/smartmeter-energy-consumption-data-in-london-households1
4. UK Power Networks — producteur du jeu de données Smart Meter (Royaume-Uni).
5. Wikimedia Commons — illustrations génériques (compteur intelligent, lignes électriques) ; **non affiliées à la SNEL**.

---

## Licence & mention académique

Projet académique **UPC-FASI 2026 — Groupe 4**.  
Usage pédagogique. Toute communication externe doit rappeler la distinction **données UK / orientation métier RDC**.
#   S m a r t - E n e r g y - A n a l y t i c s  
 