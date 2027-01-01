"""Barras horizontais em SVG, desenhadas sem biblioteca: o GitHub mostra o arquivo direto."""

from collections.abc import Mapping
from html import escape

from br_legislacao_nucleo.organizacao.nomeador import contar, nomear
from br_legislacao_nucleo.organizacao.situacao_categoria import SituacaoCategoria
from br_legislacao_nucleo.organizacao.situacao_ente import SituacaoEnte

_LARGURA = 760
_INICIO_BARRAS = 210
_LARGURA_BARRAS = 490
_TOPO_BARRAS = 92
_ALTURA_BARRA = 22
_PASSO = 38
_ESPACO = 2
_RAIO = 4
_MINIMO_COM_NUMERO = 18
# As cores de cada tema foram verificadas para daltonismo e contraste.
_ESTILO = """<style>
svg { --fundo: #ffffff; --texto: #191919; --apoio: #666666; --feita: #257de0; --pendente: #f47230 }
@media (prefers-color-scheme: dark) {
svg { --fundo: #191919; --texto: #efefef; --apoio: #9c9c9c; --feita: #338ced; --pendente: #e76624 }
}
text { font: 14px system-ui, -apple-system, "Segoe UI", sans-serif; fill: var(--texto) }
.fundo { fill: var(--fundo) } .feita { fill: var(--feita) } .pendente { fill: var(--pendente) }
.titulo { font-size: 17px; font-weight: 600 } .apoio { fill: var(--apoio) }
.numero { font-size: 13px; font-weight: 600; text-anchor: middle; fill: #191919 }
.sobre-feita { fill: #ffffff } .categoria { text-anchor: end }
</style>"""


def desenhar_grafico(
    situacao: SituacaoEnte, titulo: str, nomes: Mapping[str, str], maior_total: int
) -> str:
    """`maior_total` é o da maior categoria do repositório, para todos terem a mesma escala."""
    altura = _TOPO_BARRAS + _PASSO * len(situacao.categorias)
    resumo = f"{contar(situacao.feitas, 'feita')}, {contar(situacao.pendentes, 'pendente')}"
    descricao = escape(f"{titulo}: {resumo}")
    linhas = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_LARGURA} {altura}" '
        f'width="{_LARGURA}" height="{altura}" role="img" aria-label="{descricao}">',
        _ESTILO,
        f'<rect class="fundo" width="{_LARGURA}" height="{altura}" rx="6"/>',
        f'<text class="titulo" x="20" y="30">{escape(titulo)}</text>',
        f'<text class="apoio" x="20" y="52">Normas por categoria: {resumo}</text>',
        *_desenhar_legenda(),
    ]
    for posicao, categoria in enumerate(situacao.categorias):
        topo = _TOPO_BARRAS + _PASSO * posicao
        linhas += _desenhar_barra(categoria, nomear(categoria.tema, nomes), topo, maior_total)
    return "\n".join([*linhas, "</svg>"]) + "\n"


def _desenhar_legenda() -> list[str]:
    return [
        f'<rect class="feita" x="{_INICIO_BARRAS}" y="66" width="12" height="12" rx="2"/>',
        f'<text x="{_INICIO_BARRAS + 18}" y="77">Feitas</text>',
        f'<rect class="pendente" x="{_INICIO_BARRAS + 84}" y="66" width="12" height="12" rx="2"/>',
        f'<text x="{_INICIO_BARRAS + 102}" y="77">Pendentes</text>',
    ]


def _desenhar_barra(
    categoria: SituacaoCategoria, nome: str, topo: int, maior_total: int
) -> list[str]:
    unidade = _LARGURA_BARRAS / maior_total
    feitas, pendentes = len(categoria.feitas), categoria.total_pendentes
    divisa = _INICIO_BARRAS + feitas * unidade
    fim = divisa + pendentes * unidade
    meio = topo + _ALTURA_BARRA / 2 + 5
    linhas = [
        f'<text class="categoria" x="{_INICIO_BARRAS - 12}" y="{meio:g}">{escape(nome)}</text>'
    ]
    if feitas:
        fim_feitas = divisa - _ESPACO if pendentes else divisa
        raio = 0 if pendentes else _RAIO
        linhas += _desenhar_segmento("feita", (_INICIO_BARRAS, fim_feitas), topo, feitas, raio)
    if pendentes:
        linhas += _desenhar_segmento("pendente", (divisa, fim), topo, pendentes, _RAIO)
    return [*linhas, f'<text class="apoio" x="{fim + 8:.1f}" y="{meio:g}">{categoria.total}</text>']


def _desenhar_segmento(
    classe: str, limites: tuple[float, float], topo: int, quantidade: int, raio: int
) -> list[str]:
    """`raio` arredonda só a ponta da barra; a divisa entre os segmentos fica reta."""
    inicio, fim = limites
    largura = fim - inicio
    base = topo + _ALTURA_BARRA
    segmento = [
        f'<path class="{classe}" d="M{inicio:.1f} {topo}H{fim - raio:.1f}'
        f"Q{fim:.1f} {topo} {fim:.1f} {topo + raio}V{base - raio}"
        f'Q{fim:.1f} {base} {fim - raio:.1f} {base}H{inicio:.1f}Z"/>'
    ]
    if largura >= _MINIMO_COM_NUMERO:
        centro, linha = inicio + largura / 2, topo + _ALTURA_BARRA / 2 + 5
        segmento.append(
            f'<text class="numero sobre-{classe}" x="{centro:.1f}" y="{linha:g}">'
            f"{quantidade}</text>"
        )
    return segmento
