# -*- coding: utf-8 -*-
"""PAINEL "USAR NO CELULAR" (06/12/2026, Claude: infraestrutura). Peça COMUM, irmã de celular.py.
Devolve, para a tela do PC, o que o doug precisa para abrir o programa no celular: se a porta do celular está ligada, o endereço, o PIN e o QR.
Não abre porta nem mexe no porteiro: só LÊ o que celular.ligar() já gravou (dados\\_celular.json) e testa se a porta responde.
O QR é do gerador próprio (qr_simples.py, sem biblioteca de terceiros).

Uso no programa (3 linhas):
    sys.path.insert(0, os.path.abspath(os.path.join(AQUI, '..', '..', '_COMUM', 'CELULAR')))
    import painel
    # dentro da ação do programa, ex.: 'celular_info': lambda: painel.info(self.dados, self.porta, 'Feche e abra INICIAR_CELULAR.bat.')
E marque essa ação como "só no PC" (o celular não precisa ver o PIN dele mesmo): ver LEIAME.md."""
import json
import os
import socket

import qr_simples
import rede_local

AVISOS = ['O celular e o PC precisam estar no mesmo Wi-Fi.',
          'Na primeira vez o Windows pergunta sobre a rede: marque "Redes privadas".',
          'O PIN muda toda vez que o programa abre. PIN válido por 15 minutos; sessão de até 12 horas. 5 PINs errados bloqueiam o aparelho por 5 minutos.',
          'HTTP sem TLS só em rede confiável ou VPN privada criptografada. Não abra a porta no roteador.']


def info(pasta_dados, porta, como_ligar='Feche o programa e abra INICIAR_CELULAR.bat (a janela preta mostra o endereço e o PIN).'):
    """estado do acesso do celular. pasta_dados = a mesma passada a celular.ligar(); porta = a porta normal do programa (a do celular é porta+1000)."""
    porta_cel = int(os.environ.get('CELULAR_PORTA') or (int(porta) + 1000))
    ligado = False
    try:
        with socket.create_connection((os.environ.get('ASTRAL_CONNECT_HOST', '127.0.0.1').replace('0.0.0.0','127.0.0.1'), porta_cel), timeout=0.6):
            ligado = True
    except OSError:
        pass
    pin = None
    try:
        with open(os.path.join(pasta_dados, '_celular.json'), encoding='utf-8') as f:
            pin = str(json.load(f).get('pin') or '') or None
    except (OSError, ValueError):
        pass
    esquema = 'https' if os.environ.get('ASTRAL_TLS_CERT') else 'http'
    host = os.environ.get('ASTRAL_CONNECT_HOST')
    urls = [f'{esquema}://{ip}:{porta_cel}/' for ip in ([host] if host and host != '0.0.0.0' else rede_local.ips_da_rede())]
    if os.environ.get('ASTRAL_CONNECT_URL'):
        urls = [os.environ['ASTRAL_CONNECT_URL']]
    qr = None
    if urls and ligado:
        try:
            qr = qr_simples.svg(urls[0], 'L', 5)
        except ValueError:
            qr = None
    return {'ligado': ligado, 'enderecos': urls, 'pin': pin if ligado else None, 'qr_svg': qr, 'porta': porta_cel,
            'como_ligar': como_ligar, 'avisos': list(AVISOS)}
