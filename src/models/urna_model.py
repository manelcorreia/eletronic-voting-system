from typing import TYPE_CHECKING
from sqlalchemy import String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import Base

if TYPE_CHECKING:
    from src.models.pessoa_model import Pessoa
    from src.models.candidatura_model import Candidatura

class Urna(Base):
    __tablename__ = 'urnas'
    id: Mapped[int] = mapped_column(primary_key=True)
    localidade: Mapped[str] = mapped_column(String(120), unique=True)
    fechada: Mapped[bool] = mapped_column(default=True, server_default=true())
    regiao: Mapped[str] = mapped_column(String(100))

    pessoas: Mapped[list["Pessoa"]] = relationship(back_populates="urna")
    candidaturas: Mapped[list["Candidatura"]] = relationship(back_populates="urna", lazy="selectin")