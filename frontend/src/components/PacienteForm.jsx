import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { createPaciente } from '../api/api';
import { validatePaciente, hasErrors } from '../api/validate';

export default function PacienteForm() {
  const nav = useNavigate();
  const [form, setForm] = useState({ nombres: '', apellido_paterno: '', apellido_materno: '', edad: '', sexo: 1, telefono: '', email: '' });
  const [errors, setErrors] = useState({});
  const [sending, setSending] = useState(false);

  const set = (k) => (e) => {
    const v = e.target.value;
    setForm({ ...form, [k]: v });
    if (errors[k]) setErrors({ ...errors, [k]: '' });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validatePaciente(form);
    setErrors(errs);
    if (hasErrors(errs)) return;
    setSending(true);
    try {
      const res = await createPaciente({ ...form, edad: Number(form.edad) });
      nav(`/pacientes/${res.id}`);
    } catch (e) {
      setErrors({ _general: e.message || 'Error al guardar' });
      setSending(false);
    }
  };

  const cls = (k) => errors[k] ? 'field-error' : '';

  return (
    <div className="form-card card">
      <h2 className="section-title">Registrar Paciente</h2>
      <form onSubmit={handleSubmit} noValidate>
        {errors._general && <div className="form-error-banner"><span>&#9888;</span> {errors._general}</div>}
        <div className="form-grid">
          <div className={`form-group ${cls('nombres')}`}>
            <label>Nombres *</label>
            <input value={form.nombres} onChange={set('nombres')} placeholder="Ej: Juan Carlos" />
            {errors.nombres && <div className="err-msg">&#9888; {errors.nombres}</div>}
          </div>
          <div className={`form-group ${cls('apellido_paterno')}`}>
            <label>Apellido Paterno *</label>
            <input value={form.apellido_paterno} onChange={set('apellido_paterno')} placeholder="Ej: García" />
            {errors.apellido_paterno && <div className="err-msg">&#9888; {errors.apellido_paterno}</div>}
          </div>
          <div className={`form-group ${cls('apellido_materno')}`}>
            <label>Apellido Materno</label>
            <input value={form.apellido_materno} onChange={set('apellido_materno')} placeholder="Ej: López" />
          </div>
          <div className={`form-group ${cls('edad')}`}>
            <label>Edad *</label>
            <input type="number" value={form.edad} onChange={set('edad')} placeholder="18-120" min={1} max={120} />
            {errors.edad && <div className="err-msg">&#9888; {errors.edad}</div>}
          </div>
          <div className="form-group">
            <label>Sexo</label>
            <select value={form.sexo} onChange={set('sexo')}>
              <option value={1}>Hombre</option>
              <option value={0}>Mujer</option>
            </select>
          </div>
          <div className={`form-group ${cls('telefono')}`}>
            <label>Teléfono</label>
            <input value={form.telefono} onChange={set('telefono')} placeholder="555-123-4567" />
            {errors.telefono && <div className="err-msg">&#9888; {errors.telefono}</div>}
          </div>
          <div className={`form-group form-full ${cls('email')}`}>
            <label>Email</label>
            <input type="email" value={form.email} onChange={set('email')} placeholder="paciente@correo.com" />
            {errors.email && <div className="err-msg">&#9888; {errors.email}</div>}
          </div>
        </div>
        <div className="form-actions">
          <button type="button" className="btn btn-outline" onClick={() => nav('/pacientes')}>Cancelar</button>
          <button type="submit" className="btn btn-primary" disabled={sending}>
            {sending ? 'Guardando...' : 'Guardar'}
          </button>
        </div>
      </form>
    </div>
  );
}
