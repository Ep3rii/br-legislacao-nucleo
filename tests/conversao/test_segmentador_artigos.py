from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.segmentador_artigos import segmentar_artigos


def test_artigo_leva_hierarquia_e_dispositivos_filhos() -> None:
    blocos = classificar_paragrafos([
        "TÍTULO I",
        "Dos Princípios",
        "CAPÍTULO I",
        "Art. 1º A República tem como fundamentos:",
        "I - a soberania;",
        "TÍTULO II",
        "Dos Direitos",
        "Art. 5º Todos são iguais.",
    ])
    primeiro, segundo = segmentar_artigos("constituicao", blocos)

    assert primeiro.id == "constituicao#art-1"
    assert primeiro.hierarquia == ("TÍTULO I - Dos Princípios", "CAPÍTULO I")
    assert primeiro.texto.endswith("I - a soberania;")
    assert segundo.hierarquia == ("TÍTULO II - Dos Direitos",)


def test_numeracao_repetida_recebe_sufixo() -> None:
    blocos = classificar_paragrafos(["Art. 1º Corpo.", "Art. 1º Transitório."])

    assert [artigo.id for artigo in segmentar_artigos("cf", blocos)] == ["cf#art-1", "cf#art-1-2"]


def test_norma_sem_artigos_e_dividida_por_item_de_primeiro_nivel() -> None:
    blocos = classificar_paragrafos(["5.1 Objetivo", "5.1.1 Esta norma", "5.2 Campo"])

    assert [artigo.rotulo for artigo in segmentar_artigos("nr-05", blocos)] == ["5.1", "5.2"]


def test_ancora_ignora_ponto_de_milhar() -> None:
    (artigo,) = segmentar_artigos("cc", classificar_paragrafos(["Art. 1.240-A. Aquele que"]))

    assert artigo.id == "cc#art-1240-a"
