import re
from collections.abc import Sequence

from br_legislacao_nucleo.catalogo.conferencia import Conferencia
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.grau_confianca import GrauConfianca
from br_legislacao_nucleo.organizacao.lacunas_artigos import encontrar_lacunas
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma
from br_legislacao_nucleo.organizacao.trecho_publicado import TrechoPublicado

_MARCA_DE_NOTA = "[nota da transcrição:"
_ARTIGO_OMITIDO = re.compile(r"\[redação revogada omitida: Art\. (\d+)")
_REVOGADOS_EM_BLOCO = re.compile(
    r"^Arts\. ([\d.]+)º?\.? a ([\d.]+)º?\.? ?\((?:Revogados|Suprimidos)", re.MULTILINE
)
_CONFIANCA_DO_OCR = {
    Conferencia.AUTOMATICA: GrauConfianca.BAIXA,
    Conferencia.AMOSTRA: GrauConfianca.MEDIA,
    Conferencia.INTEGRAL: GrauConfianca.ALTA,
}


def avaliar_qualidade(ficha: FichaNorma, trechos: Sequence[TrechoPublicado]) -> QualidadeNorma:
    conferencia = ficha.conferencia or Conferencia.AUTOMATICA
    explicadas = _listar_ausencias_explicadas(ficha, trechos)
    lacunas = tuple(
        artigo
        for artigo in encontrar_lacunas(trecho.id for trecho in trechos)
        if artigo not in explicadas
    )
    return QualidadeNorma(
        ficha=ficha,
        leitura=_descrever_leitura(ficha, trechos),
        conferencia=conferencia,
        artigos=_contar_unidades(trechos, "artigo"),
        tabelas=_contar_unidades(trechos, "tabela"),
        notas=sum(trecho.texto.count(_MARCA_DE_NOTA) for trecho in trechos),
        lacunas=lacunas,
        confianca=_graduar(ficha, conferencia, lacunas) if trechos else None,
    )


def _listar_ausencias_explicadas(ficha: FichaNorma, trechos: Sequence[TrechoPublicado]) -> set[str]:
    omitidos = (numero for trecho in trechos for numero in _ARTIGO_OMITIDO.findall(trecho.texto))
    em_bloco = (
        str(numero)
        for trecho in trechos
        for primeiro, ultimo in _REVOGADOS_EM_BLOCO.findall(trecho.texto)
        for numero in range(_ler_numero(primeiro), _ler_numero(ultimo) + 1)
    )
    return {*omitidos, *em_bloco, *ficha.artigos_ausentes_no_original}


def _ler_numero(numero: str) -> int:
    return int(numero.replace(".", ""))


def _descrever_leitura(ficha: FichaNorma, trechos: Sequence[TrechoPublicado]) -> str:
    if not trechos:
        return "só link"
    return "OCR de documento digitalizado" if ficha.lida_por_ocr else "texto digital"


def _contar_unidades(trechos: Sequence[TrechoPublicado], tipo: str) -> int:
    return len({trecho.unidade for trecho in trechos if trecho.tipo == tipo})


def _graduar(ficha: FichaNorma, conferencia: Conferencia, lacunas: Sequence[str]) -> GrauConfianca:
    if ficha.lida_por_ocr:
        return GrauConfianca.BAIXA if lacunas else _CONFIANCA_DO_OCR[conferencia]
    return GrauConfianca.MEDIA if lacunas else GrauConfianca.ALTA
