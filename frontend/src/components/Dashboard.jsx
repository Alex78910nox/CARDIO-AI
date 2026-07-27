import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, Legend, LineChart, Line, CartesianGrid,
} from 'recharts';
import { getDashboard } from '../api/api';

const COLORS = ['#0f3b5e', '#e53e3e', '#38a169', '#d69e2e', '#805ad5', '#dd6b20', '#3182ce'];

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getDashboard().then(setData).catch((e) => setError(e.message || String(e)));
  }, []);

  if (error) return <div className="empty" style={{ color: '#e53e3e' }}>Error: {error}</div>;
  if (!data) return <div className="empty" style={{ padding: '4rem' }}>Cargando dashboard...</div>;

  const riesgoPie = [
    { name: 'Riesgo Alto', value: data.alto_riesgo },
    { name: 'Riesgo Bajo', value: data.bajo_riesgo },
  ];

  const sexoPie = [
    { name: 'Hombres', value: data.hombres },
    { name: 'Mujeres', value: data.mujeres },
  ];

  const riesgoSexoBar = [
    { name: 'Hombres', Sano: data.riesgo_sexo?.hombres_sano || 0, Riesgo: data.riesgo_sexo?.hombres_riesgo || 0 },
    { name: 'Mujeres', Sano: data.riesgo_sexo?.mujeres_sano || 0, Riesgo: data.riesgo_sexo?.mujeres_riesgo || 0 },
  ];

  return (
    <>
      <h2 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#0f3b5e', marginBottom: '1.5rem' }}>
        Panel de Control CardioAI
      </h2>

      <div className="stats-grid">
        <div className="stat-card pacientes">
          <div className="num">{data.total_pacientes}</div>
          <div className="label">Pacientes</div>
        </div>
        <div className="stat-card medicos">
          <div className="num">{data.total_medicos}</div>
          <div className="label">Medicos</div>
        </div>
        <div className="stat-card evaluaciones">
          <div className="num">{data.total_evaluaciones}</div>
          <div className="label">Evaluaciones</div>
        </div>
        <div className="stat-card riesgo">
          <div className="num">{data.alto_riesgo}</div>
          <div className="label">Riesgo Alto</div>
        </div>
      </div>

      <div className="chart-grid">
        <div className="card chart-card">
          <h3 className="section-title">Distribucion de Riesgo</h3>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie data={riesgoPie} cx="50%" cy="50%" outerRadius={80}
                dataKey="value" label={({ name, value }) => `${name}: ${value}`}>
                {riesgoPie.map((_, i) => <Cell key={i} fill={[COLORS[1], COLORS[2]][i]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Pacientes por Sexo</h3>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie data={sexoPie} cx="50%" cy="50%" outerRadius={80}
                dataKey="value" label={({ name, value }) => `${name}: ${value}`}>
                {sexoPie.map((_, i) => <Cell key={i} fill={[COLORS[0], COLORS[4]][i]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Distribucion por Edad</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.edades}>
              <XAxis dataKey="grupo" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="total" fill={COLORS[0]} radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Riesgo por Genero</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={riesgoSexoBar}>
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="Sano" fill={COLORS[2]} radius={[6, 6, 0, 0]} />
              <Bar dataKey="Riesgo" fill={COLORS[1]} radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Riesgo por Grupo de Edad</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.riesgo_edad}>
              <XAxis dataKey="grupo" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="Sano" fill={COLORS[2]} radius={[6, 6, 0, 0]} />
              <Bar dataKey="Riesgo" fill={COLORS[1]} radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Evaluaciones (Ultimos 7 dias)</h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={data.tendencias}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="fecha" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="evaluaciones" stroke={COLORS[0]}
                strokeWidth={2} dot={{ fill: COLORS[0], r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Tendencia Mensual</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.tendencia_mensual}>
              <XAxis dataKey="mes" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="total" fill={COLORS[5]} radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Promedios Clinicos: Riesgo vs Sano</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.comparativa}>
              <XAxis dataKey="variable" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="Riesgo" fill={COLORS[1]} radius={[6, 6, 0, 0]} />
              <Bar dataKey="Sano" fill={COLORS[2]} radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Riesgo por Tipo de Dolor de Pecho</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.cp_distribucion}>
              <XAxis dataKey="tipo" angle={-20} textAnchor="end" height={60} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="Sano" fill={COLORS[2]} radius={[6, 6, 0, 0]} />
              <Bar dataKey="Riesgo" fill={COLORS[1]} radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3 className="section-title">Factores de Riesgo mas Frecuentes</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.top_factores} layout="vertical">
              <XAxis type="number" />
              <YAxis type="category" dataKey="factor" width={130} />
              <Tooltip />
              <Bar dataKey="casos" fill={COLORS[0]} radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card" style={{ marginTop: '1.5rem' }}>
        <div className="flex-between">
          <h3 className="section-title">Pacientes en Alto Riesgo</h3>
          <Link to="/pacientes" className="btn btn-outline btn-sm">Ver todos</Link>
        </div>
        {!data.pacientes_riesgo || data.pacientes_riesgo.length === 0 ? (
          <div className="empty">No hay pacientes en alto riesgo</div>
        ) : (
          <div className="tabla-wrap">
            <table>
              <thead>
                <tr><th>Paciente</th><th>Riesgo</th></tr>
              </thead>
              <tbody>
                {data.pacientes_riesgo.map((p) => (
                  <tr key={p.id}>
                    <td><Link to={`/pacientes/${p.id}`} style={{ color: '#2b6cb0', fontWeight: 500 }}>{p.nombre}</Link></td>
                    <td><span className="badge badge-alto">{p.probabilidad}%</span></td>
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
