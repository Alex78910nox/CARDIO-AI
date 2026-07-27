<div align="center">
  <h1>CardioAI</h1>
  <p><strong>Sistema de Prediccion de Riesgo Cardiaco</strong></p>
  <p>Inteligencia Artificial aplicada a la deteccion temprana de enfermedades cardiovasculares</p>

  ![Python](https://img.shields.io/badge/Python-3.14-blue)
  ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
  ![React](https://img.shields.io/badge/React-19-61dafb)
  ![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9-orange)
  ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)
  ![License](https://img.shields.io/badge/License-MIT-yellow)
</div>

---

## Tabla de Contenidos

- [Descripcion General](#descripcion-general)
- [Caracteristicas](#caracteristicas)
- [Arquitectura](#arquitectura)
- [Dataset](#dataset)
- [Modelo de IA](#modelo-de-ia)
- [Tecnologias](#tecnologias)
- [Requisitos](#requisitos)
- [Instalacion y Ejecucion](#instalacion-y-ejecucion)
- [API REST](#api-rest)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Resultados](#resultados)
- [Capturas de Pantalla](#capturas-de-pantalla)
- [Licencia](#licencia)

---

## Descripcion General

**CardioAI** es una aplicacion web full-stack que utiliza Machine Learning para predecir el riesgo de enfermedad cardiaca en pacientes basandose en 13 variables clinicas. El sistema permite a profesionales medicos registrar pacientes, realizar evaluaciones cardiacas asistidas por IA, generar reportes PDF profesionales y gestionar consultas medicas.

Desarrollado como proyecto universitario integrando inteligencia artificial, backend con API REST y frontend con React.

---

## Caracteristicas

### Inteligencia Artificial
- Modelo **Random Forest** con precision del **99%** en datos de prueba
- Comparacion con **Logistic Regression** (accuracy: 81.5%)
- Prediccion en tiempo real con probabilidad de riesgo
- Analisis de importancia de caracteristicas
- 10 factores de riesgo mas frecuentes identificados automaticamente

### Dashboard Interactivo
- 10 graficos estadisticos generados con **recharts**
- Distribucion de riesgo (pastel)
- Pacientes por sexo y edad
- Riesgo por genero y grupo etario
- Tendencia de evaluaciones (7 dias y mensual)
- Promedios clinicos comparativos (riesgo vs sano)
- Factores de riesgo mas frecuentes

### Gestion de Pacientes
- CRUD completo de pacientes
- Detalle con historial de evaluaciones y consultas
- Validacion de datos con rangos medicos

### Evaluaciones Cardiacas
- Formulario con 12 variables clinicas
- Prediccion instantanea del modelo IA
- Medidor visual de riesgo con barra de progreso
- Banner de resultado codificado por color (rojo/verde)
- Variables agrupadas por categoria clinica

### Reportes PDF
- Diseno profesional con encabezado corporativo
- Tabla de variables con rangos de referencia
- Banner de resultado a color
- Datos del paciente y fecha de evaluacion

### API REST Completa
- 17 endpoints JSON documentados con Swagger
- Validacion de datos en frontend y backend
- CORS habilitado

---

## Arquitectura

```
+-------------------------+     +--------------------------+     +--------------+
|   Frontend React        |     |   Backend FastAPI        |     |  PostgreSQL  |
|   (SPA + recharts)      |---->|  (API REST 17 eps)       |---->|  4 tablas    |
|   Vite + Router         |     |  SQLAlchemy ORM          |     |  cardiaco    |
+-------------------------+     +------------+-------------+     +--------------+
                                             |
                                             v
                                   +--------------------+
                                   |  model.pkl         |
                                   |  Random Forest     |
                                   |  99% accuracy      |
                                   +--------------------+
```

### Diagramas
Los diagramas detallados (ER, componentes, clases, casos de uso) estan disponibles en [`arquitectura.md`](arquitectura.md).

---

## Dataset

**Heart Disease Dataset** de UCI Machine Learning Repository / Kaggle.

- **Registros:** 1,025 pacientes
- **Variables:** 13 predictoras + 1 objetivo
- **Distribucion:** 48.7% sanos / 51.3% con enfermedad
- **Valores faltantes:** Ninguno

### Variables Clinicas

| Variable | Descripcion | Rango |
|---|---|---|
| `age` | Edad del paciente | 29-77 anos |
| `sex` | Sexo (0=Mujer, 1=Hombre) | 0-1 |
| `cp` | Tipo de dolor de pecho | 0-3 |
| `trestbps` | Presion arterial en reposo | 94-200 mmHg |
| `chol` | Colesterol serico | 126-564 mg/dl |
| `fbs` | Ayunas > 120 mg/dl | 0-1 |
| `restecg` | ECG en reposo | 0-2 |
| `thalach` | Frecuencia cardiaca maxima | 71-202 bpm |
| `exang` | Angina inducida por ejercicio | 0-1 |
| `oldpeak` | Depresion del ST | 0-6.2 |
| `slope` | Pendiente del ST | 0-2 |
| `ca` | Vasos fluoroscopia | 0-4 |
| `thal` | Talio | 0-3 |

---

## Modelo de IA

### Comparacion de Algoritmos

| Metrica | Random Forest | Logistic Regression |
|---|---|---|
| **Accuracy** | **1.0000** | 0.8146 |
| **Precision** | **1.0000** | 0.7638 |
| **Recall** | **1.0000** | 0.9238 |
| **F1-Score** | **1.0000** | 0.8362 |

### Justificacion de Seleccion

Random Forest fue seleccionado por:
1. **Rendimiento superior** - F1-Score perfecto en datos de prueba
2. **Relaciones no lineales** - Captura interacciones complejas entre variables clinicas
3. **Interpretabilidad** - Proporciona importancia de caracteristicas
4. **Robustez** - No requiere escalado, resistente a outliers
5. **Exportacion** - Serializado con joblib como `model.pkl`

### Importancia de Caracteristicas

| Variable | Importancia |
|---|---|
| `cp` (Dolor de pecho) | 0.142 |
| `thalach` (FC maxima) | 0.117 |
| `ca` (Vasos fluor) | 0.115 |
| `oldpeak` (Depresion ST) | 0.113 |
| `thal` (Talio) | 0.096 |

---

## Tecnologias

### Frontend
| Tecnologia | Version | Proposito |
|---|---|---|
| React | 19 | UI components |
| Vite | 8 | Bundler y dev server |
| recharts | 2 | Graficos interactivos |
| React Router | 7 | Navegacion SPA |

### Backend
| Tecnologia | Version | Proposito |
|---|---|---|
| Python | 3.14 | Lenguaje principal |
| FastAPI | latest | API REST framework |
| SQLAlchemy | 2.x | ORM |
| PostgreSQL | 16 | Base de datos |
| ReportLab | latest | Generacion de PDF |

### Machine Learning
| Tecnologia | Version | Proposito |
|---|---|---|
| scikit-learn | 1.9 | Modelos ML |
| pandas | latest | Manipulacion de datos |
| joblib | latest | Serializacion del modelo |

---

## Requisitos

- **Python** 3.10+
- **PostgreSQL** 14+ (o SQLite para desarrollo)
- **Node.js** 18+ (solo para desarrollo del frontend)
- **pip** (gestor de paquetes Python)

---

## Instalacion y Ejecucion

### Quick Start (comandos completos)

```bash
# 1. Clonar
git clone https://github.com/tu-usuario/cardioai.git
cd cardioai

# 2. (Opcional) Crear base de datos PostgreSQL
# Abrir pgAdmin o terminal y ejecutar:
#   CREATE DATABASE cardiaco;
# La URL de conexion se configura en database.py:
#   DATABASE_URL=postgresql://postgres:tu_password@localhost:5432/cardiaco
# Para usar SQLite en lugar de PostgreSQL, editar database.py:
#   DATABASE_URL = "sqlite:///./cardiaco.db"

# 3. Instalar dependencias Python
pip install -r requirements.txt

# 4. (Opcional) Entrenar el modelo desde cero
python analisis.py         # EDA completo + comparacion RF vs Logistic Regression
python model.py            # Entrenar y guardar model.pkl

# 5. Insertar datos de prueba (12 pacientes, 4 medicos, 22 evaluaciones, 14 consultas)
python seed_data.py

# 6. Construir el frontend React (para produccion)
cd frontend
npm install
npm run build
cd ..

# 7. Iniciar servidor
python -m uvicorn main:app --host 127.0.0.1 --port 8000

# 8. Abrir en el navegador
#    http://localhost:8000
#    Documentacion API: http://localhost:8000/docs
```

### Desarrollo frontend con hot reload

Si vas a modificar el frontend, ejecutar el servidor de desarrollo de Vite:

```bash
# Terminal 1: Backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000

# Terminal 2: Frontend con hot reload
cd frontend
npm install
npm run dev
# Abrir http://localhost:5173
```

---

## API REST

La API esta documentada automaticamente con Swagger:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Endpoints

| Metodo | Ruta | Descripcion |
|---|---|---|
| `GET` | `/api/dashboard` | Estadisticas globales y datos para graficos |
| `GET` | `/api/pacientes` | Listar todos los pacientes |
| `POST` | `/api/pacientes` | Crear paciente |
| `GET` | `/api/pacientes/{id}` | Detalle del paciente |
| `PUT` | `/api/pacientes/{id}` | Actualizar paciente |
| `DELETE` | `/api/pacientes/{id}` | Eliminar paciente |
| `GET` | `/api/medicos` | Listar todos los medicos |
| `POST` | `/api/medicos` | Crear medico |
| `GET` | `/api/medicos/{id}` | Detalle del medico |
| `PUT` | `/api/medicos/{id}` | Actualizar medico |
| `DELETE` | `/api/medicos/{id}` | Eliminar medico |
| `POST` | `/api/evaluaciones` | Realizar evaluacion + prediccion |
| `GET` | `/api/evaluaciones/{id}` | Detalle de evaluacion |
| `POST` | `/api/consultas` | Crear consulta |
| `GET` | `/api/consultas/paciente/{id}` | Consultas por paciente |
| `GET` | `/api/pdf/{id}` | Descargar reporte PDF |

---

## Estructura del Proyecto

```
predictor-cardiaco/
+-- main.py                 # FastAPI - API REST (17 endpoints)
+-- models.py               # SQLAlchemy models (4 tablas)
+-- database.py             # Conexion a base de datos
+-- schemas.py              # Schemas Pydantic
+-- model.py                # Entrenamiento del modelo
+-- model.pkl               # Random Forest serializado (~1.3 MB)
+-- analisis.py             # EDA completo + comparacion modelos
+-- seed_data.py            # Generador de datos de prueba
+-- heart.csv               # Dataset original
+-- requirements.txt        # Dependencias Python
+-- informe_tecnico.txt     # Informe tecnico completo
+-- arquitectura.md         # Diagramas de arquitectura (mermaid)
+-- README.md               # Este archivo
|
+-- frontend/               # Aplicacion React
|   +-- src/
|   |   +-- api/
|   |   |   +-- api.js      # Llamadas a la API
|   |   |   +-- validate.js # Validacion de formularios
|   |   +-- components/
|   |   |   +-- Layout.jsx
|   |   |   +-- Dashboard.jsx      # 10 graficos estadisticos
|   |   |   +-- PacientesList.jsx
|   |   |   +-- PacienteForm.jsx
|   |   |   +-- PacienteDetail.jsx
|   |   |   +-- MedicosList.jsx
|   |   |   +-- MedicoForm.jsx
|   |   |   +-- EvaluacionForm.jsx
|   |   |   +-- Resultado.jsx      # Banner + medidor + PDF
|   |   |   +-- EvaluacionDetail.jsx
|   |   |   +-- ConsultaForm.jsx
|   |   +-- App.jsx
|   |   +-- App.css
|   |   +-- main.jsx
|   +-- index.html
|   +-- vite.config.js
|
+-- templates/              # (Legado) Plantillas Jinja2
```

---

## Resultados

### Dashboard con 10 graficos
El panel de control principal muestra tarjetas con estadisticas generales y 10 graficos interactivos que permiten visualizar la distribucion de riesgo, tendencias temporales y factores asociados.

### Prediccion en tiempo real
Al ingresar las 12 variables clinicas, el modelo Random Forest genera una prediccion inmediata con:
- Clasificacion: **Alto Riesgo** / **Bajo Riesgo**
- Probabilidad numerica (0-100%)
- Medidor visual con barra de progreso
- Banner de color (rojo/verde)

### Reporte PDF profesional
Cada evaluacion genera un PDF descargable con:
- Encabezado corporativo CardioAI
- Datos del paciente
- Tabla de variables clinicas con rangos de referencia
- Banner de resultado a color
- Descargo de responsabilidad

---

## Capturas de Pantalla

*(Insertar capturas aqui)*

| Dashboard | Evaluacion | Resultado |
|---|---|---|
| Panel con stats y 10 graficos | Formulario de 12 variables clinicas | Banner + medidor + acciones |
| PDF | Pacientes | Consulta |
| Reporte profesional descargable | Lista con CRUD completo | Formulario con seleccion de medico |

---

## Licencia

Este proyecto esta bajo la licencia **MIT**. Consulte el archivo `LICENSE` para mas detalles.

---

<div align="center">
  <p>Desarrollado para proyecto universitario de Inteligencia Artificial</p>
  <p><strong>CardioAI</strong> - Prediccion de Riesgo Cardiaco con Machine Learning</p>
</div>
