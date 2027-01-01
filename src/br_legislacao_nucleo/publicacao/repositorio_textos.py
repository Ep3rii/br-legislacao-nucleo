import hashlib
import json
import re
from pathlib import Path

from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.conversao.artigo_norma import ArtigoNorma
from br_legislacao_nucleo.conversao.versao_texto import VersaoTexto
from br_legislacao_nucleo.publicacao.texto_convertido import TextoConvertido

PASTA_MARKDOWN = Path("textos/markdown")
PASTA_JSONL = Path("textos/jsonl")
_HASH_NO_CABECALHO = re.compile(r'^sha256_conteudo: "([0-9a-f]{64})"$', re.MULTILINE)
_AVISO = "> Cópia para consulta e leitura por IAs. Não substitui a publicação oficial."
_AVISO_ORIGINAL = (
    "> **Texto da publicação original.** Ele pode ter sido alterado ou revogado "
    "depois; confira a versão vigente na fonte oficial."
)
_AVISO_CONSOLIDACAO = (
    "> **Consolidação feita por este projeto, sem valor oficial.** Parte do texto de publicação e "
    "aplica as alterações posteriores, cada uma marcada com a lei de origem. Os trechos "
    "`[nota da consolidação: ...]` não fazem parte da norma."
)
_AVISO_OCR = (
    "> **Texto lido por OCR de um documento digitalizado.** Pode haver erros de leitura, inclusive "
    "em números e valores; confira no [documento original]({url}) antes de usar. Os trechos "
    "`[nota da transcrição: ...]` não fazem parte da norma."
)


class RepositorioTextos:
    def __init__(self, raiz: Path) -> None:
        self._raiz = raiz

    def gravar(self, texto: TextoConvertido) -> bool:
        """Grava Markdown e JSONL; devolve False quando o conteúdo já era o mesmo.

        Sem essa comparação, a data da coleta mudaria todos os arquivos a cada execução e
        esconderia, no histórico do Git, as alterações reais da lei.
        """
        corpo = f"# {texto.ficha.titulo}\n\n{_montar_aviso(texto)}\n\n{texto.markdown}"
        jsonl = "".join(_serializar_artigo(artigo, texto) for artigo in texto.artigos)
        resumo = hashlib.sha256(f"{corpo}{jsonl}".encode()).hexdigest()
        arquivo_markdown = self._raiz / PASTA_MARKDOWN / f"{texto.ficha.caminho}.md"
        arquivo_jsonl = self._raiz / PASTA_JSONL / f"{texto.ficha.caminho}.jsonl"
        if _ler_hash_gravado(arquivo_markdown) == resumo:
            return False
        _escrever(arquivo_markdown, f"{_montar_cabecalho(texto, resumo)}\n{corpo}")
        _escrever(arquivo_jsonl, jsonl)
        _apagar_copias(self._raiz / PASTA_MARKDOWN, arquivo_markdown)
        _apagar_copias(self._raiz / PASTA_JSONL, arquivo_jsonl)
        return True


def _montar_aviso(texto: TextoConvertido) -> str:
    vigencia = texto.ficha.aviso_vigencia
    avisos = [f"> **Atenção:** {vigencia}", _AVISO] if vigencia else [_AVISO]
    if texto.ficha.formato is FormatoFonte.CONSOLIDACAO:
        avisos.append(_AVISO_CONSOLIDACAO)
    if texto.lido_por_ocr:
        avisos.append(_AVISO_OCR.format(url=texto.url_texto))
    if texto.versao_texto is VersaoTexto.ORIGINAL:
        avisos.append(_AVISO_ORIGINAL)
    return "\n>\n".join(avisos)


def _apagar_copias(pasta: Path, atual: Path) -> None:
    """Uma norma que muda de ente ou tema não pode ficar também na pasta antiga."""
    for arquivo in pasta.rglob(atual.name):
        if arquivo != atual:
            arquivo.unlink()


def _marcar_ente(texto: TextoConvertido) -> dict[str, str]:
    return {"ente": texto.ficha.ente} if texto.ficha.ente else {}


def _marcar_vigencia(texto: TextoConvertido) -> dict[str, str]:
    aviso = texto.ficha.aviso_vigencia
    return {"aviso_vigencia": aviso} if aviso else {}


def _marcar_ocr(texto: TextoConvertido) -> dict[str, bool]:
    """O campo só existe nos textos lidos por OCR, para não regravar todos os demais."""
    return {"lido_por_ocr": True} if texto.lido_por_ocr else {}


def _ler_hash_gravado(arquivo: Path) -> str | None:
    if not arquivo.exists():
        return None
    encontrado = _HASH_NO_CABECALHO.search(arquivo.read_text(encoding="utf-8"))
    return encontrado.group(1) if encontrado else None


def _escrever(arquivo: Path, conteudo: str) -> None:
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(conteudo, encoding="utf-8", newline="\n")


def _montar_cabecalho(texto: TextoConvertido, resumo: str) -> str:
    ficha = texto.ficha
    campos: dict[str, str | int | None] = {
        "id": ficha.id,
        "titulo": ficha.titulo,
        "identificador": ficha.identificador,
        "especie": ficha.especie,
        **_marcar_ente(texto),
        "tema": ficha.tema,
        "data_ato": texto.data_ato.isoformat() if texto.data_ato else None,
        "versao_texto": texto.versao_texto.value,
        **_marcar_vigencia(texto),
        **_marcar_ocr(texto),
        "fonte": texto.url_texto,
        "coletado_em": texto.coletado_em.isoformat(),
        "trechos_jsonl": len(texto.artigos),
        "redacoes_revogadas_omitidas": texto.trechos_riscados_omitidos,
        "sha256_conteudo": resumo,
    }
    # Um valor JSON é também YAML válido, o que dispensa uma biblioteca só para o cabeçalho.
    linhas = [f"{nome}: {json.dumps(valor, ensure_ascii=False)}" for nome, valor in campos.items()]
    return "\n".join(["---", *linhas, "---", ""])


def _serializar_artigo(artigo: ArtigoNorma, texto: TextoConvertido) -> str:
    campos = {
        "id": artigo.id,
        "unidade": artigo.unidade,
        "tipo": artigo.tipo,
        "norma": texto.ficha.identificador,
        "titulo_norma": texto.ficha.titulo,
        **_marcar_ente(texto),
        "rotulo": artigo.rotulo,
        "hierarquia": artigo.hierarquia,
        "contexto": artigo.contexto,
        "texto": artigo.texto,
        "parte": artigo.parte,
        "total_partes": artigo.total_partes,
        "revogado": artigo.revogado,
        "versao_texto": texto.versao_texto.value,
        **_marcar_vigencia(texto),
        **_marcar_ocr(texto),
        "fonte": texto.url_texto,
    }
    return json.dumps(campos, ensure_ascii=False) + "\n"
