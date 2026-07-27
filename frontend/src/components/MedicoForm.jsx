import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { createMedico } from '../api/api';
import { validateMedico, hasErrors } from '../api/validate';

export default function MedicoForm() {
  const nav = useNavigate();
  const [form, setForm] = useState({ nombres: '', apellido_paterno: '', apellido_materno: '', especialidad: '', numero_licencia: '', hospital: '' });
  const [errors, setErrors] = useState({});
  const [sending, setSending] = useState(false);

  const set = (k) => (e) => {
    setForm({ ...form, [k]: e.target.value });
    if (errors[k]) setErrors({ ...errors, [k]: '' });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validateMedico(form);
    setErrors(errs);
    if (hasErrors(errs)) return;
    setSending(true);
    try {
      await createMedico(form);
      nav('/medicos');
    } catch (e) {
      setErrors({ _general: e.message || 'Error al guardar' });
      setSending(false);
    }
  };

  const cls = (k) => errors[k] ? 'field-error' : '';

  return (
    <div className="form-card card">
      <h2 className="section-title">Registrar Médico</h2>
      <form onSubmit={handleSubmit} noValidate>
        {errors._general && <div className="form-error-banner"><span>&#9888;</span> {errors._general}</div>}
        <div className="form-grid">
          <div className={`form-group ${cls('nombres')}`}>
            <label>Nombres *</label>
            <input value={form.nombres} onChange={set('nombres')} placeholder="Ej: Dr. Ricardo" />
            {errors.nombres && <div className="err-msg">&#9888; {errors.nombres}</div>}
          </div>
          <div className={`form-group ${cls('apellido_paterno')}`}>
            <label>Apellido Paterno *</label>
            <input value={form.apellido_paterno} onChange={set('apellido_paterno')} placeholder="Ej: Mendoza" />
            {errors.apellido_paterno && <div className="err-msg">&#9888; {errors.apellido_paterno}</div>}
          </div>
          <div className="form-group">
            <label>Apellido Materno</label>
            <input value={form.apellido_materno} onChange={set('apellido_materno')} />
          </div>
          <div className="form-group">
            <label>Especialidad</label>
            <input value={form.especialidad} onChange={set('especialidad')} placeholder="Cardiología" />
          </div>
          <div className="form-group">
            <label>Cédula / Licencia</label>
            <input value={form.numero_licencia} onChange={set('numero_licencia')} placeholder="LIC-12345" />
          </div>
          <div className="form-group">
            <label>Hospital</label>
            <input value={form.hospital} onChange={set('hospital')} placeholder="Hospital General" />
          </div>
        </div>
        <div className="form-actions">
          <button type="button" className="btn btn-outline" onClick={() => nav('/medicos')}>Cancelar</button>
          <button type="submit" className="btn btn-primary" disabled={sending}>
            {sending ? 'Guardando...' : 'Guardar'}
          </button>
        </div>
      </form>
    </div>
  );
}
