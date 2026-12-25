from datetime import timedelta

import pytest

from src.core.exceptions import TokenInvalidoError
from src.core.security import hash_password, verify_password, criar_token, ler_token


# passwords e hash

def test_hash_nao_guarda_texto_password():
    assert hash_password("Abcdef1#x") != "Abcdef1#x"

def test_passwords_iguais_hash_diferentes():
    assert hash_password("Abcdef1#x") != hash_password("Abcdef1#x")

def test_password_certa_e_errada():
    hash_ = hash_password("Abcdef1#x")

    assert verify_password("Abcdef1#x", hash_)
    assert not verify_password("Abcdef1#y", hash_)

# tokens

def test_token_devolve_id_do_utilizador():
    token = criar_token(84, "access", timedelta(minutes=5))
    assert ler_token(token, "access") == 84

def test_refresh_nao_funciona_como_access_e_vice_versa():
    access = criar_token(84, "access", timedelta(minutes=5))
    refresh = criar_token(84, "refresh", timedelta(days=1))

    with pytest.raises(TokenInvalidoError):
        ler_token(access, "refresh")

    with pytest.raises(TokenInvalidoError):
        ler_token(refresh, "access")

def test_token_expirado_e_recusado():
    token = criar_token(84, "access", timedelta(seconds=-1))
    with pytest.raises(TokenInvalidoError):
        ler_token(token, "access")

def test_texto_qualquer_nao_funciona_como_token():
    with pytest.raises(TokenInvalidoError):
        ler_token("qualquer-texto-ah", "access")

def test_token_adulterado_e_recusado():
    token = criar_token(84, "access", timedelta(minutes=5))
    adulterado = token[:3] + ("AAA" if not token.endswith("AAA") else "BBB")

    with pytest.raises(TokenInvalidoError):
        ler_token(adulterado, "access")

# api

def test_me_sem_token_da_401(client):
    assert client.get("/auth/me").status_code == 401

def test_me_com_token_valido(client, token_de):
    cabecalho = token_de("12345678")

    resposta = client.get("/auth/me", headers=cabecalho)

    assert resposta.status_code == 200
    assert resposta.json()["cc"] == "12345678"

def test_me_com_token_lixo_da_401(client):
    resposta = client.get("/auth/me", headers={"Authorization": "Bearer lixo"})

    assert resposta.status_code == 401