# 🚀 Guide d'installation - TikTok Live Monitor

## ✅ Installation complète - Prêt à démarrer !

Tous les fichiers ont été créés dans `/opt/tiktok-monitor/`

## 📁 Structure créée

```
/opt/tiktok-monitor/
├── 📄 docker-compose.yml       # Orchestration des conteneurs
├── 📄 README.md               # Documentation complète
├── 📄 INSTALLATION.md         # Ce fichier
├── 🔧 start.sh                # Script de démarrage
├── 🔧 stop.sh                 # Script d'arrêt
├── 🔧 check.sh                # Script de vérification
├── 
├── backend/                   # Backend Python FastAPI
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── __init__.py
│   ├── api/
│   │   └── main.py           # API REST + WebSocket
│   ├── models/
│   │   └── database.py       # Modèles PostgreSQL
│   └── services/
│       ├── tiktok_monitor.py  # Moniteur TikTok Live
│       └── monitor_manager.py # Gestionnaire monitors
│
├── frontend/                  # Frontend Vue.js 3
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── style.css
│       └── views/
│           ├── Dashboard.vue   # Page principale
│           └── Recordings.vue  # Page enregistrements
│
├── nginx/
│   └── nginx.conf            # Configuration reverse proxy
│
└── data/                     # Données (créé au démarrage)
    ├── recordings/           # Vidéos + JSON chat
    └── postgres/             # Base de données
```

## 🎬 Démarrage rapide

### Étape 1 : Vérification

```bash
cd /opt/tiktok-monitor
./check.sh
```

### Étape 2 : Démarrage

```bash
./start.sh
```

**Durée :** ~2-3 minutes (téléchargement des images Docker + build)

### Étape 3 : Accès

Ouvrir dans un navigateur : **http://100.64.0.2:5000**

## 🎯 Première utilisation

### 1. Ajouter un compte TikTok

1. Sur la page d'accueil
2. Section "Ajouter un compte"
3. Entrer le username (sans @)
4. Cliquer "Ajouter"

**Exemple :** Si le compte est `@suspect123`, entrer simplement `suspect123`

### 2. Activer la surveillance

Le compte est activé par défaut. Pour désactiver/réactiver :
- Cliquer sur le badge "Actif" / "Inactif"

### 3. Voir un live en cours

Quand un compte surveillé est en live :
- 🔴 Indicateur rouge à côté du nom
- Section "Chat en direct" apparaît en bas
- Messages en temps réel

### 4. Consulter les enregistrements

1. Menu "Enregistrements"
2. Liste de tous les lives enregistrés
3. Bouton "📥 Vidéo" pour télécharger
4. Bouton "💬 Chat" pour voir le chat complet

## 🔧 Gestion quotidienne

### Voir les logs

```bash
cd /opt/tiktok-monitor

# Tous les services
docker-compose logs -f

# Backend uniquement
docker-compose logs -f backend

# Filtrer les erreurs
docker-compose logs | grep ERROR
```

### Redémarrer

```bash
# Tout redémarrer
docker-compose restart

# Un service spécifique
docker-compose restart backend
```

### Arrêter

```bash
./stop.sh
```

### Vérifier l'état

```bash
docker-compose ps
```

**Sortie attendue :**
```
NAME              STATE    PORTS
tiktok-backend    Up       
tiktok-db         Up       
tiktok-frontend   Up       
tiktok-nginx      Up       0.0.0.0:5000->80/tcp
```

## 📊 Monitoring

### Utilisation des ressources

```bash
docker stats
```

### Espace disque

```bash
# Voir l'espace utilisé par les enregistrements
du -sh /opt/tiktok-monitor/data/recordings/

# Voir l'espace total utilisé
du -sh /opt/tiktok-monitor/
```

### Nombre d'enregistrements

```bash
ls -1 /opt/tiktok-monitor/data/recordings/*.mp4 | wc -l
```

## 🔒 Sécurité

