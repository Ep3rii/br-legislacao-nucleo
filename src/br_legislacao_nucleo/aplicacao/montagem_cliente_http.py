import time
from urllib.request import build_opener

from br_legislacao_nucleo.coleta.cliente_http import ClienteHttp
from br_legislacao_nucleo.coleta.cliente_http_com_retentativas import ClienteHttpComRetentativas
from br_legislacao_nucleo.coleta.cliente_http_com_robots import ClienteHttpComRobots
from br_legislacao_nucleo.coleta.cliente_http_urllib import ClienteHttpUrllib

# Identifica o projeto para que o órgão possa contatá-lo ou bloqueá-lo no robots.txt.
AGENTE = "br-legislacao-nucleo/0.1 (+https://github.com/Ep3rii/br-legislacao-nucleo)"


def montar_cliente_http() -> ClienteHttp:
    direto = ClienteHttpUrllib(build_opener(), AGENTE)
    return ClienteHttpComRobots(ClienteHttpComRetentativas(direto, time.sleep), AGENTE)
