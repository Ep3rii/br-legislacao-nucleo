from pathlib import Path

import pytest

from br_legislacao_nucleo.consolidacao.leitor_consolidacao import ler_consolidacao
from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao

ROTEIRO = """
base = "codigo"

[[alteracao]]
lei = "Lei nº 9/2020"
artigo = "1"
acao = "revogar"
dispositivo = ["I"]
"""


def montar(raiz: Path, roteiro: str) -> Path:
    (raiz / "transcricoes").mkdir()
    (raiz / "consolidacoes").mkdir()
    (raiz / "transcricoes/codigo.txt").write_text("Art. 1º Caput:\nI - item.\n", encoding="utf-8")
    (raiz / "consolidacoes/atual.toml").write_text(roteiro, encoding="utf-8")
    return raiz / "transcricoes"


def test_aplica_o_roteiro_sobre_a_transcricao_base(tmp_path: Path) -> None:
    extraido = ler_consolidacao(montar(tmp_path, ROTEIRO), "atual")

    assert extraido.paragrafos == ["Art. 1º Caput:", "I - (Revogado pela Lei nº 9/2020)"]


@pytest.mark.parametrize("trecho", ['acao = "revogar"', 'base = "codigo"', 'lei = "Lei nº 9/2020"'])
def test_campo_ausente_informa_o_roteiro(tmp_path: Path, trecho: str) -> None:
    pasta = montar(tmp_path, ROTEIRO.replace(trecho, ""))

    with pytest.raises(ErroConversao, match=r"atual\.toml"):
        ler_consolidacao(pasta, "atual")
