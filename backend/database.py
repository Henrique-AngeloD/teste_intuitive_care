from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Formato da URL: postgresql://USUARIO:SENHA@HOST:PORTA/NOME_DO_BANCO
DB_URL = "postgresql://postgres:postgres@localhost:5432/desafio_intuitive"

engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()