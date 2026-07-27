# CardioAI — Arquitectura del Sistema

---

## a) Diagrama de Base de Datos (Entidad-Relación)

```mermaid
erDiagram
    PACIENTES {
        int id PK
        string nombres
        string apellido_paterno
        string apellido_materno
        int edad
        int sexo
        string telefono
        string email
        datetime created_at
    }

    MEDICOS {
        int id PK
        string nombres
        string apellido_paterno
        string apellido_materno
        string especialidad
        string numero_licencia
        string hospital
        datetime created_at
    }

    EVALUACIONES {
        int id PK
        int paciente_id FK
        int edad
        int sex
        int cp
        int trestbps
        int chol
        int fbs
        int restecg
        int thalach
        int exang
        float oldpeak
        int slope
        int ca
        int thal
        int prediccion
        float probabilidad
        datetime created_at
    }

    CONSULTAS {
        int id PK
        int paciente_id FK
        int medico_id FK
        int evaluacion_id FK
        text diagnostico
        text tratamiento_recomendado
        text notas
        datetime fecha
    }

    PACIENTES ||--o{ EVALUACIONES : tiene
    PACIENTES ||--o{ CONSULTAS : registra
    EVALUACIONES ||--o{ CONSULTAS : genera
    MEDICOS ||--o{ CONSULTAS : realiza
```

---

## b) Diagrama de Componentes

```mermaid
graph TB
    subgraph Frontend["Frontend React SPA"]
        A1[Componentes React<br/>Router + recharts]
        A2[Dashboard<br/>10 graficos]
        A3[CRUD Pacientes]
        A4[CRUD Medicos]
        A5[Evaluacion Form]
        A6[Resultado + Medidor]
        A7[Consulta Form]
    end

    subgraph Backend["Backend FastAPI"]
        B1[Router API REST<br/>17 endpoints]
        B2[Validacion Pydantic<br/>+ rangos clinicos]
        B3[SQLAlchemy ORM<br/>models.py]
        B4[PostgreSQL Conexion<br/>database.py]
    end

    subgraph IA["Servicio de IA"]
        C1[modelo.pkl<br/>Random Forest<br/>99% accuracy]
    end

    subgraph Storage["Persistencia"]
        D1[(PostgreSQL<br/>bd: cardiaco<br/>4 tablas)]
    end

    subgraph Reportes["Generacion PDF"]
        E1[ReportLab<br/>Reporte profesional<br/>Tabla + colores]
    end

    A1 -->|fetch /api/*| B1
    B1 -->|valida| B2
    B1 -->|ORM| B3
    B3 -->|SQL| D1
    B1 -->|joblib.load| C1
    C1 -->|predict_proba| B1
    B1 -->|canvas| E1
    E1 -->|PDF binario| B1
```

---

## c) Diagrama de Clases

```mermaid
classDiagram
    class Paciente {
        +int id
        +str nombres
        +str apellido_paterno
        +str apellido_materno
        +int edad
        +int sexo
        +str telefono
        +str email
        +datetime created_at
        +nombre_completo()
        +evaluaciones: List[Evaluacion]
        +consultas: List[Consulta]
    }

    class Medico {
        +int id
        +str nombres
        +str apellido_paterno
        +str apellido_materno
        +str especialidad
        +str numero_licencia
        +str hospital
        +datetime created_at
        +nombre_completo()
        +consultas: List[Consulta]
    }

    class Evaluacion {
        +int id
        +int paciente_id
        +int edad
        +int sex
        +int cp
        +int trestbps
        +int chol
        +int fbs
        +int restecg
        +int thalach
        +int exang
        +float oldpeak
        +int slope
        +int ca
        +int thal
        +int prediccion
        +float probabilidad
        +datetime created_at
        +consultas: List[Consulta]
    }

    class Consulta {
        +int id
        +int paciente_id
        +int medico_id
        +int evaluacion_id
        +str diagnostico
        +str tratamiento_recomendado
        +str notas
        +datetime fecha
    }

    class CardioPredictor {
        +model: RandomForest
        +cargar_modelo(path)
        +predecir(datos) -> dict
        +obtener_recomendacion(probabilidad) -> str
    }

    Paciente "1" --> "0..*" Evaluacion : tiene
    Paciente "1" --> "0..*" Consulta : registra
    Evaluacion "1" --> "0..*" Consulta : genera
    Medico "1" --> "0..*" Consulta : realiza
    CardioPredictor --> Evaluacion : genera prediccion
```

---

## d) Diagrama de Casos de Uso

```mermaid
usecaseDiagram
    actor Medico as "Medico\n(Cardiologo)"
    actor Admin as "Administrador\n(Sistema)"

    rectangle "Gestion de Pacientes" {
        usecase UC1 as "Registrar Paciente"
        usecase UC2 as "Ver Lista Pacientes"
        usecase UC3 as "Ver Detalle Paciente"
        usecase UC4 as "Eliminar Paciente"
    }

    rectangle "Evaluacion y Diagnostico" {
        usecase UC5 as "Realizar Evaluacion\n(ingresar 12 variables)"
        usecase UC6 as "Ver Prediccion IA\n(riesgo + probabilidad)"
        usecase UC7 as "Generar Consulta\n(asociar medico)"
        usecase UC8 as "Descargar PDF\n(reporte profesional)"
    }

    rectangle "Monitoreo" {
        usecase UC9 as "Ver Dashboard\n(10 graficos estadisticos)"
        usecase UC10 as "Ver Lista Medicos"
        usecase UC11 as "Registrar Medico"
    }

    Medico --> UC1
    Medico --> UC2
    Medico --> UC3
    Medico --> UC5
    Medico --> UC6
    Medico --> UC7
    Medico --> UC8
    Medico --> UC9

    Admin --> UC1
    Admin --> UC2
    Admin --> UC3
    Admin --> UC4
    Admin --> UC9
    Admin --> UC10
    Admin --> UC11
```

---

## Resumen de Tecnologías

| Componente | Tecnología |
|---|---|
| Frontend | React 19, Vite 8, recharts 2, React Router 7 |
| Backend | Python 3.14, FastAPI, Uvicorn |
| Base de Datos | PostgreSQL |
| ORM | SQLAlchemy 2.x |
| Modelo IA | scikit-learn (Random Forest, 99% accuracy) |
| Reportes | ReportLab (PDF con tabla y colores) |
| Serialización | joblib (.pkl) |
| Análisis | pandas, numpy, seaborn, matplotlib |
