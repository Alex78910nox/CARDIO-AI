import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getEvaluacion, getPdfUrl } from '../api/api';

const GROUPS = [
  { label: 'Datos del Paciente', keys: ['edad', 'sex'] },
  { label: 'Signos Vitales', keys: ['trestbps', 'chol', 'thalach'] },
  { label: 'Electrocardiograma', keys: ['restecg', 'oldpeak', 'slope'] },
  { label: 'Sintomas y Antecedentes', keys: ['cp', 'fbs', 'exang'] },
  { label: 'Imagen', keys: ['ca', 'thal'] },
];

const LABEL_MAP = {
  edad: 'Edad', sex: 'Sexo', trestbps: 'Presion reposo', chol: 'Colesterol',
  thalach: 'FC Maxima', restecg: 'ECG reposo', oldpeak: 'Depresion ST',
  slope: 'Pendiente ST', cp: 'Dolor pecho', fbs: 'Ayunas > 120',
  exang: 'Angina ejercicio', ca: 'Vasos fluor', thal: 'Talio',
};

const FORMAT_MAP = {
  sex: (v) => v === 1 ? 'Hombre' : 'Mujer',
  fbs: (v) => v ? 'Si' : 'No',
  exang: (v) => v ? 'Si' : 'No',
  trestbps: (v) => `${v} mmHg`,
  chol: (v) => `${v} mg/dl`,
  thalach: (v) => `${v} bpm`,
};

export default function Resultado() {
  const { evaluacionId } = useParams();
  const [e, setE] = useState(null);

  useEffect(() => { getEvaluacion(evaluacionId).then(setE); }, [evaluacionId]);

  if (!e) return <div className="empty">Cargando...</div>;

  const alto = e.prediccion === 1;
  const prob = e.probabilidad;

  return (
    <>
      <div className={`banner ${alto ? 'alto' : 'bajo'}`}>
        <h2>{alto ? 'Riesgo Cardiaco Detectado' : 'Sin Riesgo Significativo'}</h2>
        <p className="prob">Probabilidad: {prob}%</p>
      </div>

      <div className="gauge-wrap">
        <div style={{ fontSize: '2rem', fontWeight: 700, color: alto ? '#e53e3e' : '#38a169' }}>
          {alto ? 'ALTO' : 'BAJO'}
        </div>
        <div className="risk-meter">
          <div className="risk-meter-fill" style={{
            width: `${Math.max(prob, 5)}%`,
            background: alto
              ? `linear-gradient(90deg, #fc8181, #e53e3e)`
              : `linear-gradient(90deg, #68d391, #38a169)`,
          }} />
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', fontSize: '0.8rem', color: '#718096' }}>
          <span>0%</span>
          <span>50%</span>
          <span>100%</span>
        </div>
      </div>

      <div className="card">
        <h3 className="section-title">Valores Clinicos</h3>
        {GROUPS.map((g) => (
          <div className="vars-section" key={g.label}>
            <h4>{g.label}</h4>
            <div className="var-grid">
              {g.keys.map((k) => {
                const val = e[k];
                const fmt = FORMAT_MAP[k] ? FORMAT_MAP[k](val) : val;
                return (
                  <div className="var-item" key={k}>
                    <div className="val">{fmt ?? '-'}</div>
                    <div className="lbl">{LABEL_MAP[k] || k}</div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', gap: '0.75rem', marginTop: '1.5rem', justifyContent: 'center', flexWrap: 'wrap' }}>
        <Link to={`/consulta/${e.paciente_id}/${e.id}`} className="btn btn-success">Generar Consulta</Link>
        <a href={getPdfUrl(e.id)} target="_blank" className="btn btn-outline">Descargar PDF</a>
        <Link to={`/evaluacion/${e.paciente_id}`} className="btn btn-outline">Nueva Evaluacion</Link>
        <Link to={`/evaluacion/detalle/${e.id}`} className="btn btn-outline">Ver Detalle</Link>
      </div>
    </>
  );
}
