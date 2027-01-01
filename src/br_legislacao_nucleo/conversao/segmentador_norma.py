import re
from collections import Counter
from collections.abc import Sequence

from br_legislacao_nucleo.conversao.ancora_dispositivo import (
    gerar_ancora,
    gerar_ancora_de_divisao,
)
from br_legislacao_nucleo.conversao.artigo_norma import ArtigoNorma
from br_legislacao_nucleo.conversao.bloco_norma import BlocoNorma
from br_legislacao_nucleo.conversao.detector_revogacao import esta_revogado
from br_legislacao_nucleo.conversao.divisor_trecho_longo import dividir_trecho_longo
from br_legislacao_nucleo.conversao.rotulo_artigo import separar_rotulo_artigo
from br_legislacao_nucleo.conversao.tipo_bloco import TipoBloco

_ITEM_DE_PRIMEIRO_NIVEL = re.compile(r"(\d+\.\d+)\.?\s")
_ABERTURA = "Preâmbulo"
_ESCOPO_ATO_DE_APROVACAO = "ato-de-aprovacao"
_ESCOPO_TRANSITORIAS = "adct"
_NIVEL_DO_ESCOPO = 1
_MAXIMO_CARACTERES_CONTEXTO = 300


class SegmentadorNorma:
    """Divide a norma em trechos citáveis; todo parágrafo pertence a exatamente um deles.

    O escopo (anexo, ADCT) entra no identificador porque a numeração recomeça em cada um.
    """

    def __init__(self, id_norma: str, inicio_do_corpo: str | None = None) -> None:
        self._id_norma = id_norma
        self._inicio_do_corpo = inicio_do_corpo
        self._escopo = _ESCOPO_ATO_DE_APROVACAO if inicio_do_corpo else ""
        self._divisoes: dict[int, str] = {}
        self._usos_por_ancora: Counter[str] = Counter()
        self._artigos: list[ArtigoNorma] = []
        self._abrir("trecho", _ABERTURA, "preambulo")

    def segmentar(self, blocos: Sequence[BlocoNorma]) -> list[ArtigoNorma]:
        usa_artigos = any(bloco.tipo is TipoBloco.ARTIGO for bloco in blocos)
        for bloco in blocos:
            self._receber(bloco, usa_artigos=usa_artigos)
        self._fechar()
        return self._artigos

    def _receber(self, bloco: BlocoNorma, *, usa_artigos: bool) -> None:
        if bloco.texto == self._inicio_do_corpo:
            self._fechar()
            self._escopo = ""
            self._abrir("trecho", _ABERTURA, "preambulo")
        if bloco.tipo.nivel_divisao is not None:
            self._entrar_na_divisao(bloco, bloco.tipo.nivel_divisao)
            return
        if bloco.tipo is TipoBloco.ARTIGO:
            rotulo = separar_rotulo_artigo(bloco.texto)[0]
            self._fechar()
            self._abrir("artigo", rotulo, gerar_ancora(rotulo))
        # Normas Regulamentadoras e anexos não têm artigos: a unidade citável é o item "5.1".
        elif bloco.tipo is TipoBloco.ITEM and (not usa_artigos or self._escopo):
            self._iniciar_item(bloco.texto)
        elif bloco.tipo is TipoBloco.TITULO_TABELA:
            self._iniciar_tabela(bloco.texto)
        self._linhas.append(bloco.texto)

    def _iniciar_tabela(self, titulo: str) -> None:
        rotulo = f"Tabela {titulo.split()[1]}"
        self._fechar()
        self._abrir("tabela", rotulo, gerar_ancora(rotulo))

    def _iniciar_item(self, texto: str) -> None:
        encontrado = _ITEM_DE_PRIMEIRO_NIVEL.match(texto)
        if encontrado is None:
            return
        self._fechar()
        self._abrir("item", encontrado.group(1), f"item-{gerar_ancora(encontrado.group(1))}")

    def _entrar_na_divisao(self, bloco: BlocoNorma, nivel: int) -> None:
        self._fechar()
        for inferior in [existente for existente in self._divisoes if existente >= nivel]:
            del self._divisoes[inferior]
        self._divisoes[nivel] = bloco.texto
        self._abrir("trecho", bloco.texto, self._atualizar_escopo(bloco))

    def _atualizar_escopo(self, bloco: BlocoNorma) -> str:
        """Devolve a âncora da divisão, vazia quando o próprio escopo já a identifica."""
        if bloco.tipo is TipoBloco.ANEXO:
            self._escopo = gerar_ancora_de_divisao(bloco.texto)
            return ""
        if bloco.texto.startswith("ATO DAS DISPOSIÇÕES"):
            self._escopo = _ESCOPO_TRANSITORIAS
            return ""
        if bloco.tipo is TipoBloco.PARTE:
            self._escopo = ""
        # Só o caminho completo distingue as várias "Seção I" de uma mesma lei.
        return "-".join(
            gerar_ancora_de_divisao(self._divisoes[nivel])
            for nivel in sorted(self._divisoes)
            if not (self._escopo and nivel == _NIVEL_DO_ESCOPO)
        )

    def _abrir(self, tipo: str, rotulo: str, ancora: str) -> None:
        self._tipo = tipo
        self._rotulo = rotulo
        self._ancora = "-".join(parte for parte in (self._escopo, ancora) if parte)
        self._linhas: list[str] = []

    def _fechar(self) -> None:
        if not self._linhas:
            return
        self._usos_por_ancora[self._ancora] += 1
        usos = self._usos_por_ancora[self._ancora]
        # "-2" se confundiria com o número de um subitem.
        sufixo = f"-rep{usos}" if usos > 1 else ""
        self._publicar_partes(f"{self._id_norma}#{self._ancora}{sufixo}")
        self._linhas = []

    def _publicar_partes(self, unidade: str) -> None:
        partes = dividir_trecho_longo(self._linhas)
        hierarquia = tuple(self._divisoes[nivel] for nivel in sorted(self._divisoes))
        contexto = self._linhas[0][:_MAXIMO_CARACTERES_CONTEXTO]
        if self._tipo == "tabela":
            # Sem o cabeçalho, as colunas das partes seguintes ficariam sem nome.
            contexto = "\n".join(self._linhas[:2])
        revogado = esta_revogado(self._linhas)
        for numero, texto in enumerate(partes, start=1):
            self._artigos.append(
                ArtigoNorma(
                    id=unidade if len(partes) == 1 else f"{unidade}-parte-{numero}",
                    unidade=unidade,
                    tipo=self._tipo,
                    rotulo=self._rotulo,
                    hierarquia=hierarquia,
                    texto=texto,
                    parte=numero,
                    total_partes=len(partes),
                    contexto=contexto if numero > 1 else None,
                    revogado=revogado,
                )
            )
