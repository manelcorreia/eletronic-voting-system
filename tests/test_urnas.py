import pytest


def cabecalho(token_dict):
    return token_dict

def criar_urna(client, headers,localidade="Madalena", regiao="Pico") -> int:
    corpo = {"localidade": localidade, "regiao": regiao}
    return client.post("/urnas", json=corpo, headers=headers).json()["id"]


# 1. Proteção básica: sem token dá 401 em todos os endpoints
@pytest.mark.parametrize("metodo, url, payload", [
    ("POST", "/urnas", {"localidade": "parede", "regiao": "cascais"}),
    ("PATCH", "/urnas/1/fechar", None),
    ("PATCH", "/urnas/1/abrir", None),
    ("GET", "/urnas", None),
    ("GET", "/urnas/1", None),
    ("GET", "/urnas/3/abstencao", None),
    ("GET", "/urnas/1/nao_votantes", None),
    ("GET", "/urnas/1/votantes", None),
    ("PATCH", "/urnas/1", {"localidade": "candelaria"}),
    ("DELETE", "/urnas/1", None),
    ("GET", "/urnas/1/votos/partido", None),
    ("GET", "/urnas/1/votos/livre", None),
    ("GET", "/urnas/1/percentagem_votos_partidos", None),
    ("GET", "/urnas/votos/partidos/panorama_geral_regioes", None),
    ("GET", "/urnas/votos/percentagens/cascais", None),
    ("GET", "/urnas/votos/partidos/cascais", None),
    ("GET", "/urnas/votos/livre/cascais", None),
])
def test_endpoints_urnas_sem_token_dao_401(client, metodo, url, payload):
    resposta = client.request(metodo, url, json=payload)
    assert resposta.status_code == 401


# 2. Nova tarefa: dono vem do token e não do pedido
def test_criar_urna_ignora_admin_no_pedido(client, token_de):
    admin = token_de("12345678", cargo="admin")
    outro = token_de("78456123")

    # Tenta forçar outro utilizador_id no corpo do pedido
    corpo = {
        "localidade": "carcavelos",
        "regiao": "lisboa",
    }
    resposta = client.post("/urnas", json=corpo, headers=admin)

    assert resposta.status_code == 201
    urna_id = resposta.json()["id"]

    # O dono real consegue ver a tarefa; o outro não
    assert client.get(f"/urnas/{urna_id}", headers=admin).status_code == 200
    assert client.get(f"/urnas/{urna_id}", headers=outro).status_code == 403


# 4. Matrizes de permissões (GET, PATCH, DELETE)
@pytest.mark.parametrize("quem, esperado", [
    (None, 401),
    ("user", 403),
    ("responsavel", 200),
    ("admin", 200),
])
def test_obter_urna_matriz(client, token_de, quem, esperado):
    admin = token_de("32165487", cargo="admin")
    urna_id = criar_urna(client, admin)

    contas = {
        "user": token_de("12345678", urna_id=urna_id),
        "admin": admin,
        "responsavel": token_de("78456123", cargo="responsavel", urna_id=urna_id),
    }

    resposta = client.get(f"/urnas/{urna_id}", headers=contas.get(quem, {}))
    assert resposta.status_code == esperado

def test_responsavel_nao_obtem_outra_urna(client, token_de):
    admin = token_de("32165487", cargo="admin")
    urna_a = criar_urna(client, admin, localidade="Urna A", regiao="Lisboa")
    urna_b = criar_urna(client, admin, localidade="Urna B", regiao="Cascais")

    responsavel_a = token_de("78456123", cargo="responsavel", urna_id=urna_a)

    assert client.get(f"/urnas/{urna_a}", headers=responsavel_a).status_code == 200
    assert client.get(f"/urnas/{urna_b}", headers=responsavel_a).status_code in (403, 404)


@pytest.mark.parametrize("quem, esperado", [
    (None, 401),
    ("user", 403),
    ("responsavel", 403),
    ("admin", 200),
])
def test_atualizar_urna_matriz(client, token_de, quem, esperado):
    contas = {
        "user": token_de("12345678"),
        "responsavel": token_de("32165487", cargo="responsavel"),
        "admin": token_de("78456123", cargo="admin"),
    }
    urna_id = criar_urna(client, contas["admin"])

    resposta = client.patch(
        f"/urnas/{urna_id}",
        json={"localidade": "Alterada"},
        headers=contas.get(quem, {}),
    )
    assert resposta.status_code == esperado


def test_utilizador_nao_altera_a_urna(client, token_de):
    admin = token_de("87654321", cargo="admin")
    user = token_de("12345678")
    urna_id = criar_urna(client, admin)

    client.patch(
        f"/urnas/{urna_id}",
        json={"localidade": "Hackeada"},
        headers=user,
    )

    urna = client.get(f"/urnas/{urna_id}", headers=admin).json()
    assert urna["localidade"] == "Madalena"

@pytest.mark.parametrize("quem, esperado", [
    (None, 401),
    ("user", 403),
    ("responsavel", 403),
    ("admin", 204),
])
def test_apagar_urna_matriz(client, token_de, quem, esperado):
    contas = {
        "user": token_de("12345678"),
        "responsavel": token_de("78456123", cargo="responsavel"),
        "admin": token_de("87123654", cargo="admin"),
    }
    urna_id = criar_urna(client, contas["admin"])

    resposta = client.delete(f"/urnas/{urna_id}", headers=contas.get(quem, {}))

    assert resposta.status_code == esperado

def test_outro_utilizador_nao_apaga_a_urna(client, token_de):
    admin = token_de("12345678", cargo="admin")
    user = token_de("87654321")
    urna_id = criar_urna(client, admin)

    client.delete(f"/urnas/{urna_id}", headers=user)

    assert client.get(f"/urnas/{urna_id}", headers=admin).status_code == 200