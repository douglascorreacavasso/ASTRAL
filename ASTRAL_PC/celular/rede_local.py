# -*- coding: utf-8 -*-
"""LABORATÓRIO ESOTÉRICO · endereços deste PC na rede de casa, para o painel "Usar no celular". Claude, 06/12/2026.
O acesso em si é a peça comum _COMUM\\CELULAR (celular.py, PIN); aqui só se descobre quais endereços privados o PC tem."""
import ipaddress
import socket


def ips_da_rede():
    """endereços IPv4 PRIVADOS deste PC na rede (o da rota principal primeiro); sem loopback, sem 169.254 e sem 100.x (VPN)."""
    achados = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.0.2.1", 9))               # UDP: não envia nada, só descobre a interface de saída
        achados.append(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            achados.append(info[4][0])
    except OSError:
        pass
    out = []
    for ip in achados:
        try:
            a = ipaddress.ip_address(ip)
        except ValueError:
            continue
        if not a.is_private or a.is_loopback or a.is_link_local or a.is_unspecified or ip in out:
            continue
        out.append(ip)
    return out
