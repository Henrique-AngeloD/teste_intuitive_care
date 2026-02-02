from sqlalchemy import Column, String, Integer, DECIMAL, Date
from .database import Base

class Operadora(Base):
    __tablename__ = "operadoras"

    cnpj = Column(String(14), primary_key=True, index=True)
    registro_ans = Column(String(20))
    razao_social = Column(String(255), nullable=False)
    modalidade = Column(String(100))
    uf = Column(String(2))

class Consolidado(Base):
    __tablename__ = "consolidado_despesas"

    id = Column(Integer, primary_key=True, index=True)
    cnpj = Column(String(14), index=True)
    data_referencia = Column(Date, nullable=False)
    valor_despesas = Column(DECIMAL(18, 2), nullable=False)

class DespesaAgregada(Base):
    __tablename__ = "despesas_agregadas"

    id = Column(Integer, primary_key=True, index=True)
    razao_social = Column(String(255))
    uf = Column(String(2))
    modalidade = Column(String(100))
    registro_ans = Column(String(20))
    valor_total = Column(DECIMAL(18, 2))
    media_trimestral = Column(DECIMAL(18, 2))
    desvio_padrao = Column(DECIMAL(18, 2))