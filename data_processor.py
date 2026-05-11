"""
Sistema de Análisis de Valor Agregado Educativo
Procesador ETL de Datos ICFES Saber Pro 2022
Departamento de Sucre
"""

import pandas as pd
import numpy as np
from scipy import stats
import json
import os
import sys

class SaberProProcessor:
    """Procesador de datos Saber Pro con enfoque en Valor Agregado Educativo"""
    
    def __init__(self, filepath):
        self.filepath = filepath
        self.df = None
        self.sucre_df = None
        self.stats = {}
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
    def load_data(self):
        """Carga y parsea el archivo de datos"""
        print("📂 Cargando datos ICFES Saber Pro 2022...")
        
        if not os.path.exists(self.filepath):
            print(f"❌ ERROR: Archivo no encontrado: {self.filepath}")
            print(f"📂 Directorio actual: {self.base_dir}")
            print(f"📁 Archivos disponibles: {os.listdir(self.base_dir)}")
            sys.exit(1)
        
        # Cargar con separador punto y coma
        self.df = pd.read_csv(
            self.filepath,
            sep=';',
            encoding='utf-8',
            low_memory=False
        )
        
        print(f"✅ Datos cargados: {len(self.df):,} registros")
        print(f"📊 Columnas: {len(self.df.columns)}")
        
        return self
    
    def filter_sucre(self):
        """Filtra únicamente estudiantes del departamento de Sucre"""
        print("\n🔍 Filtrando departamento de Sucre...")
        
        # Filtrar por departamento de institución
        self.sucre_df = self.df[
            (self.df['estu_inst_departamento'] == 'SUCRE') |
            (self.df['estu_prgm_departamento'] == 'SUCRE')
        ].copy()
        
        print(f"✅ Registros Sucre: {len(self.sucre_df):,}")
        
        return self
        
    def clean_data(self):
        """Limpieza y preparación de datos"""
        print("\n🧹 Limpiando datos...")
        
        df = self.sucre_df
        
        # Convertir puntajes a numérico
        score_cols = [
            'mod_lectura_critica_punt',
            'mod_razona_cuantitat_punt',
            'mod_comuni_escrita_punt',
            'mod_competen_ciudada_punt',
            'mod_ingles_punt',
            'punt_global'
        ]
        
        for col in score_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Eliminar registros con puntajes faltantes en las 5 competencias
        df = df.dropna(subset=score_cols[:5])
        
        # Convertir estrato a numérico
        if 'fami_estratovivienda' in df.columns:
            df['estrato_num'] = df['fami_estratovivienda'].str.extract(r'(\d+)').astype(float)
        
        # Convertir INSE a numérico
        if 'estu_inse_individual' in df.columns:
            df['inse'] = pd.to_numeric(df['estu_inse_individual'], errors='coerce')
        
        self.sucre_df = df
        
        print(f"✅ Registros limpios: {len(df):,}")
        
        return self
    
    def calculate_descriptive_stats(self):
        """Calcula estadísticas descriptivas por institución y competencia"""
        print("\n📈 Calculando estadísticas descriptivas...")
        
        df = self.sucre_df
        
        # Agrupar por institución
        stats_by_inst = {}
        
        for inst in df['inst_nombre_institucion'].unique():
            inst_data = df[df['inst_nombre_institucion'] == inst]
            
            stats_by_inst[inst] = {
                'n_estudiantes': len(inst_data),
                'lectura_critica': {
                    'media': float(inst_data['mod_lectura_critica_punt'].mean()),
                    'mediana': float(inst_data['mod_lectura_critica_punt'].median()),
                    'std': float(inst_data['mod_lectura_critica_punt'].std()),
                    'min': float(inst_data['mod_lectura_critica_punt'].min()),
                    'max': float(inst_data['mod_lectura_critica_punt'].max())
                },
                'razonamiento_cuantitativo': {
                    'media': float(inst_data['mod_razona_cuantitat_punt'].mean()),
                    'mediana': float(inst_data['mod_razona_cuantitat_punt'].median()),
                    'std': float(inst_data['mod_razona_cuantitat_punt'].std()),
                    'min': float(inst_data['mod_razona_cuantitat_punt'].min()),
                    'max': float(inst_data['mod_razona_cuantitat_punt'].max())
                },
                'comunicacion_escrita': {
                    'media': float(inst_data['mod_comuni_escrita_punt'].mean()),
                    'mediana': float(inst_data['mod_comuni_escrita_punt'].median()),
                    'std': float(inst_data['mod_comuni_escrita_punt'].std()),
                    'min': float(inst_data['mod_comuni_escrita_punt'].min()),
                    'max': float(inst_data['mod_comuni_escrita_punt'].max())
                },
                'competencias_ciudadanas': {
                    'media': float(inst_data['mod_competen_ciudada_punt'].mean()),
                    'mediana': float(inst_data['mod_competen_ciudada_punt'].median()),
                    'std': float(inst_data['mod_competen_ciudada_punt'].std()),
                    'min': float(inst_data['mod_competen_ciudada_punt'].min()),
                    'max': float(inst_data['mod_competen_ciudada_punt'].max())
                },
                'ingles': {
                    'media': float(inst_data['mod_ingles_punt'].mean()),
                    'mediana': float(inst_data['mod_ingles_punt'].median()),
                    'std': float(inst_data['mod_ingles_punt'].std()),
                    'min': float(inst_data['mod_ingles_punt'].min()),
                    'max': float(inst_data['mod_ingles_punt'].max())
                },
                'global': {
                    'media': float(inst_data['punt_global'].mean()),
                    'mediana': float(inst_data['punt_global'].median()),
                    'std': float(inst_data['punt_global'].std())
                }
            }
        
        self.stats['por_institucion'] = stats_by_inst
        
        # Estadísticas globales de Sucre
        self.stats['sucre_global'] = {
            'n_estudiantes': len(df),
            'n_instituciones': df['inst_nombre_institucion'].nunique(),
            'lectura_critica_media': float(df['mod_lectura_critica_punt'].mean()),
            'razonamiento_cuantitativo_media': float(df['mod_razona_cuantitat_punt'].mean()),
            'comunicacion_escrita_media': float(df['mod_comuni_escrita_punt'].mean()),
            'competencias_ciudadanas_media': float(df['mod_competen_ciudada_punt'].mean()),
            'ingles_media': float(df['mod_ingles_punt'].mean()),
            'punt_global_media': float(df['punt_global'].mean())
        }
        
        print(f"✅ Estadísticas calculadas para {len(stats_by_inst)} instituciones")
        
        return self
    
    def calculate_value_added(self):
        """Calcula el valor agregado institucional (VAE simplificado)"""
        print("\n🎯 Calculando Valor Agregado Educativo...")
        
        df = self.sucre_df
        
        # Modelo simplificado de VAE: residuales de regresión controlando INSE
        value_added = {}
        
        for inst in df['inst_nombre_institucion'].unique():
            inst_data = df[df['inst_nombre_institucion'] == inst].copy()
            
            # Solo calcular si hay datos de INSE
            if inst_data['inse'].notna().sum() > 5:
                
                # Regresión simple: Puntaje Global ~ INSE
                valid_data = inst_data[['punt_global', 'inse']].dropna()
                
                if len(valid_data) > 5:
                    slope, intercept, r_value, p_value, std_err = stats.linregress(
                        valid_data['inse'],
                        valid_data['punt_global']
                    )
                    
                    # Puntaje predicho basado en INSE
                    predicted = slope * valid_data['inse'] + intercept
                    
                    # VAE = puntaje real - puntaje predicho (promedio de residuales)
                    residuals = valid_data['punt_global'] - predicted
                    vae = float(residuals.mean())
                    
                    value_added[inst] = {
                        'vae': vae,
                        'vae_std': float(residuals.std()),
                        'n': len(valid_data),
                        'r_squared': float(r_value ** 2)
                    }
        
        self.stats['valor_agregado'] = value_added
        
        print(f"✅ VAE calculado para {len(value_added)} instituciones")
        
        return self
    
    def export_results(self, output_path=None):
        """Exporta resultados a JSON"""
        if output_path is None:
            output_path = os.path.join(self.base_dir, 'sucre_analysis.json')
            
        print(f"\n💾 Exportando resultados a {output_path}...")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, indent=2, ensure_ascii=False)
        
        print("✅ Exportación completada")
        
        return self
    
    def export_csv(self, output_path=None):
        """Exporta datos limpios de Sucre a CSV"""
        if output_path is None:
            output_path = os.path.join(self.base_dir, 'sucre_data.csv')
            
        print(f"\n💾 Exportando datos a {output_path}...")
        
        self.sucre_df.to_csv(output_path, index=False, encoding='utf-8')
        
        print("✅ CSV exportado")
        
        return self
    
    def print_summary(self):
        """Imprime resumen de resultados"""
        print("\n" + "="*70)
        print("📊 RESUMEN EJECUTIVO - SABER PRO SUCRE 2022")
        print("="*70)
        
        global_stats = self.stats['sucre_global']
        
        print(f"\n👥 Total estudiantes: {global_stats['n_estudiantes']:,}")
        print(f"🏛️  Total instituciones: {global_stats['n_instituciones']}")
        
        print(f"\n📈 PROMEDIOS DEPARTAMENTALES:")
        print(f"   • Lectura Crítica: {global_stats['lectura_critica_media']:.1f}")
        print(f"   • Razonamiento Cuantitativo: {global_stats['razonamiento_cuantitativo_media']:.1f}")
        print(f"   • Comunicación Escrita: {global_stats['comunicacion_escrita_media']:.1f}")
        print(f"   • Competencias Ciudadanas: {global_stats['competencias_ciudadanas_media']:.1f}")
        print(f"   • Inglés: {global_stats['ingles_media']:.1f}")
        print(f"   • Puntaje Global: {global_stats['punt_global_media']:.1f}")
        
        if 'valor_agregado' in self.stats and self.stats['valor_agregado']:
            print(f"\n🎯 VALOR AGREGADO (VAE):")
            sorted_vae = sorted(
                self.stats['valor_agregado'].items(),
                key=lambda x: x[1]['vae'],
                reverse=True
            )
            
            print(f"\n   Top 3 instituciones (mayor VAE):")
            for i, (inst, data) in enumerate(sorted_vae[:3], 1):
                print(f"   {i}. {inst[:50]}")
                print(f"      VAE: {data['vae']:+.2f} puntos")
        
        print("\n" + "="*70)
        
        return self


