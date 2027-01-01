from collections.abc import Sequence
from pathlib import Path

from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.organizacao.avaliador_qualidade import avaliar_qualidade
from br_legislacao_nucleo.organizacao.extrator_ligacoes import extrair_ligacoes
from br_legislacao_nucleo.organizacao.gerador_ligacoes import (
    gerar_ligacoes_jsonl,
    gerar_ligacoes_markdown,
)
from br_legislacao_nucleo.organizacao.gerador_pendencias import gerar_pendencias
from br_legislacao_nucleo.organizacao.gerador_qualidade import (
    gerar_qualidade_json,
    gerar_qualidade_markdown,
)
from br_legislacao_nucleo.organizacao.indice_normas import IndiceNormas
from br_legislacao_nucleo.organizacao.leitor_trechos import ler_trechos

_PASTA = Path("organizacao")


def organizar_repositorio(raiz: Path, fichas: Sequence[FichaNorma]) -> None:
    """Lê os textos já publicados e gera as fichas de qualidade, as pendências e as ligações."""
    indice = IndiceNormas(fichas)
    trechos = {ficha.id: ler_trechos(raiz, ficha) for ficha in fichas}
    qualidades = [avaliar_qualidade(ficha, trechos[ficha.id]) for ficha in fichas]
    ligacoes = [
        ligacao
        for ficha in fichas
        for ligacao in extrair_ligacoes(ficha, trechos[ficha.id], indice)
    ]
    arquivos = {
        "QUALIDADE.md": gerar_qualidade_markdown(qualidades),
        "qualidade.json": gerar_qualidade_json(qualidades),
        "PENDENCIAS.md": gerar_pendencias(qualidades, ligacoes),
        "LIGACOES.md": gerar_ligacoes_markdown(ligacoes),
        "ligacoes.jsonl": gerar_ligacoes_jsonl(ligacoes),
    }
    (raiz / _PASTA).mkdir(exist_ok=True)
    for nome, conteudo in arquivos.items():
        (raiz / _PASTA / nome).write_text(conteudo, encoding="utf-8", newline="\n")
