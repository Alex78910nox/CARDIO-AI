import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getEvaluacion, getPdfUrl } from '../api/api';

export default function EvaluacionDetail() {
  const { id } = useParams();
  const [e, setE] = useState(null);

  useEffect(() => { getEvaluacion(id).then(setE); }, [id]);

  if (!e) return <div className="empty">Cargando...</div>;

  const alto = e.prediccion === 1;

  const vars = [
    { label: 'Edad', val: e.edad },
    { label: 'Sexo', val: e.sex === 1 ? 'Hombre' : 'Mujer' },
    { label: 'Dolor pecho', val: e.cp },
    { label: 'Presion', val: `${e.trestbps} mmHg` },
    { label: 'Colesterol', val: `${e.chol} mg/dl` },
    { label: 'Ayunas', val: e.fbs ? 'Si' : 'No' },
    { label: 'ECG reposo', val: e.restecg },
    { label: 'FC max', val: `${e.thalach} bpm` },
    { label: 'Angina ejer.', val: e.exang ? 'Si' : 'No' },
    { label: 'Depresion ST', val: e.oldpeak },
    { label: 'Pendiente ST', val: e.slope },
    { label: 'Vasos fluor', val: e.ca },
    { label: 'Talio', val: e.thal },
  ];

  return (
    <>
      <div className={`banner ${alto ? 'alto' : 'bajo'}`} style={{ padding: '1.2rem 1.5rem' }}>
        <h2 style={{ fontSize: '1.3rem' }}>{e.nombre_paciente} - {alto ? 'Riesgo Alto' : 'Riesgo Bajo'}</h2>
        <p className="prob">Probabilidad: {e.probabilidad}% | {new Date(e.created_at).toLocaleDateString()}</p>
      </div>

      <div className="card">
        <h3 className="section-title">Valores Clinicos</h3>
        <div className="var-grid">
          {vars.map((v) => (
            <div className="var-item" key={v.label}>
              <div className="val">{v.val}</div>
              <div className="lbl">{v.label}</div>
            </div>
          ))}
        </div>
      </div>

      <div style={{ display: 'flex', gap: '0.75rem', marginTop: '1.5rem', justifyContent: 'center' }}>
        <Link to={`/consulta/${e.paciente_id}/${e.id}`} className="btn btn-success">Generar Consulta</Link>
        <a href={getPdfUrl(e.id)} target="_blank" className="btn btn-outline">Descargar PDF</a>
        <Link to={`/pacientes/${e.paciente_id}`} className="btn btn-outline">Ver Paciente</Link>
      </div>
    </>
  );
}
