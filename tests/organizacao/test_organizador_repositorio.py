import json
from dataclasses import replace
from pathlib import Path

import pytest

from br_legislacao_nucleo.catalogo.configuracao_repositorio import ConfiguracaoRepositorio
from br_legislacao_nucleo.catalogo.ficha_norma import FichaNorma
from br_legislacao_nucleo.catalogo.formato_fonte import FormatoFonte
from br_legislacao_nucleo.organizacao.organizador_repositorio import organizar_repositorio


@pytest.fixture
def raiz(tmp_path: Path, ficha: FichaNorma) -> Path:
    trecho = {
        "id": "lei-nova#art-1",
        "unidade": "lei-nova#art-1",
        "tipo": "artigo",
        "rotulo": "Art. 1º",
        "texto": "Art. 1º Fica revogada a Lei nº 5/2001.",
    }
    pasta = tmp_path / "textos/jsonl"
    pasta.mkdir(parents=True)
    (pasta / f"{ficha.id}.jsonl").write_text(json.dumps(trecho) + "\n", encoding="utf-8")
    return tmp_path


def test_gera_qualidade_pendencias_e_ligacoes(raiz: Path, ficha: FichaNorma) -> None:
    com_pendencia = replace(
        ficha, pendencias=("Falta o Anexo I.",), observacoes=("Erro da publicação.",)
    )
    configuracao = ConfiguracaoRepositorio("T", "R", organizar=True, nomes={"tributario": "Fisco"})
    sem_texto = replace(
        ficha, id="so-link", identificador="Lei nº 8/2002", formato=FormatoFonte.SOMENTE_LINK
    )

    organizar_repositorio(raiz, [com_pendencia, sem_texto], configuracao)

    pasta = raiz / "organizacao"
    qualidade = json.loads((pasta / "qualidade.json").read_text(encoding="utf-8"))
    pendencias = (pasta / "PENDENCIAS.md").read_text(encoding="utf-8")
    (ligacao,) = (pasta / "ligacoes.jsonl").read_text(encoding="utf-8").splitlines()
    assert qualidade["lei-nova"]["confianca"] == "alta"
    assert "Falta o Anexo I." in pendencias
    assert "Só o link oficial" in pendencias
    assert "| Fisco | 0 | 2 | 2 |" in pendencias
    assert "(../textos/markdown/lei-nova.md)" in pendencias
    assert "](grafico-acervo.svg)" in pendencias
    assert "Erro da publicação." in pendencias.partition("## Observações")[2]
    assert (pasta / "grafico-acervo.svg").exists()
    assert "Lei nº 5/2001" in pendencias
    assert json.loads(ligacao)["relacao"] == "revoga"
    assert "Lei Nova" in (pasta / "QUALIDADE.md").read_text(encoding="utf-8")
    assert "Lei nº 5/2001" in (pasta / "LIGACOES.md").read_text(encoding="utf-8")
