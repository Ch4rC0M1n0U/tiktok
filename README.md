# TikTok Live Monitor - DR5-OA5

Solution complète de surveillance et d'enregistrement des lives TikTok avec chat en temps réel.

## 🚀 Installation rapide

```bash
cd /opt/tiktok-monitor
chmod +x start.sh
./start.sh
```

## 📍 Accès

**Interface web:** http://100.64.0.2:5000

## 🎯 Fonctionnalités

- ✅ Surveillance multi-comptes TikTok
- ✅ Enregistrement automatique des lives (vidéo + chat)
- ✅ Chat en temps réel (WebSocket)
- ✅ Export vidéo MP4
- ✅ Export chat JSON (pseudos, messages, timestamps)
- ✅ Interface web moderne
- ✅ Base de données PostgreSQL
- ✅ 100% self-hosted

## 📦 Architecture

```
Services:
├─ PostgreSQL (base de données)
├─ Backend FastAPI (Python)
├─ Frontend Vue.js 3
└─ Nginx (reverse proxy)
```

## 🔧 Commandes

### Démarrer
```bash
cd /opt/tiktok-monitor
docker-compose up -d
```

### Arrêter
```bash
docker-compose down
```

### Voir les logs
```bash
# Tous les services
docker-compose logs -f

# Backend uniquement
docker-compose logs -f backend

# Frontend uniquement
docker-compose logs -f frontend
```

### Redémarrer un service
```bash
docker-compose restart backend
docker-compose restart frontend
```

### Accéder à un conteneur
```bash
# Backend
docker exec -it tiktok-backend bash

# Base de données
docker exec -it tiktok-db psql -U tiktok -d tiktok_monitor
```

## 📁 Structure des données

```
/opt/tiktok-monitor/
├── data/
│   ├── recordings/           # Vidéos + JSON chat
│   │   ├── username_20250118_143022.mp4
│   │   └── username_20250118_143022_chat.json
│   └── postgres/             # Base de données
├── backend/                  # Code API
├── frontend/                 # Code interface
└── nginx/                    # Configuration proxy
```

## 💾 Format JSON chat

```json
[
  {
    "type": "comment",
    "timestamp": "2025-01-18T14:30:45.123Z",
    "user_id": "suspect123",
    "nickname": "Suspect Name",
    "message": "Message du chat"
  },
  {
    "type": "gift",
    "timestamp": "2025-01-18T14:31:12.456Z",
    "user_id": "buyer456",
    "gift_name": "Rose",
    "count": 1
  },
  {
    "type": "like",
    "timestamp": "2025-01-18T14:32:00.789Z",
    "user_id": "fan789",
    "count": 50
  }
]
```

## 🎬 Utilisation

### 1. Ajouter un compte à surveiller
1. Ouvrir http://100.64.0.2:5000
2. Section "Ajouter un compte"
3. Entrer le username TikTok (sans @)
4. Cliquer "Ajouter"

### 2. Activer/Désactiver la surveillance
- Cliquer sur le badge "Actif/Inactif" à côté du compte

### 3. Voir les lives en cours
- Indicateur rouge = compte en live
- Section "Chat en direct" apparaît automatiquement

### 4. Télécharger les enregistrements
1. Menu "Enregistrements"
2. Cliquer "📥 Vidéo" pour télécharger la vidéo
3. Cliquer "💬 Chat" pour voir le chat complet

## ⚠️ Important

### Ressources
- **RAM:** ~1.2 GB minimum
- **Stockage:** ~3-5 GB par heure de live (1080p)
- **CPU:** Moyen (encodage FFmpeg)

### Ports utilisés
- `100.64.0.2:5000` - Interface web
- `5432` - PostgreSQL (interne)
- `8000` - Backend API (interne)
- `3000` - Frontend (interne)

### Sauvegarde
```bash
# Backup base de données
docker exec tiktok-db pg_dump -U tiktok tiktok_monitor > backup.sql

# Backup enregistrements
tar -czf recordings_backup.tar.gz data/recordings/
```

## 🐛 Dépannage

### Les services ne démarrent pas
```bash
# Vérifier les logs
docker-compose logs

# Reconstruire
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Pas de connexion à TikTok
- Vérifier que le username est correct (sans @)
- Vérifier que le compte est bien en live
- Regarder les logs backend: `docker-compose logs backend`

### Base de données inaccessible
```bash
# Redémarrer PostgreSQL
docker-compose restart db

# Vérifier la santé
docker-compose ps
```

### Interface web ne charge pas
```bash
# Vérifier que nginx fonctionne
docker-compose logs nginx

# Redémarrer
docker-compose restart nginx frontend
```

## 📊 Monitoring

### Vérifier l'état des services
```bash
docker-compose ps
```

### Utilisation des ressources
```bash
docker stats
```

### Espace disque
```bash
du -sh /opt/tiktok-monitor/data/recordings/
```

## 🔒 Sécurité

- Accès limité à l'IP `100.64.0.2` (Tailscale)
- Pas d'exposition publique
- Base de données avec mot de passe
- Fichiers stockés localement

## 📝 Notes pour DR5-OA5

### Usage investigation
1. **Surveillance:** Ajouter les comptes suspects
2. **Capture:** Enregistrement automatique dès le début du live
3. **Analyse:** Chat en temps réel pour détecter activités suspectes
4. **Preuves:** Vidéo MP4 + JSON horodaté avec pseudos

### Formats acceptés juridiquement
- **Vidéo:** MP4 H.264 (standard)
- **Chat:** JSON horodaté (ISO 8601)
- **Métadonnées:** Username, timestamps, pseudos, messages

## 🆘 Support

En cas de problème:
1. Consulter les logs: `docker-compose logs -f`
2. Vérifier l'état: `docker-compose ps`
3. Redémarrer: `docker-compose restart`

---

**Version:** 1.0.0  
**Auteur:** Claude AI  
**Licence:** Usage DR5-OA5 Police Judiciaire Fédérale