- ✅ Accès uniquement depuis Tailscale (100.64.0.2)
- ✅ Base de données avec mot de passe
- ✅ Pas d'exposition publique
- ✅ Tous les fichiers stockés localement

## 🐛 Dépannage

### Le service ne démarre pas

```bash
# Vérifier Docker
sudo systemctl status docker

# Démarrer Docker si nécessaire
sudo systemctl start docker

# Reconstruire
cd /opt/tiktok-monitor
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### L'interface ne charge pas

```bash
# Vérifier les logs nginx
docker-compose logs nginx

# Vérifier que le port est bien bindé
netstat -tlnp | grep 5000

# Redémarrer nginx
docker-compose restart nginx
```

### Erreur de connexion TikTok

**Causes possibles :**
1. Le compte n'est pas en live
2. Le username est incorrect (vérifier sans @)
3. TikTok bloque temporairement

**Solution :**
```bash
# Voir les logs backend
docker-compose logs backend | tail -50

# Redémarrer le backend
docker-compose restart backend
```

### Base de données inaccessible

```bash
# Vérifier PostgreSQL
docker-compose logs db

# Redémarrer
docker-compose restart db

# Si ça ne fonctionne pas, réinitialiser
docker-compose down -v
rm -rf data/postgres
docker-compose up -d
```

### Erreur "port already in use"

```bash
# Trouver le processus utilisant le port 5000
sudo lsof -i :5000

# Tuer le processus (remplacer PID)
sudo kill -9 PID
```

## 💾 Sauvegarde

### Sauvegarder les enregistrements

```bash
# Créer une archive
tar -czf tiktok_recordings_$(date +%Y%m%d).tar.gz /opt/tiktok-monitor/data/recordings/

# Copier vers un autre emplacement
rsync -av /opt/tiktok-monitor/data/recordings/ /backup/tiktok/
```

### Sauvegarder la base de données

```bash
docker exec tiktok-db pg_dump -U tiktok tiktok_monitor > tiktok_db_$(date +%Y%m%d).sql
```

### Restaurer

```bash
# Restaurer la base de données
docker exec -i tiktok-db psql -U tiktok tiktok_monitor < tiktok_db_20250118.sql

# Restaurer les enregistrements
tar -xzf tiktok_recordings_20250118.tar.gz -C /
```

## 🔄 Mise à jour

### Reconstruire les conteneurs

```bash
cd /opt/tiktok-monitor
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Mettre à jour une dépendance Python

```bash
# Modifier backend/requirements.txt
nano backend/requirements.txt

# Reconstruire
docker-compose build backend
docker-compose restart backend
```

## 📝 Notes importantes

### Limitations

- TikTok peut bloquer les connexions excessives
- La qualité d'enregistrement dépend du live source
- Les lives très longs (>3h) peuvent être lourds en stockage

### Performances

- **RAM recommandée :** 2 GB minimum
- **CPU :** 2 cores minimum
- **Stockage :** SSD recommandé
- **Réseau :** Bonne connexion requise

### Usage légal (DR5-OA5)

- Surveillance autorisée dans cadre investigation
- Enregistrements = preuves légales
- JSON horodaté = traçabilité garantie
- Pseudos + timestamps = identification

## 📞 Support

En cas de problème persistant :

1. Consulter les logs : `docker-compose logs -f`
2. Vérifier l'état : `docker-compose ps`
3. Tester la connexion : `curl http://100.64.0.2:5000`

## ✅ Checklist post-installation

- [ ] Services démarrés : `docker-compose ps`
- [ ] Interface accessible : http://100.64.0.2:5000
- [ ] Compte test ajouté
- [ ] Logs sans erreur : `docker-compose logs`
- [ ] Espace disque suffisant : `df -h`

---

**Version :** 1.0.0  
**Date :** 2025-01-18  
**Auteur :** Claude AI  
**Usage :** DR5-OA5 Police Judiciaire Fédérale Bruxelles
