from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from app.enums import Modalidade

# ============================================================
# SCHEMAS DE AULA
# ============================================================

# Campos necessários para criar ou atualizar uma aula.
class AulaBase(BaseModel):

    descricao: str = Field(
        max_length=500,
        description="Descrição da aula"
    )

    tempoDuracao: Decimal = Field(
        gt=0,
        max_digits=6,
        decimal_places=2,
        description="Duração da aula"
    )


# Schema utilizado na criação de uma aula.
# O curso_id será obtido pelo endereço da requisição.
class AulaCreate(AulaBase):
    pass


# Schema utilizado na resposta da API.
class AulaResponse(AulaBase):

    id: int
    curso_id: int

    # Permite que o Pydantic leia objetos do SQLAlchemy.
    model_config = ConfigDict(from_attributes=True)


# ============================================================
# SCHEMAS DE CURSO
# ============================================================

# Campos comuns de um curso.
class CursoBase(BaseModel):

    nome: str = Field(
        max_length=100,
        description="Nome do curso"
    )

    carga_horaria: int = Field(
        gt=0,
        description="Carga horária em horas"
    )

    modalidade: Modalidade


# Schema utilizado na criação de um curso.
class CursoCreate(CursoBase):
    pass


# Schema utilizado na atualização de um curso.
class CursoUpdate(CursoBase):
    pass


# Schema utilizado na resposta da API.
class CursoResponse(CursoBase):

    id: int

    # Inclui as aulas do curso na resposta.
    aulas: list[AulaResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)
