import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { createConsulta, getMedicos } from '../api/api';
import { validateConsulta, hasErrors } from '../api/validate';

export default function ConsultaForm() {
  const { pacienteId, evaluacionId } = useParams();
  const nav = useNavigate();
  const [medicos, setMedicos] = useState([]);
  const [form, setForm] = useState({ medico_id: '', diagnostico: '', tratamiento_recomendado: '', notas: '' });
  const [errors, setErrors] = useState({});
  const [sending, setSending] = useState(false);

  useEffect(() => { getMedicos().then(setMedicos); }, []);

  const set = (k) => (e) => {
    setForm({ ...form, [k]: e.target.value });
    if (errors[k]) setErrors({ ...errors, [k]: '' });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validateConsulta(form);
    setErrors(errs);
    if (hasErrors(errs)) return;
    setSending(true);
    try {
      await createConsulta({
        paciente_id: Number(pacienteId),
        evaluacion_id: Number(evaluacionId),
        medico_id: Number(form.medico_id),
        diagnostico: form.diagnostico,
        tratamiento_recomendado: form.tratamiento_recomendado,
        notas: form.notas,
      });
      nav(`/pacientes/${pacienteId}`);
    } catch (e) {
      setErrors({ _general: e.message || 'Error al guardar' });
      setSending(false);
    }
  };

  const cls = (k) => errors[k] ? 'field-error' : '';

  return (
    <div className="form-card card">
      <h2 className="section-title">Nueva Consulta</h2>
      <form onSubmit={handleSubmit} noValidate>
        {errors._general && <div className="form-error-banner"><span>&#9888;</span> {errors._general}</div>}
        <div className="form-grid">
          <div className={`form-group form-full ${cls('medico_id')}`}>
            <label>Médico *</label>
            <select value={form.medico_id} onChange={set('medico_id')}>
              <option value="">Seleccionar médico...</option>
              {medicos.map((m) => (
                <option key={m.id} value={m.id}>{m.nombre} - {m.especialidad || 'General'}</option>
              ))}
            </select>
            {errors.medico_id && <div className="err-msg">&#9888; {errors.medico_id}</div>}
          </div>
          <div className={`form-group form-full ${cls('diagnostico')}`}>
            <label>Diagnóstico *</label>
            <textarea rows={3} value={form.diagnostico} onChange={set('diagnostico')}
              placeholder="Describa el diagnóstico detalladamente..."
              style={{ padding: '0.6rem 0.8rem', border: '1.5px solid #e2e8f0', borderRadius: 8, fontFamily: 'inherit', fontSize: '0.9rem', resize: 'vertical' }} />
            {errors.diagnostico && <div className="err-msg">&#9888; {errors.diagnostico}</div>}
          </div>
          <div className={`form-group form-full ${cls('tratamiento_recomendado')}`}>
            <label>Tratamiento Recomendado *</label>
            <textarea rows={3} value={form.tratamiento_recomendado} onChange={set('tratamiento_recomendado')}
              placeholder="Indique el tratamiento y dosis..."
              style={{ padding: '0.6rem 0.8rem', border: '1.5px solid #e2e8f0', borderRadius: 8, fontFamily: 'inherit', fontSize: '0.9rem', resize: 'vertical' }} />
            {errors.tratamiento_recomendado && <div className="err-msg">&#9888; {errors.tratamiento_recomendado}</div>}
          </div>
          <div className="form-group form-full">
            <label>Notas (opcional)</label>
            <textarea rows={2} value={form.notas} onChange={set('notas')}
              placeholder="Notas adicionales..."
              style={{ padding: '0.6rem 0.8rem', border: '1.5px solid #e2e8f0', borderRadius: 8, fontFamily: 'inherit', fontSize: '0.9rem', resize: 'vertical' }} />
          </div>
        </div>
        <div className="form-actions">
          <button type="button" className="btn btn-outline" onClick={() => nav(`/pacientes/${pacienteId}`)}>Cancelar</button>
          <button type="submit" className="btn btn-primary" disabled={sending}>
            {sending ? 'Guardando...' : 'Guardar Consulta'}
          </button>
        </div>
      </form>
    </div>
  );
}
