import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getPaciente, getPdfUrl } from '../api/api';

export default function PacienteDetail() {
  const { id } = useParams();
  const [p, setP] = useState(null);

  useEffect(() => { getPaciente(id).then(setP); }, [id]);

  if (!p) return <div className="empty">Cargando...</div>;
  if (p.error) return <div className="empty">{p.error}</div>;

  return (
    <>
      <div className="detail-header">
        <div className="detail-avatar">{p.nombres[0]}{p.apellido_paterno[0]}</div>
        <div className="detail-info">
          <h2>{p.nombres} {p.apellido_paterno} {p.apellido_materno}</h2>
          <p>Edad: {p.edad} | {p.sexo === 1 ? 'Hombre' : 'Mujer'} | {p.telefono || 'Sin teléfono'}</p>
        </div>
      </div>

      <div className="flex-between">
        <h3 className="section-title">Evaluaciones</h3>
        <Link to={`/evaluacion/${p.id}`} className="btn btn-primary">+ Nueva Evaluacion</Link>
      </div>

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        {p.evaluaciones.length === 0 ? (
          <div className="empty">Sin evaluaciones</div>
        ) : (
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Fecha</th><th>Riesgo</th><th></th></tr></thead>
              <tbody>
                {p.evaluaciones.map((e) => (
                  <tr key={e.id}>
                    <td>{e.created_at ? new Date(e.created_at).toLocaleDateString() : '-'}</td>
                    <td><span className={`badge ${e.prediccion === 1 ? 'badge-alto' : 'badge-bajo'}`}>{e.probabilidad}%</span></td>
                    <td style={{ textAlign: 'right' }}>
                      <Link to={`/evaluacion/detalle/${e.id}`} className="btn btn-outline btn-sm">Ver</Link>
                      <a href={getPdfUrl(e.id)} target="_blank" className="btn btn-outline btn-sm" style={{ marginLeft: 8 }}>PDF</a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <h3 className="section-title">Consultas</h3>
      <div className="card">
        {p.consultas.length === 0 ? (
          <div className="empty">Sin consultas</div>
        ) : (
          <div className="tabla-wrap">
            <table>
              <thead><tr><th>Fecha</th><th>Diagnostico</th></tr></thead>
              <tbody>
                {p.consultas.map((c) => (
                  <tr key={c.id}>
                    <td>{c.fecha ? new Date(c.fecha).toLocaleDateString() : '-'}</td>
                    <td>{c.diagnostico || '-'}</td>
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
