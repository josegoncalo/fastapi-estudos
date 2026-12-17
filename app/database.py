from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# URL de conexão com o PostgreSQL.
# db é o nome do serviço PostgreSQL no Docker Compose.
# A porta 5432 é a porta interna do container.
DATABASE_URL = (
    "postgresql+psycopg://fastapi:123456@db:5432/fastapi_db"
)

# Cria o mecanismo de conexão com o banco.
# O SQLAlchemy utiliza esse objeto para conversar com o PostgreSQL.
engine = create_engine(DATABASE_URL)

# Cria uma fábrica de sessões.
# Cada requisição poderá obter sua própria sessão.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# Classe-base para os modelos ORM.
# As classes Curso e Aula herdarão de Base.
class Base(DeclarativeBase):
    pass


# Dependência utilizada pelo FastAPI.
# Abre uma sessão e garante seu fechamento ao final da requisição.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
