#!/bin/bash

echo "🔍 Vérification de l'installation TikTok Live Monitor"
echo "===================================================="
echo ""

cd /opt/tiktok-monitor

# Check Docker
echo "1️⃣ Vérification Docker..."
if ! command -v docker &> /dev/null; then
    echo "   ❌ Docker n'est pas installé"
    exit 1
fi

if ! docker ps >/dev/null 2>&1; then
    echo "   ❌ Docker n'est pas démarré"
    echo "      Démarrez avec: sudo systemctl start docker"
    exit 1
fi
echo "   ✅ Docker OK"

# Check docker-compose
echo ""
echo "2️⃣ Vérification docker-compose..."
if ! command -v docker-compose &> /dev/null; then
    echo "   ❌ docker-compose n'est pas installé"
    exit 1
fi
echo "   ✅ docker-compose OK"

# Check files
echo ""
echo "3️⃣ Vérification des fichiers..."
FILES=(
    "docker-compose.yml"
    "backend/Dockerfile"
    "backend/requirements.txt"
    "backend/api/main.py"
    "backend/models/database.py"
    "backend/services/tiktok_monitor.py"
    "backend/services/monitor_manager.py"
    "frontend/Dockerfile"
    "frontend/package.json"
    "frontend/src/main.js"
    "frontend/src/App.vue"
    "nginx/nginx.conf"
)

MISSING=0
for file in "${FILES[@]}"; do
    if [ ! -f "$file" ]; then
        echo "   ❌ Fichier manquant: $file"
        MISSING=1
    fi
done

if [ $MISSING -eq 0 ]; then
    echo "   ✅ Tous les fichiers sont présents"
else
    echo ""
    echo "   ❌ Des fichiers sont manquants. Réinstallation nécessaire."
    exit 1
fi

# Check directories
echo ""
echo "4️⃣ Vérification des répertoires..."
mkdir -p data/recordings data/postgres
echo "   ✅ Répertoires OK"

# Check port availability
echo ""
echo "5️⃣ Vérification de la disponibilité du port 5000..."
if lsof -Pi :5000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "   ⚠️  Le port 5000 est déjà utilisé"
    echo "      Processus utilisant le port:"
    lsof -Pi :5000 -sTCP:LISTEN | grep -v PID
else
    echo "   ✅ Port 5000 disponible"
fi

echo ""
echo "✅ Vérification terminée !"
echo ""
echo "📌 Prêt à démarrer avec:"
echo "   ./start.sh"
echo ""
