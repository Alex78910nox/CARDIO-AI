"""
CardioAI - Generar datos de prueba
===================================
Ejecutar: python seed_data.py
"""
import random, os, joblib, sys
from datetime import datetime, timedelta, timezone
from database import init_db, SessionLocal
from models import Paciente, Medico, Evaluacion, Consulta
import pandas as pd

random.seed(42)

model_path = os.path.join(os.path.dirname(__file__), "model.pkl")
model = joblib.load(model_path) if os.path.exists(model_path) else None

PACIENTES = [
    ("Juan Carlos", "Garcia", "Lopez", 55, 1, "555-123-4567", "juan.garcia@email.com"),
    ("Maria Guadalupe", "Hernandez", "Martinez", 62, 0, "555-234-5678", "maria.hernandez@email.com"),
    ("Pedro Antonio", "Ramirez", "Cruz", 45, 1, "555-345-6789", "pedro.ramirez@email.com"),
    ("Ana Sofia", "Torres", "Vazquez", 70, 0, "555-456-7890", "ana.torres@email.com"),
    ("Luis Angel", "Sanchez", "Diaz", 38, 1, "555-567-8901", "luis.sanchez@email.com"),
    ("Carmen Patricia", "Flores", "Gonzalez", 50, 0, "555-678-9012", "carmen.flores@email.com"),
    ("Miguel Angel", "Ortiz", "Ramos", 68, 1, "555-789-0123", "miguel.ortiz@email.com"),
    ("Diana Laura", "Reyes", "Mendoza", 33, 0, "555-890-1234", "diana.reyes@email.com"),
    ("Roberto Carlos", "Molina", "Castillo", 58, 1, "555-901-2345", "roberto.molina@email.com"),
    ("Veronica Elizabeth", "Gutierrez", "Navarro", 48, 0, "555-012-3456", "veronica.gutierrez@email.com"),
    ("Jose Francisco", "Dominguez", "Perez", 75, 1, "555-111-2222", "jose.dominguez@email.com"),
    ("Laura Beatriz", "Castro", "Jimenez", 29, 0, "555-333-4444", "laura.castro@email.com"),
]

MEDICOS = [
    ("Dr. Ricardo", "Mendoza", "Santos", "Cardiologia", "LIC-12345", "Hospital General"),
    ("Dra. Sofia", "Delgado", "Vega", "Medicina Interna", "LIC-23456", "Clinica del Corazon"),
    ("Dr. Arturo", "Castillo", "Lara", "Cardiologia Intervencionista", "LIC-34567", "Hospital Universitario"),
    ("Dra. Gabriela", "Paredes", "Orozco", "Medicina Familiar", "LIC-45678", "Centro Medico Nacional"),
]

def predecir(edad, sexo, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal):
    if model is None:
        return 0, 0.0
    df = pd.DataFrame([{
        "age": edad, "sex": sexo, "cp": cp, "trestbps": trestbps,
        "chol": chol, "fbs": fbs, "restecg": restecg, "thalach": thalach,
        "exang": exang, "oldpeak": oldpeak, "slope": slope, "ca": ca, "thal": thal
    }])
    proba = model.predict_proba(df)[0]
    pred = int(model.predict(df)[0])
    return pred, float(round(proba[1] * 100, 1))

def dias_atras(n):
    return datetime.now(timezone.utc) - timedelta(days=n)

