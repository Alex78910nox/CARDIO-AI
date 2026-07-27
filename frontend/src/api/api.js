const API = '/api';

async function req(url, opts = {}) {
  const res = await fetch(`${API}${url}`, {
    headers: { 'Content-Type': 'application/json', ...opts.headers },
    ...opts,
  });
  if (!res.ok) throw new Error(`Error ${res.status}: ${res.statusText}`);
  if (opts.blob) return res.blob();
  return res.json();
}

export const getDashboard = () => req('/dashboard');

export const getPacientes = () => req('/pacientes');
export const getPaciente = (id) => req(`/pacientes/${id}`);
export const createPaciente = (data) => req('/pacientes', { method: 'POST', body: JSON.stringify(data) });
export const updatePaciente = (id, data) => req(`/pacientes/${id}`, { method: 'PUT', body: JSON.stringify(data) });
export const deletePaciente = (id) => req(`/pacientes/${id}`, { method: 'DELETE' });

export const getMedicos = () => req('/medicos');
export const getMedico = (id) => req(`/medicos/${id}`);
export const createMedico = (data) => req('/medicos', { method: 'POST', body: JSON.stringify(data) });
export const updateMedico = (id, data) => req(`/medicos/${id}`, { method: 'PUT', body: JSON.stringify(data) });
export const deleteMedico = (id) => req(`/medicos/${id}`, { method: 'DELETE' });

export const createEvaluacion = (data) => req('/evaluaciones', { method: 'POST', body: JSON.stringify(data) });
export const getEvaluacion = (id) => req(`/evaluaciones/${id}`);

export const createConsulta = (data) => req('/consultas', { method: 'POST', body: JSON.stringify(data) });
export const getConsultasPaciente = (pid) => req(`/consultas/paciente/${pid}`);

export const getPdfUrl = (id) => `${API}/pdf/${id}`;
