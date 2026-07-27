const RULES = {
  nombres:        { required: true, min: 2, max: 80, label: 'Nombres' },
  apellido_paterno: { required: true, min: 2, max: 80, label: 'Apellido Paterno' },
  apellido_materno: { required: false, max: 80, label: 'Apellido Materno' },
  telefono:       { required: false, pattern: /^[\d\s\-\+\(\)]{7,20}$/, label: 'Teléfono', msg: 'Formato inválido (solo dígitos, espacios, +, -, paréntesis)' },
  email:          { required: false, pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, label: 'Email', msg: 'Correo electrónico inválido' },
  especialidad:   { required: false, max: 100, label: 'Especialidad' },
  numero_licencia: { required: false, max: 50, label: 'Cédula' },
  hospital:       { required: false, max: 100, label: 'Hospital' },
  diagnostico:    { required: true, min: 5, max: 2000, label: 'Diagnóstico' },
  tratamiento_recomendado: { required: true, min: 5, max: 2000, label: 'Tratamiento' },
  notas:          { required: false, max: 2000, label: 'Notas' },
};

const CLINIC_RULES = {
  edad:     { min: 1, max: 120, label: 'Edad', msg: 'Debe ser entre 1 y 120' },
  cp:       { min: 0, max: 3, label: 'Tipo dolor pecho', msg: 'Valor 0-3' },
  trestbps: { min: 50, max: 250, label: 'Presión reposo', msg: 'Debe ser entre 50 y 250 mmHg' },
  chol:     { min: 50, max: 600, label: 'Colesterol', msg: 'Debe ser entre 50 y 600 mg/dl' },
  fbs:      { min: 0, max: 1, label: 'Ayunas >120', msg: 'Valor 0 o 1' },
  restecg:  { min: 0, max: 2, label: 'ECG reposo', msg: 'Valor 0-2' },
  thalach:  { min: 30, max: 250, label: 'FC máxima', msg: 'Debe ser entre 30 y 250 bpm' },
  exang:    { min: 0, max: 1, label: 'Angina ejercicio', msg: 'Valor 0 o 1' },
  oldpeak:  { min: 0, max: 7, label: 'Depresión ST', msg: 'Debe ser entre 0 y 7' },
  slope:    { min: 0, max: 2, label: 'Pendiente ST', msg: 'Valor 0-2' },
  ca:       { min: 0, max: 4, label: 'Vasos fluor', msg: 'Valor 0-4' },
  thal:     { min: 0, max: 3, label: 'Talio', msg: 'Valor 0-3' },
};

export function validatePaciente(values) {
  const errors = {};
  for (const field of ['nombres', 'apellido_paterno']) {
    const r = RULES[field];
    if (!values[field]?.trim()) { errors[field] = `${r.label} es requerido`; continue; }
    if (values[field].trim().length < r.min) errors[field] = `Mínimo ${r.min} caracteres`;
    if (values[field].trim().length > r.max) errors[field] = `Máximo ${r.max} caracteres`;
  }
  if (values.apellido_materno?.length > 80) errors.apellido_materno = 'Máximo 80 caracteres';
  if (!values.edad) errors.edad = 'Edad es requerida';
  else if (values.edad < 1 || values.edad > 120) errors.edad = 'Debe ser entre 1 y 120';
  if (values.telefono && !/^[\d\s\-\+\(\)]{7,20}$/.test(values.telefono))
    errors.telefono = 'Formato inválido (solo dígitos, espacios, +, -, paréntesis)';
  if (values.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email))
    errors.email = 'Correo electrónico inválido';
  return errors;
}

export function validateMedico(values) {
  const errors = {};
  for (const field of ['nombres', 'apellido_paterno']) {
    const r = RULES[field];
    if (!values[field]?.trim()) { errors[field] = `${r.label} es requerido`; continue; }
    if (values[field].trim().length > r.max) errors[field] = `Máximo ${r.max} caracteres`;
  }
  for (const field of ['especialidad', 'numero_licencia', 'hospital']) {
    if (values[field]?.length > (RULES[field]?.max || 100))
      errors[field] = `Máximo ${RULES[field]?.max || 100} caracteres`;
  }
  return errors;
}

export function validateEvaluacion(values) {
  const errors = {};
  for (const [key, rule] of Object.entries(CLINIC_RULES)) {
    const val = values[key];
    if (val === '' || val === undefined || val === null) {
      errors[key] = `${rule.label} es requerido`;
      continue;
    }
    const num = Number(val);
    if (isNaN(num)) { errors[key] = `Valor inválido`; continue; }
    if (num < rule.min || num > rule.max) errors[key] = rule.msg;
  }
  return errors;
}

export function validateConsulta(values) {
  const errors = {};
  if (!values.medico_id) errors.medico_id = 'Seleccione un médico';
  if (!values.diagnostico?.trim()) errors.diagnostico = 'Diagnóstico es requerido';
  else if (values.diagnostico.trim().length < 5) errors.diagnostico = 'Mínimo 5 caracteres';
  if (!values.tratamiento_recomendado?.trim()) errors.tratamiento_recomendado = 'Tratamiento es requerido';
  else if (values.tratamiento_recomendado.trim().length < 5) errors.tratamiento_recomendado = 'Mínimo 5 caracteres';
  return errors;
}

export function hasErrors(errors) {
  return Object.keys(errors).length > 0;
}