def crear_datos():
    init_db()
    db = SessionLocal()

    # Limpiar datos existentes
    db.query(Consulta).delete()
    db.query(Evaluacion).delete()
    db.query(Paciente).delete()
    db.query(Medico).delete()
    db.commit()

    # Insertar medicos
    for nombres, ap, am, esp, lic, hosp in MEDICOS:
        m = Medico(nombres=nombres, apellido_paterno=ap, apellido_materno=am,
                   especialidad=esp, numero_licencia=lic, hospital=hosp,
                   created_at=dias_atras(random.randint(30, 60)))
        db.add(m)
    db.commit()
    medicos = db.query(Medico).all()
    print(f"Creados {len(medicos)} medicos")

    # Insertar pacientes
    paciente_ids = []
    for nombres, ap, am, edad, sexo, tel, email in PACIENTES:
        p = Paciente(nombres=nombres, apellido_paterno=ap, apellido_materno=am,
                     edad=edad, sexo=sexo, telefono=tel, email=email,
                     created_at=dias_atras(random.randint(10, 50)))
        db.add(p)
        db.flush()
        paciente_ids.append(p.id)
    db.commit()
    print(f"Creados {len(paciente_ids)} pacientes")

    # Evaluaciones - casos clinicos realistas
    # cada tupla: (paciente_index, edad, sexo, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal)
    casos = [
        # Paciente 0 - Juan (55, H) - riesgo alto
        (0, 55, 1, 2, 145, 280, 1, 0, 140, 1, 2.1, 1, 2, 3),
        # Paciente 0 - segunda evaluacion para seguimiento
        (0, 55, 1, 2, 150, 290, 1, 1, 135, 1, 2.4, 2, 2, 3),
        # Paciente 1 - Maria (62, M) - riesgo alto
        (1, 62, 0, 3, 160, 300, 0, 2, 120, 1, 3.0, 0, 3, 3),
        # Paciente 1 - segunda evaluacion
        (1, 62, 0, 3, 155, 295, 1, 2, 115, 1, 3.2, 0, 3, 3),
        # Paciente 2 - Pedro (45, H) - riesgo bajo
        (2, 45, 1, 0, 120, 180, 0, 1, 175, 0, 0.3, 2, 0, 2),
        # Paciente 2 - segunda evaluacion
        (2, 45, 1, 1, 118, 190, 0, 1, 170, 0, 0.5, 2, 0, 2),
        # Paciente 3 - Ana (70, M) - riesgo alto
        (3, 70, 0, 3, 170, 320, 1, 2, 110, 1, 3.5, 0, 3, 3),
        # Paciente 4 - Luis (38, H) - riesgo bajo
        (4, 38, 1, 0, 115, 165, 0, 0, 185, 0, 0.0, 2, 0, 1),
        # Paciente 4 - evaluacion posterior
        (4, 38, 1, 1, 120, 170, 0, 0, 180, 0, 0.2, 2, 0, 2),
        # Paciente 5 - Carmen (50, M) - riesgo medio-alto
        (5, 50, 0, 2, 140, 260, 0, 1, 150, 1, 1.8, 1, 1, 3),
        # Paciente 6 - Miguel (68, H) - riesgo alto
        (6, 68, 1, 3, 165, 310, 1, 2, 125, 1, 2.8, 0, 3, 3),
        # Paciente 7 - Diana (33, M) - riesgo bajo
        (7, 33, 0, 0, 110, 150, 0, 0, 190, 0, 0.0, 2, 0, 1),
        # Paciente 8 - Roberto (58, H) - riesgo alto
        (8, 58, 1, 2, 148, 275, 1, 1, 138, 1, 2.2, 1, 2, 3),
        # Paciente 9 - Veronica (48, M) - riesgo bajo
        (9, 48, 0, 0, 125, 200, 0, 1, 165, 0, 0.6, 1, 0, 2),
        # Paciente 10 - Jose (75, H) - riesgo alto
        (10, 75, 1, 3, 175, 340, 1, 2, 105, 1, 4.0, 0, 4, 3),
        # Paciente 11 - Laura (29, M) - riesgo bajo
        (11, 29, 0, 1, 108, 140, 0, 0, 195, 0, 0.0, 2, 0, 1),
        # Casos adicionales
        (2, 46, 1, 0, 122, 185, 0, 1, 172, 0, 0.4, 2, 0, 2),  # Pedro control
        (5, 51, 0, 2, 138, 255, 0, 1, 148, 1, 2.0, 1, 1, 3),  # Carmen control
        (3, 70, 0, 3, 172, 315, 1, 2, 108, 1, 3.8, 0, 3, 3),  # Ana control
        (0, 55, 1, 2, 142, 285, 1, 1, 142, 1, 2.0, 1, 2, 3),  # Juan control
        # Un par mas de evaluaciones variadas
        (4, 39, 1, 0, 118, 160, 0, 0, 182, 0, 0.1, 2, 0, 1),
        (1, 63, 0, 3, 158, 298, 1, 2, 118, 1, 3.1, 0, 3, 3),
    ]

    evaluacion_ids = []
    for idx, (pi, edad, sexo, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal) in enumerate(casos):
        pid = paciente_ids[pi]
        pred, prob = predecir(edad, sexo, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal)
        e = Evaluacion(
            paciente_id=pid, edad=edad, sex=sexo, cp=cp, trestbps=trestbps,
            chol=chol, fbs=fbs, restecg=restecg, thalach=thalach,
            exang=exang, oldpeak=oldpeak, slope=slope, ca=ca, thal=thal,
            prediccion=pred, probabilidad=prob,
            created_at=dias_atras(random.randint(0, 40))
        )
        db.add(e)
        db.flush()
        evaluacion_ids.append(e.id)
    db.commit()
    print(f"Creadas {len(evaluacion_ids)} evaluaciones")

    # Resumen de resultados
    altos = db.query(Evaluacion).filter(Evaluacion.prediccion == 1).count()
    bajos = db.query(Evaluacion).filter(Evaluacion.prediccion == 0).count()
    print(f"  -> Riesgo alto: {altos}, Riesgo bajo: {bajos}")

    # Consultas
    diagnosticos = [
        "Cardiopatia isquemica cronica. Se recomienda angiografia coronaria.",
        "Hipertension arterial sistemica no controlada. Ajustar medicacion.",
        "Paciente sano. Continuar con estilo de vida saludable.",
        "Enfermedad arterial coronaria de 3 vasos. Referir a cirugia de bypass.",
        "Insuficiencia cardiaca congestiva. Iniciar tratamiento con IECA y betabloqueadores.",
        "Angina de pecho estable. Manejo medico optimizado.",
        "Hipercolesterolemia familiar. Estatinas de alta intensidad.",
        "Paciente sin evidencia de enfermedad cardiovascular. Control anual.",
        "Arritmia cardiaca. Realizar Holter de 24 horas.",
        "Infarto agudo al miocardio previo. Rehabilitacion cardiaca.",
    ]
    tratamientos = [
        "AAS 100mg/dia, Atorvastatina 40mg/dia, Enalapril 10mg/dia. Dieta baja en sodio.",
        "Losartan 50mg/dia, Amlodipino 5mg/dia. Restriccion de sal y ejercicio moderado.",
        "Sin tratamiento farmacologico. Mantener IMC <25, ejercicio 30min/dia.",
        "Referir a cirugia cardiovascular. Mientras tanto, manejo medico optimo.",
        "Enalapril 20mg/dia, Carvedilol 12.5mg/dia, Furosemida 40mg/dia.",
        "Nitroglicerina sublingual PRN, Bisoprolol 5mg/dia. Evitar esfuerzos intensos.",
        "Rosuvastatina 20mg/dia, Ezetimiba 10mg/dia. Control de lipidos cada 3 meses.",
        "Sin tratamiento. Recomendar chequeo anual con perfil lipidico.",
        "Betabloqueador. Holter de 24 horas programado. Control en 1 mes.",
        "AAS 100mg/dia, Clopidogrel 75mg/dia, Atorvastatina 80mg/dia. Rehabilitacion cardiaca.",
    ]

    # Crear consultas solo para evaluaciones de alto riesgo y algunas de bajo
    consultas_creadas = 0
    for i, eid in enumerate(evaluacion_ids):
        # Crear consulta si es alto riesgo o aleatoriamente 30%
        e = db.query(Evaluacion).get(eid)
        if e.prediccion == 1 or random.random() < 0.3:
            med = random.choice(medicos)
            diag = random.choice(diagnosticos)
            trata = random.choice(tratamientos)
            c = Consulta(
                paciente_id=e.paciente_id, medico_id=med.id, evaluacion_id=eid,
                diagnostico=diag, tratamiento_recomendado=trata,
                notas=f"Paciente evaluado el {e.created_at.strftime('%d/%m/%Y') if e.created_at else '-'}. Seguimiento recomendado en 30 dias.",
                fecha=e.created_at + timedelta(days=random.randint(1, 5))
            )
            db.add(c)
            consultas_creadas += 1
    db.commit()
    print(f"Creadas {consultas_creadas} consultas")

    db.close()
    print("\nDatos de prueba insertados exitosamente!")
    print(f"\nResumen:")
    print(f"  Pacientes: {len(paciente_ids)}")
    print(f"  Medicos: {len(medicos)}")
    print(f"  Evaluaciones: {len(evaluacion_ids)}")
    print(f"  Consultas: {consultas_creadas}")

if __name__ == "__main__":
    crear_datos()
