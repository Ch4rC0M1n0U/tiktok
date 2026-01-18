#!/bin/bash

echo "🛑 Arrêt de TikTok Live Monitor"
echo "================================"
echo ""

cd /opt/tiktok-monitor

echo "🔄 Arrêt des conteneurs..."
docker-compose down

echo ""
echo "✅ Tous les services sont arrêtés"
echo ""
echo "📊 Options:"
echo "   Redémarrer:           ./start.sh"
echo "   Nettoyer tout:        docker-compose down -v"
echo "   Supprimer images:     docker-compose down --rmi all"
echo ""
