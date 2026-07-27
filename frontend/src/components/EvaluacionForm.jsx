import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { createEvaluacion } from '../api/api';
import { validateEvaluacion, hasErrors } from '../api/validate';

const FIELDS = [
  { key: 'edad', label: 'Edad', min: 1, max: 120, placeholder: 'Ej: 55' },
  { key: 'cp', label: 'Tipo dolor pecho (0-3)', min: 0, max: 3, placeholder: '0 = angina típica' },
  { key: 'trestbps', label: 'Presión reposo mmHg', min: 50, max: 250, placeholder: '90-140' },
  { key: 'chol', label: 'Colesterol mg/dl', min: 50, max: 600, placeholder: '125-240' },
  { key: 'fbs', label: 'Ayunas >120 (0/1)', min: 0, max: 1, placeholder: '0=No, 1=Sí' },
  { key: 'restecg', label: 'ECG reposo (0-2)', min: 0, max: 2, placeholder: '0-2' },
  { key: 'thalach', label: 'FC máxima', min: 30, max: 250, placeholder: '100-200 bpm' },
  { key: 'exang', label: 'Angina ejercicio (0/1)', min: 0, max: 1, placeholder: '0=No, 1=Sí' },
  { key: 'oldpeak', label: 'Depresión ST', step: 0.1, min: 0, max: 7, placeholder: 'Ej: 1.2' },
  { key: 'slope', label: 'Pendiente ST (0-2)', min: 0, max: 2, placeholder: '0-2' },
  { key: 'ca', label: 'Vasos fluor (0-4)', min: 0, max: 4, placeholder: '0-4' },
  { key: 'thal', label: 'Talio (0-3)', min: 0, max: 3, placeholder: '0-3' },
];

export default function EvaluacionForm() {
  const { pacienteId } = useParams();
  const nav = useNavigate();
  const [form, setForm] = useState({});
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const set = (k) => (e) => {
    setForm({ ...form, [k]: e.target.value });
    if (errors[k]) setErrors({ ...errors, [k]: '' });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validateEvaluacion(form);
    setErrors(errs);
    if (hasErrors(errs)) return;
    setLoading(true);
    try {
      const data = { paciente_id: Number(pacienteId) };
      for (const { key } of FIELDS) {
        data[key] = key === 'oldpeak' ? parseFloat(form[key]) : Number(form[key]);
      }
      const res = await createEvaluacion(data);
      nav(`/resultado/${res.id}`);
    } catch (e) {
      setErrors({ _general: e.message || 'Error al evaluar' });
      setLoading(false);
    }
  };

  const cls = (k) => errors[k] ? 'field-error' : '';

  return (
    <div className="form-card card">
      <h2 className="section-title">Evaluación Cardíaca</h2>
      <p style={{ fontSize: '0.85rem', color: '#718096', marginBottom: '1rem' }}>
        Ingrese los valores clínicos del paciente. Todos los campos son requeridos.
      </p>
      <form onSubmit={handleSubmit} noValidate>
        {errors._general && <div className="form-error-banner"><span>&#9888;</span> {errors._general}</div>}
        <div className="form-grid">
          {FIELDS.map(({ key, label, min, max, step, placeholder }) => (
            <div className={`form-group ${cls(key)}`} key={key}>
              <label>{label}</label>
              <input type="number" step={step || 1} min={min} max={max}
                value={form[key] ?? ''} onChange={set(key)}
                placeholder={placeholder} />
              {errors[key] && <div className="err-msg">&#9888; {errors[key]}</div>}
            </div>
          ))}
        </div>
        <div className="form-actions">
          <button type="button" className="btn btn-outline" onClick={() => nav(`/pacientes/${pacienteId}`)}>Cancelar</button>
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Evaluando...' : 'Predecir Riesgo'}
          </button>
        </div>
      </form>
    </div>
  );
}
