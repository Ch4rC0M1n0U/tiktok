#!/bin/bash

echo "🎥 TikTok Live Monitor - DR5-OA5"
echo "================================"
echo ""

cd /opt/tiktok-monitor

# Check if Docker is running
if ! docker ps >/dev/null 2>&1; then
    echo "❌ Erreur: Docker n'est pas démarré"
    echo "   Démarrez Docker avec: sudo systemctl start docker"
    exit 1
fi

echo "🔨 Construction des conteneurs..."
docker-compose build

echo ""
echo "🚀 Démarrage des services..."
docker-compose up -d

echo ""
echo "⏳ Attente du démarrage complet (30 secondes)..."
sleep 30

echo ""
echo "✅ Installation terminée !"
echo ""
echo "📍 Interface web : http://100.64.0.2:5000"
echo ""
echo "📊 Vérification des services:"
docker-compose ps

echo ""
echo "📋 Commandes utiles:"
echo "   Voir les logs:    docker-compose logs -f"
echo "   Arrêter:          docker-compose down"
echo "   Redémarrer:       docker-compose restart"
echo ""
