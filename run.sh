#!/bin/bash
# Script de ejecución rápida para el Sistema de Gestión Residencial

echo "================================================"
echo "  SISTEMA DE GESTIÓN RESIDENCIAL"
echo "================================================"
echo ""

# Activar entorno virtual si existe
if [ -d ".venv" ]; then
    echo "[INFO] Activando entorno virtual..."
    source .venv/bin/activate
fi

# Verificar dependencias
echo "[INFO] Verificando dependencias..."
python3 -c "import customtkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[WARNING] customtkinter no está instalado"
    echo "[INFO] Instalando dependencias..."
    pip install -r requirements.txt
fi

echo ""
echo "[INFO] Iniciando aplicación..."
echo ""

# Ejecutar aplicación
python3 main.py
