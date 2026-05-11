"""
API Backend Flask - Sistema de Valor Agregado Educativo
Universidad Nacional Abierta y a Distancia - UNAD
Proyecto de Grado - Rafael Ruiz Escorcia
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import pandas as pd
import json
import os

# Obtener el directorio actual del script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder='frontend/build', static_url_path='')
CORS(app)

# Rutas a archivos de datos (relativas al directorio del script)
ANALYSIS_FILE = os.path.join(BASE_DIR, 'sucre_analysis.json')
DATA_FILE = os.path.join(BASE_DIR, 'sucre_data.csv')

# Verificar que los archivos existen
if not os.path.exists(ANALYSIS_FILE):
    print(f"⚠️  ADVERTENCIA: No se encontró {ANALYSIS_FILE}")
    print(f"📂 Buscando en: {BASE_DIR}")
    print(f"📁 Archivos disponibles: {os.listdir(BASE_DIR)}")
    STATS_DATA = None
else:
    # Cargar datos procesados
    with open(ANALYSIS_FILE, 'r', encoding='utf-8') as f:
        STATS_DATA = json.load(f)
    print(f"✅ Datos de análisis cargados desde {ANALYSIS_FILE}")

if not os.path.exists(DATA_FILE):
    print(f"⚠️  ADVERTENCIA: No se encontró {DATA_FILE}")
    DF = None
else:
    DF = pd.read_csv(DATA_FILE)
    print(f"✅ Dataset cargado desde {DATA_FILE}")

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint de verificación de salud del API"""
    return jsonify({
        'status': 'ok' if STATS_DATA and DF is not None else 'warning',
        'message': 'Sistema de Valor Agregado Educativo - API funcionando',
        'version': '1.0.0',
        'data_loaded': {
            'analysis': STATS_DATA is not None,
            'dataset': DF is not None
        },
        'base_dir': BASE_DIR
    })

@app.route('/api/stats/global', methods=['GET'])
def get_global_stats():
    """Obtiene estadísticas globales del departamento de Sucre"""
    if not STATS_DATA:
        return jsonify({'error': 'Datos no disponibles. Ejecute data_processor.py primero.'}), 500
    return jsonify(STATS_DATA['sucre_global'])

@app.route('/api/stats/instituciones', methods=['GET'])
def get_institutions_stats():
    """Obtiene estadísticas por institución"""
    if not STATS_DATA:
        return jsonify({'error': 'Datos no disponibles. Ejecute data_processor.py primero.'}), 500
    return jsonify(STATS_DATA['por_institucion'])

@app.route('/api/stats/institucion/<institucion>', methods=['GET'])
def get_institution_detail(institucion):
    """Obtiene estadísticas detalladas de una institución específica"""
    if not STATS_DATA:
        return jsonify({'error': 'Datos no disponibles. Ejecute data_processor.py primero.'}), 500
    
    if institucion in STATS_DATA['por_institucion']:
        return jsonify(STATS_DATA['por_institucion'][institucion])
    return jsonify({'error': 'Institución no encontrada'}), 404

@app.route('/api/valor-agregado', methods=['GET'])
def get_value_added():
    """Obtiene el ranking de valor agregado institucional"""
    if not STATS_DATA:
        return jsonify({'error': 'Datos no disponibles. Ejecute data_processor.py primero.'}), 500
    
    if 'valor_agregado' not in STATS_DATA:
        return jsonify({'error': 'Datos de valor agregado no disponibles'}), 404
    
    # Convertir a lista ordenada
    vae_list = [
        {
            'institucion': inst,
            'vae': data['vae'],
            'vae_std': data['vae_std'],
            'n_estudiantes': data['n'],
            'r_squared': data['r_squared']
        }
        for inst, data in STATS_DATA['valor_agregado'].items()
    ]
    
    # Ordenar por VAE descendente
    vae_list.sort(key=lambda x: x['vae'], reverse=True)
    
    return jsonify(vae_list)

