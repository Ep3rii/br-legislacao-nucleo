from collections import defaultdict
from collections.abc import Iterable

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.citacao_norma import CitacaoNorma
from br_legislacao_nucleo.organizacao.localizador_citacoes import localizar_citacoes


class IndiceNormas:
    """Encontra no catálogo a norma que um texto cita por número e ano."""

    def __init__(self, fichas: Iterable[FichaNorma]) -> None:
        self._por_norma: dict[CitacaoNorma, str] = {}
        self._por_numero: defaultdict[tuple[str, int], set[str]] = defaultdict(set)
        for ficha in fichas:
            self._incluir(ficha)

    def localizar(self, citacao: CitacaoNorma) -> str | None:
        if citacao.ano is not None:
            return self._por_norma.get(citacao)
        candidatas = self._por_numero.get((citacao.especie, citacao.numero), set())
        return next(iter(candidatas)) if len(candidatas) == 1 else None

    def _incluir(self, ficha: FichaNorma) -> None:
        for citacao in localizar_citacoes(ficha.identificador)[:1]:
            # A primeira ficha vence: as seguintes são partes ou versões da mesma norma.
            id_norma = self._por_norma.setdefault(citacao, ficha.id)
            self._por_numero[citacao.especie, citacao.numero].add(id_norma)
