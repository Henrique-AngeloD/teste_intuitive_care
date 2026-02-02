from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from . import database, models, schemas
from typing import List, Optional

app = FastAPI(title="Intuitive Care API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rota 1: Listagem de Operadoras com Paginação e Filtro de Busca
@app.get("/api/operadoras", response_model=schemas.OperadoraPaginada)
def list_operadoras(page: int = 1, limit: int = 10, q: Optional[str] = None, db: Session = Depends(database.get_db)):
    query = db.query(models.Operadora)
    if q:
        query = query.filter(
            or_(
                models.Operadora.cnpj.ilike(f"%{q}%"),
                models.Operadora.razao_social.ilike(f"%{q}%")
            )
        )
    offset = (page - 1) * limit
    total_count = query.count()
    data = query.offset(offset).limit(limit).all()
    
    return {
        "data": data,
        "total": total_count,
        "page": page,
        "limit": limit,
        "total_pages": (total_count + limit - 1) // limit
    }
    
# Rota 2: Detalhes da Operadora
@app.get("/api/operadoras/{cnpj}", response_model=schemas.OperadoraBase)
def get_operadora(cnpj: str, db: Session = Depends(database.get_db)):
    operadora = db.query(models.Operadora).filter(models.Operadora.cnpj == cnpj).first()
    if not operadora:
        raise HTTPException(status_code=404, detail="Operadora não encontrada")
    return operadora

# Rota 3: Histórico de despesas
@app.get("/api/operadoras/{cnpj}/despesas", response_model=List[schemas.DespesaHistorico])
def get_historico_despesas(cnpj: str, db: Session = Depends(database.get_db)):
    historico = db.query(models.Consolidado).filter(
        models.Consolidado.cnpj == cnpj
    ).order_by(models.Consolidado.data_referencia.asc()).all()
    return historico

# Rota 4: Estatísticas
@app.get("/api/estatisticas")
def get_estatisticas(db: Session = Depends(database.get_db)):
    top_5 = db.query(models.DespesaAgregada).order_by(
        models.DespesaAgregada.valor_total.desc()
    ).limit(5).all()
    
    dist_uf = db.query(
        models.DespesaAgregada.uf,
        func.sum(models.DespesaAgregada.valor_total).label("total")
    ).group_by(models.DespesaAgregada.uf).all()
    
    stats = db.query(
        func.sum(models.Consolidado.valor_despesas).label("total"),
        func.avg(models.Consolidado.valor_despesas).label("media")
    ).first()
    
    return {
        "total_despesas": stats.total if stats.total else 0,
        "media_geral": stats.media if stats.media else 0,
        "top_5_operadoras": top_5,
        "distribuicao_uf": [{"uf": row.uf, "total": float(row.total)} for row in dist_uf]
    }