# Ejecución principal
if __name__ == "__main__":
    # Buscar el archivo de datos en el directorio actual
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Posibles ubicaciones del archivo
    possible_paths = [
        os.path.join(base_dir, 'Examen_Saber_Pro_Genericas_2022.txt'),
        'Examen_Saber_Pro_Genericas_2022.txt',
    ]
    
    data_file = None
    for path in possible_paths:
        if os.path.exists(path):
            data_file = path
            break
    
    if data_file is None:
        print("❌ ERROR: No se encontró el archivo de datos ICFES")
        print(f"📂 Directorio actual: {base_dir}")
        print(f"📁 Archivos disponibles: {os.listdir(base_dir)}")
        print("\n💡 Asegúrese de que el archivo 'Examen_Saber_Pro_Genericas_2022.txt'")
        print("   está en el mismo directorio que este script.")
        sys.exit(1)
    
    processor = SaberProProcessor(data_file)
    
    (processor
        .load_data()
        .filter_sucre()
        .clean_data()
        .calculate_descriptive_stats()
        .calculate_value_added()
        .export_results()
        .export_csv()
        .print_summary())
    
    print("\n✅ Procesamiento completado exitosamente")
    print(f"📂 Archivos generados en: {base_dir}")
    print(f"   • sucre_analysis.json")
    print(f"   • sucre_data.csv")
    print(f"\n💡 Ahora puede ejecutar: python app.py\n")
