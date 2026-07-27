import { NavLink } from 'react-router-dom';

export default function Layout({ children }) {
  return (
    <>
      <header className="header">
        <h1><span>&#9829;</span> CardioAI</h1>
        <nav>
          <NavLink to="/" end>Dashboard</NavLink>
          <NavLink to="/pacientes">Pacientes</NavLink>
          <NavLink to="/medicos">Medicos</NavLink>
        </nav>
      </header>
      <main className="main">{children}</main>
    </>
  );
}
