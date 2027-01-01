import pytest

from br_legislacao_nucleo.conversao.erro_conversao import ErroConversao
from br_legislacao_nucleo.conversao.seletor_link_pdf import selecionar_link_pdf

PADRAO_NR_05 = r"(?i)/nr[-_]?0?5(?!\d)[^/]*$"
PAGINA = b"""
<a href="/sst-portarias/2011/portaria_247_altera_a_nr_05.pdf">Portaria</a>
<a href="arquivos/nr-05-atualizada-2022.pdf">2022</a>
<a href="vigentes/NR05atualizada2023.pdf/view">2023</a>
"""


def test_escolhe_o_pdf_de_ano_mais_recente() -> None:
    link = selecionar_link_pdf(PAGINA, "https://www.gov.br/mte/nr-5", PADRAO_NR_05)

    assert link == "https://www.gov.br/mte/vigentes/NR05atualizada2023.pdf"


def test_sem_correspondencia_informa_pagina_e_padrao() -> None:
    with pytest.raises(ErroConversao, match=r"nr-5.*padrão"):
        selecionar_link_pdf(b"<p>vazia</p>", "https://www.gov.br/mte/nr-5", PADRAO_NR_05)
