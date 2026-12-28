from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey
from src.models.base import Base

if TYPE_CHECKING:
    from src.models.urna_model import Urna

class Pessoa(Base):
    __tablename__ = 'pessoas'
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    cc: Mapped[str] = mapped_column(String(8), unique=True)
    password_hash: Mapped[str] = mapped_column(String(250))
    urna_id: Mapped[int | None] = mapped_column(ForeignKey("urnas.id", ondelete="CASCADE"), nullable=True)
    votou: Mapped[bool] = mapped_column(default=False)
    cargo: Mapped[str] = mapped_column(String(20), default="pessoa", nullable=False)

    urna: Mapped["Urna | None"] = relationship(back_populates="pessoas")

    @property
    def localidade(self) -> str | None:
        return self.urna.localidade if self.urna else None