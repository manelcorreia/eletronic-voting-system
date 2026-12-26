from datetime import timedelta

import pytest

from core.security import criar_token

REGISTO_PESSOA = {"nome":"manuel", "cc":"12345678", "password":"Segredo123#", "cargo":"admin", "urna_id":1}
REGISTO_URNA = {"localidade":"talaide", "regiao":"cascais"}

def registo(client, headers):
    client.post("/urnas/nova_urna", json=REGISTO_URNA, headers=headers)
    return client.post("/auth/registo", json=REGISTO_PESSOA, headers=headers)

def login(client, cc= REGISTO_PESSOA["cc"], password= REGISTO_PESSOA["password"]):
    return client.post("/auth/login", data={"username": cc, "password": password})

def registar_e_login(client, headers):
    registo(client, headers)
    return login(client).json()

def cabecalho(token):
    return {"Authorization": f"Bearer {token}"}

def admin_headers(token_de):
    return token_de(
        cc="99999999",
        password="Segredo123#",
        cargo="admin",
        urna_id=1,
    )

# teste ao registo

def test_registo_da_201_sem_mostrar_password(client, token_de):
    headers = admin_headers(token_de)
    resposta = registo(client, headers)

    assert resposta.status_code == 201
    assert "password" not in resposta.json()
    assert "password_hash" not in resposta.json()

def test_registo_duplicado_da_409(client, token_de):
    headers = admin_headers(token_de)
    registo(client, headers)
    assert registo(client, headers).status_code == 409

@pytest.mark.parametrize("campo, valor", [
    ("nome", "12"),
    ("cc", "nao_cc"),
    ("password", "123"),
])
def test_registo_invalido_da_422(client, token_de, campo, valor):
    headers = admin_headers(token_de)
    assert client.post("/auth/registo", json={**REGISTO_PESSOA, campo:valor}, headers=headers).status_code == 422

# test ao login
def test_login_devolve_os_dois_tokens(client, token_de):
    headers = admin_headers(token_de)
    resposta = registar_e_login(client, headers)

    assert resposta["access_token"] and resposta["refresh_token"]

def test_login_falha_com_a_mesma_mensagem(client, token_de):
    headers = admin_headers(token_de)
    registo(client, headers)

    errada = login(client, password="Errada#123")
    inexistente = login(client, cc="78654321")

    assert errada.status_code == inexistente.status_code == 401
    assert errada.json() == inexistente.json()

# test aos tokens (api)
def test_me_com_token_expirado_da_401(client):
    expirado = criar_token(1, "access", timedelta(seconds=-1))

    assert client.get("/auth/me", headers=cabecalho(expirado)).status_code == 401

# refresh

def test_refresh_da_novos_tokens(client, token_de):
    headers = admin_headers(token_de)
    tokens = registar_e_login(client, headers)

    resposta = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"], "access_token": tokens["access_token"]})
    assert resposta.status_code == 200
    assert resposta.json()["access_token"]

def test_access_token_nao_serve_de_refresh_e_vice_versa(client, token_de):
    headers = admin_headers(token_de)
    tokens = registar_e_login(client, headers)

    resposta = client.post("/auth/refresh", json={"refresh_token": tokens["access_token"]})
    resposta_1 = client.get("/auth/me", headers=cabecalho(tokens["refresh_token"]))

    assert resposta.status_code == 401
    assert resposta_1.status_code == 401