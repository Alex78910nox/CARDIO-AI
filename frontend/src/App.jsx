import { Component } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './components/Dashboard';
import PacientesList from './components/PacientesList';
import PacienteForm from './components/PacienteForm';
import PacienteDetail from './components/PacienteDetail';
import MedicosList from './components/MedicosList';
import MedicoForm from './components/MedicoForm';
import EvaluacionForm from './components/EvaluacionForm';
import Resultado from './components/Resultado';
import EvaluacionDetail from './components/EvaluacionDetail';
import ConsultaForm from './components/ConsultaForm';
import './App.css';

class ErrorBoundary extends Component {
  state = { error: null };
  static getDerivedStateFromError(e) { return { error: e.message || String(e) }; }
  componentDidCatch(e, info) { console.error('React Error:', e, info); }
  render() {
    if (this.state.error) {
      return <div style={{ padding: '2rem', fontFamily: 'monospace' }}>
        <h2 style={{ color: 'red' }}>Error de renderizado</h2>
        <pre style={{ background: '#fdd', padding: '1rem', borderRadius: 8 }}>{this.state.error}</pre>
      </div>;
    }
    return this.props.children;
  }
}

function AppContent() {
  console.log('CardioAI React montado');
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/pacientes" element={<PacientesList />} />
          <Route path="/pacientes/nuevo" element={<PacienteForm />} />
          <Route path="/pacientes/:id" element={<PacienteDetail />} />
          <Route path="/medicos" element={<MedicosList />} />
          <Route path="/medicos/nuevo" element={<MedicoForm />} />
          <Route path="/evaluacion/:pacienteId" element={<EvaluacionForm />} />
          <Route path="/resultado/:evaluacionId" element={<Resultado />} />
          <Route path="/evaluacion/detalle/:id" element={<EvaluacionDetail />} />
          <Route path="/consulta/:pacienteId/:evaluacionId" element={<ConsultaForm />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default function App() {
  return (
    <ErrorBoundary>
      <AppContent />
    </ErrorBoundary>
  );
}
