from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base

class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True, index=True)
    nombres = Column(String(80), nullable=False)
    apellido_paterno = Column(String(80), nullable=False)
    apellido_materno = Column(String(80))
    edad = Column(Integer, nullable=False)
    sexo = Column(Integer, nullable=False)
    telefono = Column(String(20))
    email = Column(String(100))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    evaluaciones = relationship("Evaluacion", back_populates="paciente", cascade="all, delete-orphan")
    consultas = relationship("Consulta", back_populates="paciente", cascade="all, delete-orphan")

    @property
    def nombre_completo(self):
        parts = [self.nombres, self.apellido_paterno]
        if self.apellido_materno:
            parts.append(self.apellido_materno)
        return " ".join(parts)

class Medico(Base):
    __tablename__ = "medicos"

    id = Column(Integer, primary_key=True, index=True)
    nombres = Column(String(80), nullable=False)
    apellido_paterno = Column(String(80), nullable=False)
    apellido_materno = Column(String(80))
    especialidad = Column(String(100))
    numero_licencia = Column(String(50), unique=True)
    hospital = Column(String(100))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    consultas = relationship("Consulta", back_populates="medico", cascade="all, delete-orphan")

    @property
    def nombre_completo(self):
        parts = [self.nombres, self.apellido_paterno]
        if self.apellido_materno:
            parts.append(self.apellido_materno)
        return " ".join(parts)

class Evaluacion(Base):
    __tablename__ = "evaluaciones"

    id = Column(Integer, primary_key=True, index=True)
    paciente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=False)
    edad = Column(Integer)
    sex = Column(Integer)
    cp = Column(Integer)
    trestbps = Column(Integer)
    chol = Column(Integer)
    fbs = Column(Integer)
    restecg = Column(Integer)
    thalach = Column(Integer)
    exang = Column(Integer)
    oldpeak = Column(Float)
    slope = Column(Integer)
    ca = Column(Integer)
    thal = Column(Integer)
    prediccion = Column(Integer)
    probabilidad = Column(Float)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    paciente = relationship("Paciente", back_populates="evaluaciones")
    consultas = relationship("Consulta", back_populates="evaluacion")

class Consulta(Base):
    __tablename__ = "consultas"

    id = Column(Integer, primary_key=True, index=True)
    paciente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=False)
    medico_id = Column(Integer, ForeignKey("medicos.id"), nullable=False)
    evaluacion_id = Column(Integer, ForeignKey("evaluaciones.id"), nullable=False)
    diagnostico = Column(Text)
    tratamiento_recomendado = Column(Text)
    notas = Column(Text)
    fecha = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    paciente = relationship("Paciente", back_populates="consultas")
    medico = relationship("Medico", back_populates="consultas")
    evaluacion = relationship("Evaluacion", back_populates="consultas")