@app.route('/api/competencias/comparacion', methods=['GET'])
def get_competencies_comparison():
    """Obtiene comparación de competencias entre instituciones"""
    if not STATS_DATA:
        return jsonify({'error': 'Datos no disponibles. Ejecute data_processor.py primero.'}), 500
    
    competencias = [
        'lectura_critica',
        'razonamiento_cuantitativo',
        'comunicacion_escrita',
        'competencias_ciudadanas',
        'ingles'
    ]
    
    comparison = {}
    
    for inst, stats in STATS_DATA['por_institucion'].items():
        comparison[inst] = {
            comp: stats[comp]['media']
            for comp in competencias
        }
    
    return jsonify(comparison)

@app.route('/api/estudiantes/distribucion', methods=['GET'])
def get_students_distribution():
    """Obtiene distribución de estudiantes por institución"""
    if not STATS_DATA:
        return jsonify({'error': 'Datos no disponibles. Ejecute data_processor.py primero.'}), 500
    
    distribucion = {
        inst: stats['n_estudiantes']
        for inst, stats in STATS_DATA['por_institucion'].items()
    }
    
    return jsonify(distribucion)

@app.route('/api/datos/raw', methods=['GET'])
def get_raw_data():
    """Obtiene datos crudos filtrados (máximo 100 registros)"""
    if DF is None:
        return jsonify({'error': 'Dataset no disponible. Ejecute data_processor.py primero.'}), 500
    
    limit = int(request.args.get('limit', 100))
    offset = int(request.args.get('offset', 0))
    
    # Seleccionar columnas relevantes
    cols = [
        'inst_nombre_institucion',
        'estu_prgm_academico',
        'mod_lectura_critica_punt',
        'mod_razona_cuantitat_punt',
        'mod_comuni_escrita_punt',
        'mod_competen_ciudada_punt',
        'mod_ingles_punt',
        'punt_global',
        'estu_genero',
        'estrato_num',
        'inse'
    ]
    
    available_cols = [col for col in cols if col in DF.columns]
    
    data = DF[available_cols].iloc[offset:offset+limit]
    
    return jsonify({
        'total': len(DF),
        'data': data.to_dict(orient='records')
    })

@app.route('/api/export/json', methods=['GET'])
def export_json():
    """Exporta estadísticas completas en JSON"""
    if not STATS_DATA:
        return jsonify({'error': 'Datos no disponibles. Ejecute data_processor.py primero.'}), 500
    return jsonify(STATS_DATA)

# Ruta para servir el frontend HTML
@app.route('/', methods=['GET'])
def serve_dashboard():
    """Sirve el dashboard HTML"""
    index_path = os.path.join(BASE_DIR, 'index.html')
    if os.path.exists(index_path):
        return send_from_directory(BASE_DIR, 'index.html')
    else:
        return jsonify({
            'message': 'API Backend funcionando',
            'frontend': 'index.html no encontrado en este directorio',
            'tip': 'Acceda a /api/health para verificar el estado',
            'endpoints': [
                '/api/health',
                '/api/stats/global',
                '/api/valor-agregado',
                '/api/competencias/comparacion'
            ]
        })

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 Sistema de Valor Agregado Educativo - Backend API")
    print("="*70)
    
    if STATS_DATA:
        print(f"\n📊 Datos cargados:")
        print(f"   • Estudiantes: {STATS_DATA['sucre_global']['n_estudiantes']:,}")
        print(f"   • Instituciones: {STATS_DATA['sucre_global']['n_instituciones']}")
    else:
        print(f"\n⚠️  DATOS NO CARGADOS")
        print(f"   Por favor ejecute primero: python data_processor.py")
        print(f"   Los archivos deben estar en: {BASE_DIR}")
    
    print(f"\n📂 Directorio de trabajo: {BASE_DIR}")
    print(f"\n🌐 API iniciando en http://localhost:5000")
    print(f"📖 Health check: http://localhost:5000/api/health")
    print(f"📊 Dashboard: http://localhost:5000")
    print("\n" + "="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
