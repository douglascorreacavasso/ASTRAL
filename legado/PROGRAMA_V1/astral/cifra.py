# -*- coding: utf-8 -*-
"""ASTRAL · perfil cifrado com a proteção de dados do Windows (DPAPI), sem biblioteca extra e sem internet. V5 (Claude, 21/11/2026).
Pedido no desenho (tela 02 e defesa do atacante 'dados de terceiros sem cifra'): data, hora e cidade das pessoas ficam cifradas no disco.
Como funciona: o Windows cifra com a chave do USUÁRIO logado (CryptProtectData). Só esse usuário, neste PC, consegue abrir.
CUIDADO (por isso é opcional, em Configurações): copiar o arquivo cifrado para outro PC ou outro usuário NÃO abre. Para levar os dados,
desligue a cifra antes (o arquivo volta a ficar legível)."""
import base64
import ctypes
import sys

ENTROPIA = b"ASTRAL-28-perfil"
MARCA = "dpapi-usuario-v1"


class _BLOB(ctypes.Structure):
    _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]


def disponivel():
    return sys.platform == "win32"


def _blob(b):
    buf = ctypes.create_string_buffer(b, len(b))
    return _BLOB(len(b), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf


def _chamar(fn, dados):
    if not disponivel():
        raise RuntimeError("a cifra do perfil usa a proteção de dados do Windows e só funciona no Windows")
    ent, b1 = _blob(dados)
    ext, b2 = _blob(ENTROPIA)
    sai = _BLOB()
    ok = fn(ctypes.byref(ent), None, ctypes.byref(ext), None, None, 0x01, ctypes.byref(sai))   # 0x01 = CRYPTPROTECT_UI_FORBIDDEN
    if not ok:
        raise OSError(f"DPAPI recusou (erro {ctypes.GetLastError()}): o arquivo foi cifrado por outro usuário ou outro PC?")
    try:
        return ctypes.string_at(sai.pbData, sai.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(sai.pbData)


def cifrar(texto):
    return {"cifrado": MARCA, "dados": base64.b64encode(_chamar(ctypes.windll.crypt32.CryptProtectData, texto.encode("utf-8"))).decode("ascii")}


def decifrar(obj):
    return _chamar(ctypes.windll.crypt32.CryptUnprotectData, base64.b64decode(obj["dados"])).decode("utf-8")


def e_cifrado(obj):
    return isinstance(obj, dict) and obj.get("cifrado") == MARCA and "dados" in obj
