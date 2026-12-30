import pytest
import os
from sqlalchemy import create_engine, event
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from src.core.security import hash_password
from src.models.urna_model import Urna
from src.models.pessoa_model import Pessoa
from src.models.base import Base
from src.models.candidato_model import Candidato
from src.models.candidatura_model import Candidatura
from src.repositories.urna_repository import UrnaRepository
from src.repositories.candidato_repository import CandidatoRepository
from src.repositories.candidatura_repository import CandidaturaRepository
from src.repositories.pessoa_repository import PessoaRepository

os.environ.setdefault("SECRET_KEY", "chave-so-para-testes")
os.environ.setdefault("DATABASE_URL", "sqlite://")

@pytest.fixture
def session():
    """Sessão ligada a uma BD SQLite em memória, nova para cada teste."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )


    @event.listens_for(engine, "connect")
    def _ativar_fks(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine)() as session:
        yield session
    engine.dispose()

@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _ativar_fks(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine)
    engine.dispose()

@pytest.fixture
def client(session_factory):
    from fastapi.testclient import TestClient

    from src.api.dependencies import get_db
    from src.api.main import app

    def sessao_de_teste():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = sessao_de_teste
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.fixture
def repo_urna(session):
    """Repositório já ligado à sessão de teste."""
    return UrnaRepository(session)

@pytest.fixture
def repo_pessoa(session):
    return PessoaRepository(session)

@pytest.fixture
def repo_candidato(session):
    return CandidatoRepository(session)

@pytest.fixture
def repo_candidatura(session):
    return CandidaturaRepository(session)

@pytest.fixture
def token_de(client, session_factory):
    """Cria um utilizador na BD, faz login e devolve o cabeçalho de autorização"""
    def _token(cc:str, password: str = "Segredo123#", cargo: str = "pessoa", urna_id: int = 1):
        with session_factory() as s:
            if s.get(Urna, urna_id) is None:
                s.add(Urna(id=urna_id, localidade="talaide", regiao="cascais", fechada=False))
            s.add(Pessoa(nome="Teste", cc=cc, password_hash=hash_password(password), cargo=cargo, urna_id=urna_id))

            s.commit()

        endpoint = {
            "admin": "/auth/login/admin",
            "responsavel": "/auth/confirmacao_responsavel",
        }.get(cargo, "/auth/login")

        resposta = client.post(endpoint, data={"username": cc, "password": password})
        assert resposta.status_code == 200, f"LOGIN {resposta.status_code}: {resposta.json()}"
        return {"Authorization": f"Bearer {resposta.json() ['access_token']}"}
    return _token

@pytest.fixture
def pessoa(session):
    with session as s:
        p = Pessoa(nome="manu", cc="123456789", password_hash=hash_password("Segredo123#"))
        s.add(p)
        s.commit()
        return p.id