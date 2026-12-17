from sqlalchemy import (
    Integer,
    String,
    Numeric,
    ForeignKey,
    Enum as SQLAlchemyEnum
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import Modalidade
from decimal import Decimal


# ============================================================
# MODELO CURSO
# ============================================================

class Curso(Base):

    # Nome da tabela no PostgreSQL.
    __tablename__ = "curso"

    # Identificador do curso.
    # primary_key=True define a chave primária.
    # O PostgreSQL gera o valor automaticamente.
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # Nome do curso.
    # String(100) corresponde ao VARCHAR(100).
    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # Carga horária do curso.
    carga_horaria: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    # Modalidade do curso.
    # O tipo ENUM será criado no PostgreSQL.
    modalidade: Mapped[Modalidade] = mapped_column(
        SQLAlchemyEnum(
            Modalidade,
            name="modalidade_curso"
        ),
        nullable=False
    )

    # Relacionamento um-para-muitos.
    # Um curso pode possuir várias aulas.
    #
    # cascade="all, delete-orphan":
    # as aulas são excluídas quando o curso é excluído.
    aulas: Mapped[list["Aula"]] = relationship(
        back_populates="curso",
        cascade="all, delete-orphan"
    )


# ============================================================
# MODELO AULA
# ============================================================

class Aula(Base):

    # Nome da tabela no PostgreSQL.
    __tablename__ = "aula"

    # Identificador da aula.
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # Descrição da aula.
    descricao: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    # Tempo de duração da aula.
    # Numeric(6, 2) corresponde ao DECIMAL(6,2).
    #
    # Usamos Numeric para preservar a precisão decimal.
    tempoDuracao: Mapped[Decimal] = mapped_column(
        Numeric(6, 2),
        nullable=False
    )


    # Chave estrangeira que aponta para curso.id.
    curso_id: Mapped[int] = mapped_column(
        ForeignKey("curso.id", ondelete="CASCADE"),
        nullable=False
    )

    # Relacionamento muitos-para-um.
    # Cada aula pertence a um único curso.
    curso: Mapped["Curso"] = relationship(
        back_populates="aulas"
    )
