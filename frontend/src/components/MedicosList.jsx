import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getMedicos, deleteMedico } from '../api/api';

export default function MedicosList() {
  const [medicos, setMedicos] = useState([]);

  useEffect(() => { getMedicos().then(setMedicos); }, []);

  const handleDelete = async (id) => {
    if (!confirm('Eliminar médico?')) return;
    await deleteMedico(id);
    setMedicos(medicos.filter((m) => m.id !== id));
  };

  return (
    <>
      <div className="flex-between">
        <h2 className="section-title">Medicos</h2>
        <Link to="/medicos/nuevo" className="btn btn-primary">+ Nuevo Medico</Link>
      </div>
      <div className="card">
        {medicos.length === 0 ? (
          <div className="empty">No hay medicos registrados</div>
        ) : (
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Nombre</th><th>Especialidad</th><th>Cedula</th><th></th></tr></thead>
              <tbody>
                {medicos.map((m) => (
                  <tr key={m.id}>
                    <td style={{ fontWeight: 500 }}>{m.nombre}</td>
                    <td>{m.especialidad || '-'}</td>
                    <td>{m.numero_licencia || '-'}</td>
                    <td style={{ textAlign: 'right' }}>
                      <button onClick={() => handleDelete(m.id)} className="btn btn-danger btn-sm">Eliminar</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
