#!/bin/bash

echo "╔═══════════════════════════════════════════════════════════════════════╗"
echo "║  Sistema de Análisis de Valor Agregado Educativo - Sucre             ║"
echo "║  Universidad Nacional Abierta y a Distancia - UNAD                    ║"
echo "║  Proyecto de Grado - Rafael Roberto Ruiz Escorcia                     ║"
echo "╚═══════════════════════════════════════════════════════════════════════╝"
echo ""

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}🔧 Verificando dependencias...${NC}"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}⚠️  Python 3 no encontrado. Por favor instale Python 3.8+${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Python $(python3 --version) encontrado${NC}"

# Verificar pip
if ! command -v pip &> /dev/null; then
    echo -e "${YELLOW}⚠️  pip no encontrado${NC}"
    exit 1
fi

echo -e "${GREEN}✅ pip encontrado${NC}"

# Instalar dependencias si es necesario
echo -e "\n${BLUE}📦 Verificando paquetes de Python...${NC}"

python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚙️  Instalando Flask...${NC}"
    pip install flask --break-system-packages -q
fi

python3 -c "import flask_cors" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚙️  Instalando Flask-CORS...${NC}"
    pip install flask-cors --break-system-packages -q
fi

python3 -c "import pandas" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚙️  Instalando Pandas...${NC}"
    pip install pandas --break-system-packages -q
fi

python3 -c "import scipy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚙️  Instalando SciPy...${NC}"
    pip install scipy --break-system-packages -q
fi

echo -e "${GREEN}✅ Todas las dependencias instaladas${NC}"

# Verificar archivos necesarios
echo -e "\n${BLUE}📂 Verificando archivos del proyecto...${NC}"

if [ ! -f "/home/claude/sucre_analysis.json" ]; then
    echo -e "${YELLOW}⚠️  Archivo sucre_analysis.json no encontrado${NC}"
    echo -e "${BLUE}📊 Procesando datos...${NC}"
    
    if [ -f "/home/claude/data_processor.py" ]; then
        python3 /home/claude/data_processor.py
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✅ Datos procesados exitosamente${NC}"
        else
            echo -e "${YELLOW}⚠️  Error al procesar datos${NC}"
            exit 1
        fi
    else
        echo -e "${YELLOW}⚠️  data_processor.py no encontrado${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ Datos ya procesados${NC}"
fi

# Verificar archivos clave
FILES=("app.py" "index.html" "sucre_data.csv")
for file in "${FILES[@]}"; do
    if [ -f "/home/claude/$file" ]; then
        echo -e "${GREEN}✅ $file encontrado${NC}"
    else
        echo -e "${YELLOW}⚠️  $file no encontrado${NC}"
        exit 1
    fi
done

echo ""
echo "╔═══════════════════════════════════════════════════════════════════════╗"
echo "║  🚀 INICIANDO SERVIDOR BACKEND                                        ║"
echo "╚═══════════════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}🌐 El servidor estará disponible en:${NC}"
echo -e "   ${BLUE}http://localhost:5000${NC}"
echo ""
echo -e "${GREEN}📊 Dashboard web:${NC}"
echo -e "   ${BLUE}http://localhost:5000${NC}"
echo ""
echo -e "${GREEN}📡 Endpoints API disponibles:${NC}"
echo -e "   ${BLUE}http://localhost:5000/api/health${NC}"
echo -e "   ${BLUE}http://localhost:5000/api/stats/global${NC}"
echo -e "   ${BLUE}http://localhost:5000/api/valor-agregado${NC}"
echo ""
echo -e "${YELLOW}💡 Presiona Ctrl+C para detener el servidor${NC}"
echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

# Iniciar servidor
cd /home/claude
python3 app.py
