import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getPacientes, deletePaciente } from '../api/api';

export default function PacientesList() {
  const [pacientes, setPacientes] = useState([]);

  useEffect(() => { getPacientes().then(setPacientes); }, []);

  const handleDelete = async (id) => {
    if (!confirm('Eliminar paciente?')) return;
    await deletePaciente(id);
    setPacientes(pacientes.filter((p) => p.id !== id));
  };

  return (
    <>
      <div className="flex-between">
        <h2 className="section-title">Pacientes</h2>
        <Link to="/pacientes/nuevo" className="btn btn-primary">+ Nuevo Paciente</Link>
      </div>
      <div className="card">
        {pacientes.length === 0 ? (
          <div className="empty">No hay pacientes registrados</div>
        ) : (
          <div className="tabla-wrap">
            <table>
              <thead>
                <tr><th>Nombre</th><th>Edad</th><th>Sexo</th><th>Telefono</th><th></th></tr>
              </thead>
              <tbody>
                {pacientes.map((p) => (
                  <tr key={p.id}>
                    <td><Link to={`/pacientes/${p.id}`} style={{ color: '#2b6cb0', fontWeight: 500 }}>{p.nombre}</Link></td>
                    <td>{p.edad}</td>
                    <td>{p.sexo === 1 ? 'Hombre' : 'Mujer'}</td>
                    <td>{p.telefono || '-'}</td>
                    <td style={{ textAlign: 'right' }}>
                      <Link to={`/pacientes/${p.id}`} className="btn btn-outline btn-sm">Ver</Link>
                      <button onClick={() => handleDelete(p.id)} className="btn btn-danger btn-sm" style={{ marginLeft: 8 }}>Eliminar</button>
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
