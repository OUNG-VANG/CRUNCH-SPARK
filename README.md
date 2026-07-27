# Crunch Spark - Analyse des données Wikimedia avec Apache Spark

## Présentation

Ce projet met en place un environnement distribué Apache Spark à l'aide de Docker Compose afin de traiter des données de consultation de Wikipédia (Wikimedia Pageviews).

Les traitements sont réalisés avec PySpark et permettent notamment de :

- Calculer les 100 pages les plus consultées.
- Rechercher les statistiques d'un monument précis.
- Générer des fichiers CSV contenant les résultats.
- Superviser le cluster Spark avec Spark History, Prometheus et Grafana.

---

# Architecture

Le projet est composé des services suivants :

- Apache Spark Master
- Apache Spark Worker
- Spark History Server
- Prometheus
- Grafana
- cAdvisor

---

# Structure du projet

```
crunch-spark/
│
├── conf/
├── correction/
├── data/
│   ├── raw/
│   ├── out/
│   └── spark-events/
│
├── jobs/
│   ├── lib.py
│   ├── top100.py
│   ├── monument.py
│   └── circadian.py
│
├── grafana/
├── prometheus/
├── report/
├── screenshots/
├── scripts/
│
├── docker-compose.1w.yml
├── requirements.txt
├── run_job.py
└── README.md
```

---

# Prérequis

- Docker Desktop
- Docker Compose
- Python 3
- VS Code

---

# Lancement du projet

Démarrer les conteneurs :

```bash
docker compose -f docker-compose.1w.yml up -d
```

Vérifier les conteneurs :

```bash
docker compose -f docker-compose.1w.yml ps
```

---

# Exécution du Top 100

```bash
docker exec -it crunch-spark-master \
/opt/spark/bin/spark-submit \
--master spark://spark-master:7077 \
--py-files /work/jobs/lib.py \
/work/jobs/top100.py \
--input "/work/data/raw/*.gz" \
--output "/work/data/out/top100"
```

---

# Exécution du script Monument

```bash
docker exec -it crunch-spark-master \
/opt/spark/bin/spark-submit \
--master spark://spark-master:7077 \
--py-files /work/jobs/lib.py \
/work/jobs/monument.py \
--input "/work/data/raw/*.gz" \
--output "/work/data/out/monument" \
--monument "Tour_Eiffel"
```

---

# Résultats

Les résultats sont enregistrés dans :

```
data/out/
```

Chaque traitement produit :

- un fichier `_SUCCESS`
- un ou plusieurs fichiers `part-xxxxx.csv`

---

# Interfaces Web

| Service | Adresse |
|----------|----------|
| Spark Master | http://localhost:8080 |
| Spark History | http://localhost:18080 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |
| cAdvisor | http://localhost:8085 |

---

# Description des scripts

## lib.py

Contient les fonctions communes :

- création de la session Spark
- lecture des fichiers Wikimedia

## top100.py

Calcule les 100 pages Wikipédia françaises les plus consultées.

## monument.py

Recherche un monument précis dans les données Wikimedia et calcule le nombre total de consultations.

## circadian.py

Script destiné à l'analyse temporelle des consultations (si utilisé).

---

# Technologies utilisées

- Apache Spark 3.5
- PySpark
- Docker
- Docker Compose
- Prometheus
- Grafana
- Python 3

---

# Auteur

Moïse OUNG-VANG
