import json
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict

from br_legislacao_nucleo.organizacao.formatador_tabela import formatar_tabela
from br_legislacao_nucleo.organizacao.ligacao_norma import LigacaoNorma
from br_legislacao_nucleo.organizacao.tipo_relacao import TipoRelacao

_APRESENTACAO = """# Ligações entre as normas

Qual norma altera, revoga ou regulamenta qual, artigo por artigo. Gerada pela coleta; não edite.

A leitura é automática, pela frase do texto. Confira a frase em `ligacoes.jsonl`, que traz também \
as citações simples, resumidas no fim desta página.

"""


def gerar_ligacoes_jsonl(ligacoes: Sequence[LigacaoNorma]) -> str:
    return "".join(json.dumps(asdict(ligacao), ensure_ascii=False) + "\n" for ligacao in ligacoes)


def gerar_ligacoes_markdown(ligacoes: Sequence[LigacaoNorma]) -> str:
    fortes = [ligacao for ligacao in ligacoes if ligacao.relacao is not TipoRelacao.CITA]
    linhas = [
        (
            ligacao.origem_id,
            ligacao.origem_rotulo,
            ligacao.relacao.replace("_", " "),
            ligacao.destino_id or f"{ligacao.destino} (fora do acervo)",
            ", ".join(ligacao.dispositivos) or "-",
        )
        for ligacao in fortes
    ]
    tabela = formatar_tabela(("Norma", "Onde", "Relação", "Outra norma", "Artigos"), linhas)
    return _APRESENTACAO + tabela + _resumir_citacoes(ligacoes)


def _resumir_citacoes(ligacoes: Sequence[LigacaoNorma]) -> str:
    contagem = Counter(
        ligacao.destino_id or ligacao.destino
        for ligacao in ligacoes
        if ligacao.relacao is TipoRelacao.CITA
    )
    linhas = [(destino, str(vezes)) for destino, vezes in contagem.most_common()]
    return "\n## Normas citadas\n\n" + formatar_tabela(("Norma", "Artigos que a citam"), linhas)
