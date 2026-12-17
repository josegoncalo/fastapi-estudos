from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session, selectinload

from app.database import Base, engine, get_db
from app.models import Curso, Aula
from app.schemas import (
    CursoCreate,
    CursoUpdate,
    CursoResponse,
    AulaCreate,
    AulaResponse
)

# Executado durante a inicialização da aplicação.
@asynccontextmanager
async def lifespan(app: FastAPI):

    # Cria as tabelas que ainda não existem no banco.
    # Os modelos precisam ter sido importados antes desta chamada.
    Base.metadata.create_all(bind=engine)

    yield

    # Não precisamos executar nenhuma ação adicional
    # quando a aplicação for encerrada.


# Cria a aplicação FastAPI.
app = FastAPI(
    title="API de Cursos e Aulas",
    description="CRUD de cursos e aulas com FastAPI e PostgreSQL",
    version="1.0.0",
    lifespan=lifespan
)


# Rota inicial para verificar se a API está funcionando.
@app.get("/")
def inicio():
    return {
        "mensagem": "API de Cursos e Aulas funcionando!"
    }

# ============================================================
# CRUD DE CURSOS
# ============================================================


# CREATE - Cadastra um novo curso.
@app.post(
    "/cursos",
    response_model=CursoResponse,
    status_code=status.HTTP_201_CREATED
)
def criar_curso(
    dados: CursoCreate,
    db: Session = Depends(get_db)
):

    # Converte os dados recebidos em um objeto do modelo ORM.
    novo_curso = Curso(**dados.model_dump())

    # Adiciona o objeto à sessão.
    db.add(novo_curso)

    # Envia a operação de INSERT ao banco.
    db.commit()

    # Atualiza o objeto com os dados gerados pelo banco,
    # incluindo o identificador.
    db.refresh(novo_curso)

    return novo_curso


# READ - Consulta todos os cursos.
@app.get(
    "/cursos",
    response_model=list[CursoResponse]
)
def listar_cursos(
    db: Session = Depends(get_db)
):

    # selectinload carrega também as aulas de cada curso.
    cursos = (
        db.query(Curso)
        .options(selectinload(Curso.aulas))
        .all()
    )

    return cursos


# READ - Consulta um curso pelo identificador.
@app.get(
    "/cursos/{curso_id}",
    response_model=CursoResponse
)
def consultar_curso(
    curso_id: int,
    db: Session = Depends(get_db)
):

    # Procura o curso pelo ID e carrega suas aulas.
    curso = (
        db.query(Curso)
        .options(selectinload(Curso.aulas))
        .filter(Curso.id == curso_id)
        .first()
    )

    # Se não encontrar, retorna HTTP 404.
    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso não encontrado"
        )

    return curso


# UPDATE - Atualiza os dados de um curso.
@app.put(
    "/cursos/{curso_id}",
    response_model=CursoResponse
)
def atualizar_curso(
    curso_id: int,
    dados: CursoUpdate,
    db: Session = Depends(get_db)
):

    # Localiza o curso que será atualizado.
    curso = (
        db.query(Curso)
        .options(selectinload(Curso.aulas))
        .filter(Curso.id == curso_id)
        .first()
    )

    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso não encontrado"
        )

    # Transforma os dados recebidos em um dicionário.
    dados_atualizados = dados.model_dump()

    # Atualiza cada atributo do objeto.
    for campo, valor in dados_atualizados.items():
        setattr(curso, campo, valor)

    # Confirma a alteração no banco.
    db.commit()

    # Atualiza o objeto com os dados persistidos.
    db.refresh(curso)

    return curso


# DELETE - Exclui um curso.
@app.delete(
    "/cursos/{curso_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_curso(
    curso_id: int,
    db: Session = Depends(get_db)
):

    # Localiza o curso.
    curso = db.query(Curso).filter(
        Curso.id == curso_id
    ).first()

    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso não encontrado"
        )

    # Solicita a exclusão do curso.
    db.delete(curso)

    # Confirma a exclusão.
    # As aulas também serão excluídas pela configuração
    # cascade="all, delete-orphan" do relacionamento.
    db.commit()

    # HTTP 204 indica sucesso sem conteúdo de resposta.
    return None

# ============================================================
# CRUD DE AULAS
# ============================================================


# CREATE - Cadastra uma aula para determinado curso.
@app.post(
    "/cursos/{curso_id}/aulas",
    response_model=AulaResponse,
    status_code=status.HTTP_201_CREATED
)
def criar_aula(
    curso_id: int,
    dados: AulaCreate,
    db: Session = Depends(get_db)
):

    # Primeiro verificamos se o curso informado existe.
    curso = db.query(Curso).filter(
        Curso.id == curso_id
    ).first()

    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso não encontrado"
        )

    # Cria a aula com os dados recebidos e o ID do curso.
    nova_aula = Aula(
        **dados.model_dump(),
        curso_id=curso_id
    )

    # Adiciona a aula à sessão.
    db.add(nova_aula)

    # Persiste a aula no PostgreSQL.
    db.commit()

    # Atualiza o objeto com o ID gerado pelo banco.
    db.refresh(nova_aula)

    return nova_aula


# READ - Lista todas as aulas de um curso.
@app.get(
    "/cursos/{curso_id}/aulas",
    response_model=list[AulaResponse]
)
def listar_aulas(
    curso_id: int,
    db: Session = Depends(get_db)
):

    # Verifica se o curso existe.
    curso = db.query(Curso).filter(
        Curso.id == curso_id
    ).first()

    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso não encontrado"
        )

    # Retorna somente as aulas vinculadas ao curso.
    aulas = db.query(Aula).filter(
        Aula.curso_id == curso_id
    ).all()

    return aulas


# READ - Consulta uma aula pelo seu identificador.
@app.get(
    "/aulas/{aula_id}",
    response_model=AulaResponse
)
def consultar_aula(
    aula_id: int,
    db: Session = Depends(get_db)
):

    aula = db.query(Aula).filter(
        Aula.id == aula_id
    ).first()

    if aula is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aula não encontrada"
        )

    return aula


# UPDATE - Atualiza uma aula.
@app.put(
    "/aulas/{aula_id}",
    response_model=AulaResponse
)
def atualizar_aula(
    aula_id: int,
    dados: AulaCreate,
    db: Session = Depends(get_db)
):

    # Localiza a aula.
    aula = db.query(Aula).filter(
        Aula.id == aula_id
    ).first()

    if aula is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aula não encontrada"
        )

    # Atualiza os atributos da aula.
    dados_atualizados = dados.model_dump()

    for campo, valor in dados_atualizados.items():
        setattr(aula, campo, valor)

    # Confirma as alterações no banco.
    db.commit()

    # Atualiza o objeto com os dados persistidos.
    db.refresh(aula)

    return aula


# DELETE - Exclui uma aula.
@app.delete(
    "/aulas/{aula_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_aula(
    aula_id: int,
    db: Session = Depends(get_db)
):

    # Localiza a aula.
    aula = db.query(Aula).filter(
        Aula.id == aula_id
    ).first()

    if aula is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aula não encontrada"
        )

    # Exclui a aula.
    db.delete(aula)

    # Confirma a exclusão no banco.
    db.commit()

    return None
