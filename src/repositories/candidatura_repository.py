from sqlalchemy import select, func, update
from sqlalchemy.orm import Session

from src.models.candidato_model import Candidato
from src.models.candidatura_model import Candidatura
from src.models.pessoa_model import Pessoa

class CandidaturaRepository:
    def __init__(self, session: Session):
        self.session = session

    def adicionar_candidatura(self, urna_id: int, candidato_id: int) -> Candidatura:
        model = Candidatura(urna_id=urna_id, candidato_id=candidato_id)
        self.session.add(model)
        return model

    def obter_candidatura_urna_candidato(self, urna_id: int, candidato_id: int) -> Candidatura | None:
        comando = select(Candidatura).where(Candidatura.urna_id == urna_id, Candidatura.candidato_id == candidato_id)
        return self.session.scalars(comando).one_or_none()

    def voto(self, pessoa: Pessoa, candidatura: Candidatura):
        self.session.execute(
            update(Candidatura)
            .where(Candidatura.urna_id == candidatura.urna_id,
                   Candidatura.candidato_id == candidatura.candidato_id)
            .values(votos=Candidatura.votos + 1)
        )
        pessoa.votou = True

    def obter_candidaturas(self, skip: int = 0, limit: int | None = None) -> list[Candidatura]:
        comando = select(Candidatura).order_by(Candidatura.votos.desc(), Candidatura.urna_id.asc()).offset(skip)
        if limit is not None:
            comando = comando.limit(limit)
        return list(self.session.scalars(comando).all())

    def contar_votos_na_urna(self, urna_id: int) -> int:
        comando = select(func.sum(Candidatura.votos)).where(Candidatura.urna_id == urna_id)
        return self.session.execute(comando).scalar() or 0

    def apagar_candidatura(self, candidatura: Candidatura):
        self.session.delete(candidatura)

    def votos_por_partido(self) -> dict[str,int]:
        comando = select(
            Candidato.partido,
            func.coalesce(func.sum(Candidatura.votos), 0),
        ).join(Candidatura, Candidatura.candidato_id == Candidato.id).group_by(Candidato.partido)

        resultados = self.session.execute(comando).all()

        return dict(resultados)