from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from decimal import Decimal

# Esquema detalhes da Operadora
class OperadoraBase(BaseModel):
    cnpj: str
    registro_ans: Optional[str]
    razao_social: str
    modalidade: Optional[str]
    uf: Optional[str]

    class Config:
        from_attributes = True

# Esquema paginação
class OperadoraPaginada(BaseModel):
    data: List[OperadoraBase]
    total: int
    page: int
    limit: int
    total_pages: int

# Esquema histórico de despesas
class DespesaHistorico(BaseModel):
    data_referencia: date
    valor_despesas: Decimal

    class Config:
        from_attributes = True

# Esquema estatísticas
class Estatisticas(BaseModel):
    total_despesas: Decimal
    media_geral: Decimal
    top_5_operadoras: List[dict]