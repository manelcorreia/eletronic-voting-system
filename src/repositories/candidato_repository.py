from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.candidato_model import Candidato

class CandidatoRepository:
    def __init__(self, session: Session):
        self.session = session

    def adicionar(self, nome: str, partido: str) -> Candidato:
        model = Candidato(nome=nome, partido=partido)
        self.session.add(model)
        return model

    def obter_por_nome(self, nome: str) -> Candidato | None:
        comando = select(Candidato).where(Candidato.nome == nome)
        return self.session.scalars(comando).one_or_none()

    def obter_por_id(self, candidato_id: int) -> Candidato | None:
        return self.session.get(Candidato, candidato_id)

    def total_votos_candidato(self, nome: str) -> int:
        candidato = self.obter_por_nome(nome)
        return candidato.total_votos

    def listar_candidatos(self, skip: int = 0, limit: int | None = None) -> list[Candidato]:
        comando = select(Candidato).order_by(Candidato.nome).offset(skip)
        if limit is not None:
            comando = comando.limit(limit)
        return list(self.session.scalars(comando).all())

    def dar_update(self, campos: dict, candidato_id: int) -> Candidato:
        candidato = self.obter_por_id(candidato_id)

        for chave, valor in campos.items():
            setattr(candidato, chave, valor)

        return candidato

    def apagar_candidato(self, candidato_id: int):
        candidato = self.obter_por_id(candidato_id)
        self.session.delete(candidato)