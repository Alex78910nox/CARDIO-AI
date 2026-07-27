import os, io
import joblib
import pandas as pd
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import Response, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from database import init_db, get_db
from models import Paciente, Medico, Evaluacion, Consulta

app = FastAPI(title="CardioAI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model_path = os.path.join(os.path.dirname(__file__), "model.pkl")
model = joblib.load(model_path) if os.path.exists(model_path) else None

@app.on_event("startup")
def startup():
    init_db()

# ── Dashboard ──
@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    total_pacientes = db.query(Paciente).count()
    total_medicos = db.query(Medico).count()
    total_evaluaciones = db.query(Evaluacion).count()
    alto_riesgo = db.query(Evaluacion).filter(Evaluacion.prediccion == 1).count()
    bajo_riesgo = total_evaluaciones - alto_riesgo

    rows = (
        db.query(Paciente, Evaluacion)
        .join(Evaluacion, Paciente.id == Evaluacion.paciente_id)
        .filter(Evaluacion.prediccion == 1)
        .order_by(Evaluacion.probabilidad.desc())
        .limit(10).all()
    )
    pacientes_riesgo = [
        {"id": p.id, "nombre": p.nombre_completo, "probabilidad": e.probabilidad}
        for p, e in rows
    ]

    # Sexo distribution
    hombres = db.query(Paciente).filter(Paciente.sexo == 1).count()
    mujeres = total_pacientes - hombres

    # Age groups
    from sqlalchemy import func, case
    age_groups = db.query(
        case(
            (Paciente.edad < 40, "18-39"),
            (Paciente.edad < 55, "40-54"),
            (Paciente.edad < 65, "55-64"),
            else_="65+"
        ).label("grupo"),
        func.count(Paciente.id).label("total")
    ).group_by("grupo").all()
    edades = [{"grupo": g, "total": t} for g, t in age_groups]

    # Evaluations by sex / risk
    riesgo_sexo = db.query(
        Paciente.sexo, Evaluacion.prediccion, func.count(Evaluacion.id)
    ).join(Evaluacion, Paciente.id == Evaluacion.paciente_id
    ).group_by(Paciente.sexo, Evaluacion.prediccion).all()
    riesgo_sexo_data = {"hombres_riesgo": 0, "mujeres_riesgo": 0, "hombres_sano": 0, "mujeres_sano": 0}
    for sexo, pred, cnt in riesgo_sexo:
        if sexo == 1 and pred == 1: riesgo_sexo_data["hombres_riesgo"] = cnt
        elif sexo == 1 and pred == 0: riesgo_sexo_data["hombres_sano"] = cnt
        elif sexo == 0 and pred == 1: riesgo_sexo_data["mujeres_riesgo"] = cnt
        elif sexo == 0 and pred == 0: riesgo_sexo_data["mujeres_sano"] = cnt

    # Risk by age group
    riesgo_edad = db.query(
        case(
            (Paciente.edad < 40, "18-39"),
            (Paciente.edad < 55, "40-54"),
            (Paciente.edad < 65, "55-64"),
            else_="65+"
        ).label("grupo"),
        Evaluacion.prediccion, func.count(Evaluacion.id)
    ).join(Evaluacion, Paciente.id == Evaluacion.paciente_id
    ).group_by("grupo", Evaluacion.prediccion).all()
    edad_riesgo_map = {}
    for g, pred, cnt in riesgo_edad:
        if g not in edad_riesgo_map: edad_riesgo_map[g] = {"grupo": g, "Sano": 0, "Riesgo": 0}
        if pred == 1: edad_riesgo_map[g]["Riesgo"] = cnt
        else: edad_riesgo_map[g]["Sano"] = cnt
    riesgo_edad_data = sorted(edad_riesgo_map.values(), key=lambda x: x["grupo"])

    # Evaluation trends (last 7 days)
    from datetime import datetime, timedelta, timezone
    today = datetime.now(timezone.utc)
    trends = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        count = db.query(Evaluacion).filter(
            Evaluacion.created_at >= day_start,
            Evaluacion.created_at < day_end
        ).count()
        trends.append({"fecha": day_start.strftime("%d/%m"), "evaluaciones": count})
    # Also total evaluations by month for a longer view
    from sqlalchemy import extract
    meses = db.query(
        extract("year", Evaluacion.created_at).label("anio"),
        extract("month", Evaluacion.created_at).label("mes"),
        func.count(Evaluacion.id).label("total")
    ).group_by("anio", "mes").order_by("anio", "mes").all()
    tendencia_mensual = [{"mes": f"{int(m)}/{int(a)-2000}", "total": t} for a, m, t in meses]

    # Top risk factors from latest 100 evaluations
    evals = db.query(Evaluacion).order_by(Evaluacion.created_at.desc()).limit(100).all()
    factor_map = {"cp": "Dolor pecho", "ca": "Vasos fluor", "oldpeak": "Depresion ST", "thal": "Talio", "exang": "Angina"}
    factores = {}
    for e in evals:
        if e.prediccion == 1:
            for col, label in factor_map.items():
                val = getattr(e, col, 0)
                if val > (1 if col != "oldpeak" else 0.5):
                    factores[label] = factores.get(label, 0) + 1
    top_factores = sorted(factores.items(), key=lambda x: -x[1])[:5]

    # Clinical averages comparison (risk vs no risk)
    campos = [("edad", "Edad"), ("trestbps", "Presion"), ("chol", "Colesterol"), ("thalach", "FC Max")]
    promedios_riesgo = {}
    promedios_sano = {}
    for col, label in campos:
        avg_riesgo = db.query(func.avg(getattr(Evaluacion, col))).filter(Evaluacion.prediccion == 1).scalar() or 0
        avg_sano = db.query(func.avg(getattr(Evaluacion, col))).filter(Evaluacion.prediccion == 0).scalar() or 0
        promedios_riesgo[label] = round(float(avg_riesgo), 1)
        promedios_sano[label] = round(float(avg_sano), 1)
    comparativa = [{"variable": k, "Riesgo": promedios_riesgo[k], "Sano": promedios_sano[k]} for k in promedios_riesgo]

    # CP distribution (chest pain types) in risk patients
    cp_dist = db.query(Evaluacion.cp, Evaluacion.prediccion, func.count(Evaluacion.id)
    ).group_by(Evaluacion.cp, Evaluacion.prediccion).all()
    cp_map = {0: "Angina tipica", 1: "Angina atipica", 2: "Dolor no anginal", 3: "Asintomatico"}
    cp_riesgo = {}
    for cp_val, pred, cnt in cp_dist:
        label = cp_map.get(cp_val, f"Tipo {cp_val}")
        key = f"{label}|{pred}"
        cp_riesgo[key] = cnt
    cp_data = []
    for i in range(4):
        label = cp_map.get(i, f"Tipo {i}")
        sano = cp_riesgo.get(f"{label}|0", 0)
        riesgo = cp_riesgo.get(f"{label}|1", 0)
        cp_data.append({"tipo": label, "Sano": sano, "Riesgo": riesgo})

    return {
        "total_pacientes": total_pacientes,
        "total_medicos": total_medicos,
        "total_evaluaciones": total_evaluaciones,
        "alto_riesgo": alto_riesgo,
        "bajo_riesgo": bajo_riesgo,
        "pacientes_riesgo": pacientes_riesgo,
        "hombres": hombres, "mujeres": mujeres,
        "edades": edades,
        "riesgo_sexo": riesgo_sexo_data,
        "top_factores": [{"factor": f, "casos": c} for f, c in top_factores],
        "riesgo_edad": riesgo_edad_data,
        "tendencias": trends,
        "tendencia_mensual": tendencia_mensual,
        "comparativa": comparativa,
        "cp_distribucion": cp_data,
    }

# ── Pacientes ──
@app.get("/api/pacientes")
def listar_pacientes(db: Session = Depends(get_db)):
    pacientes = db.query(Paciente).order_by(Paciente.created_at.desc()).all()
    return [
        {"id": p.id, "nombre": p.nombre_completo, "edad": p.edad,
         "sexo": p.sexo, "telefono": p.telefono, "email": p.email,
         "created_at": p.created_at.isoformat() if p.created_at else None}
        for p in pacientes
    ]

@app.post("/api/pacientes")
def crear_paciente(data: dict, db: Session = Depends(get_db)):
    errs = []
    if not data.get("nombres") or len(str(data.get("nombres", "")).strip()) < 2:
        errs.append("nombres: mínimo 2 caracteres")
    if not data.get("apellido_paterno") or len(str(data.get("apellido_paterno", "")).strip()) < 2:
        errs.append("apellido_paterno: mínimo 2 caracteres")
    edad = data.get("edad")
    if edad is None or not isinstance(edad, (int, float)) or edad < 1 or edad > 120:
        errs.append("edad: debe ser entre 1 y 120")
    if errs:
        raise HTTPException(status_code=422, detail=errs)
    p = Paciente(**{k: v for k, v in data.items() if hasattr(Paciente, k)})
    db.add(p); db.commit(); db.refresh(p)
    return {"id": p.id, "nombre": p.nombre_completo}

@app.get("/api/pacientes/{id}")
def detalle_paciente(id: int, db: Session = Depends(get_db)):
    p = db.query(Paciente).get(id)
    if not p:
        return {"error": "No encontrado"}
    evals = db.query(Evaluacion).filter(Evaluacion.paciente_id == id).order_by(Evaluacion.created_at.desc()).all()
    consultas = db.query(Consulta).filter(Consulta.paciente_id == id).order_by(Consulta.fecha.desc()).all()
    return {
        "id": p.id, "nombres": p.nombres, "apellido_paterno": p.apellido_paterno,
        "apellido_materno": p.apellido_materno, "edad": p.edad, "sexo": p.sexo,
        "telefono": p.telefono, "email": p.email,
        "evaluaciones": [
            {"id": e.id, "prediccion": e.prediccion, "probabilidad": e.probabilidad,
             "created_at": e.created_at.isoformat() if e.created_at else None}
            for e in evals
        ],
        "consultas": [
            {"id": c.id, "medico_id": c.medico_id, "diagnostico": c.diagnostico,
             "fecha": c.fecha.isoformat() if c.fecha else None}
            for c in consultas
        ]
    }

@app.put("/api/pacientes/{id}")
def actualizar_paciente(id: int, data: dict, db: Session = Depends(get_db)):
    p = db.query(Paciente).get(id)
    if not p:
        return {"error": "No encontrado"}
    for k, v in data.items():
        if hasattr(p, k):
            setattr(p, k, v)
    db.commit()
    return {"ok": True}

@app.delete("/api/pacientes/{id}")
def eliminar_paciente(id: int, db: Session = Depends(get_db)):
    p = db.query(Paciente).get(id)
    if p:
        db.delete(p); db.commit()
    return {"ok": True}

# ── Medicos ──
@app.get("/api/medicos")
def listar_medicos(db: Session = Depends(get_db)):
    medicos = db.query(Medico).order_by(Medico.created_at.desc()).all()
    return [
        {"id": m.id, "nombre": m.nombre_completo, "especialidad": m.especialidad,
         "numero_licencia": m.numero_licencia, "hospital": m.hospital,
         "created_at": m.created_at.isoformat() if m.created_at else None}
        for m in medicos
    ]

@app.post("/api/medicos")
def crear_medico(data: dict, db: Session = Depends(get_db)):
    errs = []
    if not data.get("nombres") or len(str(data.get("nombres", "")).strip()) < 2:
        errs.append("nombres: mínimo 2 caracteres")
    if not data.get("apellido_paterno") or len(str(data.get("apellido_paterno", "")).strip()) < 2:
        errs.append("apellido_paterno: mínimo 2 caracteres")
    if errs:
        raise HTTPException(status_code=422, detail=errs)
    m = Medico(**{k: v for k, v in data.items() if hasattr(Medico, k)})
    db.add(m); db.commit(); db.refresh(m)
    return {"id": m.id, "nombre": m.nombre_completo}

@app.get("/api/medicos/{id}")
def detalle_medico(id: int, db: Session = Depends(get_db)):
    m = db.query(Medico).get(id)
    if not m:
        return {"error": "No encontrado"}
    consultas = db.query(Consulta).filter(Consulta.medico_id == id).count()
    return {
        "id": m.id, "nombres": m.nombres, "apellido_paterno": m.apellido_paterno,
        "apellido_materno": m.apellido_materno, "especialidad": m.especialidad,
        "numero_licencia": m.numero_licencia, "hospital": m.hospital,
        "total_consultas": consultas
    }

@app.put("/api/medicos/{id}")
def actualizar_medico(id: int, data: dict, db: Session = Depends(get_db)):
    m = db.query(Medico).get(id)
    if not m:
        return {"error": "No encontrado"}
    for k, v in data.items():
        if hasattr(m, k):
            setattr(m, k, v)
    db.commit()
    return {"ok": True}

@app.delete("/api/medicos/{id}")
def eliminar_medico(id: int, db: Session = Depends(get_db)):
    m = db.query(Medico).get(id)
    if m:
        db.delete(m); db.commit()
    return {"ok": True}

# ── Evaluaciones ──
@app.post("/api/evaluaciones")
def crear_evaluacion(data: dict, db: Session = Depends(get_db)):
    pid = data.get("paciente_id")
    if not pid:
        raise HTTPException(status_code=422, detail="paciente_id es requerido")
    paciente = db.query(Paciente).get(pid)
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    # Validar rangos clinicos
    clinic_ranges = [
        ("edad", 1, 120), ("cp", 0, 3), ("trestbps", 50, 250),
        ("chol", 50, 600), ("fbs", 0, 1), ("restecg", 0, 2),
        ("thalach", 30, 250), ("exang", 0, 1), ("oldpeak", 0, 7),
        ("slope", 0, 2), ("ca", 0, 4), ("thal", 0, 3),
    ]
    errs = []
    for campo, lo, hi in clinic_ranges:
        val = data.get(campo)
        if val is None:
            errs.append(f"{campo}: requerido")
        else:
            try:
                nv = float(val) if campo == "oldpeak" else int(val)
                if nv < lo or nv > hi:
                    errs.append(f"{campo}: debe estar entre {lo} y {hi}")
            except (ValueError, TypeError):
                errs.append(f"{campo}: valor inválido")
    if errs:
        raise HTTPException(status_code=422, detail=errs)
    row = {
        "age": data["edad"], "sex": paciente.sexo, "cp": data["cp"],
        "trestbps": data["trestbps"], "chol": data["chol"], "fbs": data["fbs"],
        "restecg": data["restecg"], "thalach": data["thalach"],
        "exang": data["exang"], "oldpeak": data["oldpeak"],
        "slope": data["slope"], "ca": data["ca"], "thal": data["thal"]
    }
    df = pd.DataFrame([row])
    proba = model.predict_proba(df)[0]
    pred = int(model.predict(df)[0])
    riesgo = float(round(proba[1] * 100, 1))

    e = Evaluacion(
        paciente_id=data["paciente_id"], edad=data["edad"], sex=paciente.sexo,
        cp=data["cp"], trestbps=data["trestbps"], chol=data["chol"],
        fbs=data["fbs"], restecg=data["restecg"], thalach=data["thalach"],
        exang=data["exang"], oldpeak=data["oldpeak"], slope=data["slope"],
        ca=data["ca"], thal=data["thal"], prediccion=pred, probabilidad=riesgo
    )
    db.add(e); db.commit(); db.refresh(e)
    return {"id": e.id, "prediccion": pred, "probabilidad": riesgo,
            "nombre_paciente": paciente.nombre_completo}

@app.get("/api/evaluaciones/{id}")
def detalle_evaluacion(id: int, db: Session = Depends(get_db)):
    e = db.query(Evaluacion).get(id)
    if not e:
        return {"error": "No encontrado"}
    p = db.query(Paciente).get(e.paciente_id)
    return {
        "id": e.id, "paciente_id": e.paciente_id,
        "nombre_paciente": p.nombre_completo if p else "",
        "edad": e.edad, "sex": e.sex, "cp": e.cp, "trestbps": e.trestbps,
        "chol": e.chol, "fbs": e.fbs, "restecg": e.restecg,
        "thalach": e.thalach, "exang": e.exang, "oldpeak": e.oldpeak,
        "slope": e.slope, "ca": e.ca, "thal": e.thal,
        "prediccion": e.prediccion, "probabilidad": e.probabilidad,
        "created_at": e.created_at.isoformat() if e.created_at else None
    }

# ── Consultas ──
@app.post("/api/consultas")
def crear_consulta(data: dict, db: Session = Depends(get_db)):
    errs = []
    if not data.get("medico_id"):
        errs.append("medico_id: requerido")
    if not data.get("diagnostico") or len(str(data.get("diagnostico", "")).strip()) < 5:
        errs.append("diagnostico: mínimo 5 caracteres")
    if not data.get("tratamiento_recomendado") or len(str(data.get("tratamiento_recomendado", "")).strip()) < 5:
        errs.append("tratamiento_recomendado: mínimo 5 caracteres")
    if errs:
        raise HTTPException(status_code=422, detail=errs)
    c = Consulta(**{k: v for k, v in data.items() if hasattr(Consulta, k)})
    db.add(c); db.commit(); db.refresh(c)
    return {"id": c.id, "ok": True}

@app.get("/api/consultas/paciente/{paciente_id}")
def consultas_por_paciente(paciente_id: int, db: Session = Depends(get_db)):
    consultas = db.query(Consulta).filter(Consulta.paciente_id == paciente_id).order_by(Consulta.fecha.desc()).all()
    return [
        {"id": c.id, "medico_id": c.medico_id, "evaluacion_id": c.evaluacion_id,
         "diagnostico": c.diagnostico, "tratamiento_recomendado": c.tratamiento_recomendado,
         "fecha": c.fecha.isoformat() if c.fecha else None}
        for c in consultas
    ]

# ── PDF ──
@app.get("/api/pdf/{evaluacion_id}")
def generar_pdf(evaluacion_id: int, db: Session = Depends(get_db)):
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.lib.units import mm
    from reportlab.platypus import Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    e = db.query(Evaluacion).get(evaluacion_id)
    p = db.query(Paciente).get(e.paciente_id)
    NAVY = HexColor("#0f3b5e")
    RED = HexColor("#dc3545")
    GREEN = HexColor("#28a745")
    GRAY = HexColor("#f0f0f0")

    alto = e.prediccion == 1
    color_riesgo = RED if alto else GREEN
    resultado_txt = "REQUIERE ATENCION CARDIOLOGICA URGENTE" if alto else "RIESGO BAJO - Sin urgencia"
    nivel_txt = "ALTO" if alto else "BAJO"

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    # ── Header bar ──
    c.setFillColor(NAVY)
    c.rect(0, h - 70, w, 70, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, h - 48, "CardioAI - Reporte de Evaluacion Cardiaca")
    c.setFont("Helvetica", 9)
    c.drawString(50, h - 26, "Sistema de Prediccion de Riesgo Cardiaco")

    # ── Patient info ──
    y = h - 100
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Datos del Paciente")
    c.setFillColor(black)
    c.setFont("Helvetica", 11)
    c.drawString(50, y - 22, f"Paciente: {p.nombre_completo}")
    c.drawString(50, y - 40, f"Edad: {p.edad} anos")
    c.drawString(50, y - 58, f"Sexo: {'Masculino' if p.sexo == 1 else 'Femenino'}")
    c.drawString(300, y - 22, f"Evaluacion #{e.id}")
    c.drawString(300, y - 40, f"Fecha: {e.created_at.strftime('%d/%m/%Y %H:%M') if e.created_at else '-'}")

    # ── Result banner ──
    y2 = y - 95
    c.setFillColor(color_riesgo)
    c.roundRect(50, y2 - 55, w - 100, 55, 8, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(70, y2 - 22, f"Resultado: {resultado_txt}")
    c.setFont("Helvetica", 12)
    c.drawString(70, y2 - 42, f"Nivel de Riesgo: {nivel_txt}  |  Probabilidad: {e.probabilidad}%")

    # ── Clinical variables table ──
    y3 = y2 - 120
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y3, "Valores Clinicos")

    rows = [
        ["Variable", "Valor", "Unidad", "Rango Ref."],
        ["Edad", str(e.edad), "años", "-"],
        ["Sexo", "Masculino" if e.sex == 1 else "Femenino", "-", "-"],
        ["Tipo dolor pecho", str(e.cp), "0-3", "-"],
        ["Presion reposo", str(e.trestbps), "mmHg", "90-140"],
        ["Colesterol", str(e.chol), "mg/dl", "125-240"],
        ["Ayunas >120", "Si" if e.fbs else "No", "-", "-"],
        ["ECG reposo", str(e.restecg), "0-2", "-"],
        ["FC Maxima", str(e.thalach), "bpm", "100-200"],
        ["Angina ejercicio", "Si" if e.exang else "No", "-", "-"],
        ["Depresion ST", str(e.oldpeak), "mm", "0-2"],
        ["Pendiente ST", str(e.slope), "0-2", "-"],
        ["Vasos fluor", str(e.ca), "0-4", "0"],
        ["Talio", str(e.thal), "0-3", "-"],
    ]

    col_w = [130, 70, 80, 90]
    tbl = Table(rows, colWidths=col_w)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#cccccc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, GRAY]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    tbl.wrapOn(c, w, h)
    th = sum(tbl._rowHeights) if hasattr(tbl, '_rowHeights') and tbl._rowHeights else len(rows) * 20
    tbl.drawOn(c, 50, y3 - th - 20)

    # ── Footer ──
    c.setFillColor(HexColor("#999999"))
    c.setFont("Helvetica", 8)
    c.drawString(50, 40, "CardioAI - Sistema de Prediccion de Riesgo Cardiaco")
    c.drawString(50, 28, "Este reporte es una herramienta de apoyo diagnostico. No reemplaza la opinion de un profesional de la salud.")
    c.drawRightString(w - 50, 28, f"Generado: {e.created_at.strftime('%d/%m/%Y %H:%M') if e.created_at else '-'}")

    c.save()
    buf.seek(0)
    return Response(content=buf.getvalue(), media_type="application/pdf",
                    headers={"Content-Disposition": f"inline; filename=reporte_{evaluacion_id}.pdf"})

# ── Servir React (catch-all) ──
dist_index = os.path.join(os.path.dirname(__file__), "frontend", "dist", "index.html")
@app.get("/{full_path:path}")
async def serve_react(full_path: str):
    if full_path.startswith("api/"):
        return Response(status_code=404)
    if os.path.exists(dist_index):
        return FileResponse(dist_index, media_type="text/html")
    return {"error": "Frontend no construido. Ejecute 'npm run build' en frontend/"}
