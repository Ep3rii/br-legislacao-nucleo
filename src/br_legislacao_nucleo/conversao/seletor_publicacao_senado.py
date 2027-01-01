from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.leitor_json_ld import (
    como_lista_de_objetos,
    como_objeto,
    ler_objeto_json,
)
from br_legislacao_nucleo.conversao.publicacao_senado import PublicacaoSenado
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto

# Códigos da API, em ordem de preferência: compilação do Senado, da Câmara e texto original.
# ATMVATRA, a compilação traduzida, fica de fora.
_VERSAO_POR_TIPO = {
    "ATMVA": VersaoTexto.COMPILADA,
    "ATMVACD": VersaoTexto.COMPILADA,
    "PUB": VersaoTexto.ORIGINAL,
}


def selecionar_publicacao_senado(corpo: bytes) -> PublicacaoSenado:
    detalhe = como_objeto(ler_objeto_json(corpo, "Senado").get("DetalheDocumento"))
    documentos = como_lista_de_objetos(como_objeto(detalhe.get("documentos")).get("documento"))
    if len(documentos) != 1:
        raise ErroConversao(f"Senado: esperada uma norma; recebidas {len(documentos)}")
    norma = documentos[0]
    publicacoes = como_lista_de_objetos(como_objeto(norma.get("publicacoes")).get("publicacao"))
    binario_por_tipo = {
        publicacao.get("tipo"): publicacao.get("idBinario")
        for publicacao in publicacoes
        if publicacao.get("temTexto") == "S" and publicacao.get("idBinario")
    }
    tipo = next((tipo for tipo in _VERSAO_POR_TIPO if tipo in binario_por_tipo), None)
    if tipo is None:
        raise ErroConversao(
            f"Senado: norma {norma.get('id')} sem texto; tipos com texto: {list(binario_por_tipo)}"
        )
    return PublicacaoSenado(
        url=f"https://legis.senado.leg.br/norma/{norma['id']}/publicacao/{binario_por_tipo[tipo]}",
        versao=_VERSAO_POR_TIPO[tipo],
    )
