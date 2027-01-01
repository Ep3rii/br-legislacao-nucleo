from br_legislacao_nucleo.conversao.artigo_norma import ArtigoNorma
from br_legislacao_nucleo.conversao.classificador_blocos import classificar_paragrafos
from br_legislacao_nucleo.conversao.segmentador_norma import SegmentadorNorma


def segmentar(
    id_norma: str, paragrafos: list[str], inicio_do_corpo: str | None = None
) -> list[ArtigoNorma]:
    return SegmentadorNorma(id_norma, inicio_do_corpo).segmentar(classificar_paragrafos(paragrafos))


def test_artigo_leva_hierarquia_e_dispositivos_filhos() -> None:
    primeiro, segundo = segmentar(
        "constituicao",
        [
            *("TÍTULO I", "Dos Princípios", "CAPÍTULO I"),
            *("Art. 1º A República tem como fundamentos:", "I - a soberania;"),
            *("TÍTULO II", "Dos Direitos", "Art. 5º Todos são iguais."),
        ],
    )

    assert primeiro.id == "constituicao#art-1"
    assert primeiro.tipo == "artigo"
    assert primeiro.hierarquia == ("TÍTULO I - Dos Princípios", "CAPÍTULO I")
    assert primeiro.texto.endswith("I - a soberania;")
    assert segundo.hierarquia == ("TÍTULO II - Dos Direitos",)


def test_texto_antes_do_primeiro_artigo_e_de_anexo_nao_se_perde() -> None:
    artigos = segmentar("lei", ["LEI Nº 1", "Art. 1º Texto.", "ANEXO I", "a) capacete;"])

    assert [(artigo.id, artigo.tipo, artigo.texto) for artigo in artigos] == [
        ("lei#preambulo", "trecho", "LEI Nº 1"),
        ("lei#art-1", "artigo", "Art. 1º Texto."),
        ("lei#anexo-i", "trecho", "a) capacete;"),
    ]


def test_numeracao_reiniciada_em_anexo_leva_o_nome_do_anexo() -> None:
    artigos = segmentar(
        "nr-12",
        [
            *("1.1 Objetivo", "ANEXO I da NR-12", "1.1 Requisitos"),
            *("ANEXO Nº 2", "1.1 Limites", "ANEXO IA", "1.1 Valores"),
        ],
    )

    assert [artigo.id for artigo in artigos] == [
        "nr-12#item-1-1",
        "nr-12#anexo-i-item-1-1",
        "nr-12#anexo-2-item-1-1",
        "nr-12#anexo-ia-item-1-1",
    ]


def test_disposicoes_transitorias_tem_identificador_proprio() -> None:
    adct = "ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS"

    assert [artigo.id for artigo in segmentar("cf", ["Art. 1º A.", adct, "Art. 1º B."])] == [
        "cf#art-1",
        "cf#adct-art-1",
    ]


def test_ato_de_aprovacao_nao_toma_o_identificador_da_norma_aprovada() -> None:
    paragrafos = ["Art. 1º Fica aprovada a CLT.", "CONSOLIDAÇÃO", "Art. 1º Esta Consolidação."]

    artigos = segmentar("clt", paragrafos, inicio_do_corpo="CONSOLIDAÇÃO")

    assert [artigo.id for artigo in artigos] == [
        "clt#ato-de-aprovacao-art-1",
        "clt#preambulo",
        "clt#art-1",
    ]


def test_ancora_ignora_ponto_de_milhar() -> None:
    assert segmentar("cc", ["Art. 1.240-A. Aquele que"])[0].id == "cc#art-1240-a"


def test_rotulo_repetido_no_mesmo_escopo_recebe_sufixo() -> None:
    artigos = segmentar("lei", ["Art. 73-A. (Vide Lei nº 1)", "Art. 73-A. Texto."])

    assert [artigo.id for artigo in artigos] == ["lei#art-73-a", "lei#art-73-a-rep2"]


def test_trecho_longo_e_dividido_e_mantem_o_caput_como_contexto() -> None:
    incisos = [f"I - {'palavra ' * 300}fim;" for _ in range(6)]

    artigos = segmentar("lei", ["Art. 7º São direitos:", *incisos])

    assert len(artigos) > 1
    assert all(len(artigo.texto) <= 6000 for artigo in artigos)
    assert {artigo.unidade for artigo in artigos} == {"lei#art-7"}
    assert [artigo.id for artigo in artigos][:2] == ["lei#art-7-parte-1", "lei#art-7-parte-2"]
    assert artigos[0].contexto is None
    assert artigos[1].contexto == "Art. 7º São direitos:"


def test_paragrafo_unico_gigante_tambem_e_dividido() -> None:
    artigos = segmentar("lei", ["Art. 1º " + "Frase de teste. " * 1000])

    assert all(len(artigo.texto) <= 6000 for artigo in artigos)


def test_marca_como_revogado_so_o_trecho_inteiramente_revogado() -> None:
    artigos = segmentar(
        "lei",
        [
            *("Art. 1º (Revogado pela Lei nº 2)", "Art. 2º Vale.", "§ 1º (Revogado)"),
            *("Art. 3º (Revogado)", "I - (Revogado)", "a) (Revogada pela Lei nº 9)"),
            "Art. 4º Revogam-se as disposições em contrário.",
        ],
    )

    assert [artigo.revogado for artigo in artigos] == [True, False, True, False]


def test_texto_de_divisao_e_identificado_pelo_caminho_completo() -> None:
    artigos = segmentar(
        "clt",
        [
            *("TÍTULO I", "CAPÍTULO I", "(Vide Lei nº 1)", "Art. 1º A."),
            *("TÍTULO II", "CAPÍTULO I", "(Vide Lei nº 2)"),
        ],
    )

    assert [artigo.id for artigo in artigos] == [
        "clt#titulo-i-capitulo-i",
        "clt#art-1",
        "clt#titulo-ii-capitulo-i",
    ]


def test_faixa_de_artigos_revogados_e_marcada() -> None:
    (artigo,) = segmentar("clt", ["Arts. 254 a 284. (Revogados pela Lei nº 8.630)"])

    assert artigo.revogado


def test_divisao_dentro_de_anexo_nao_repete_o_nome_do_anexo() -> None:
    artigos = segmentar("lei", ["ANEXO I", "CAPÍTULO I", "Texto do capítulo."])

    assert [artigo.id for artigo in artigos] == ["lei#anexo-i-capitulo-i"]


def test_sumula_cancelada_e_marcada_como_revogada() -> None:
    cancelada = ["SÚMULA 469", "Aplica-se o CDC. SÚMULA CANCELADA: a Segunda Seção determinou"]
    vigente = ["SÚMULA 470", "O Ministério Público tem legitimidade."]

    assert [artigo.revogado for artigo in segmentar("stj", [*cancelada, *vigente])] == [True, False]


def test_artigo_com_texto_riscado_no_pdf_e_marcado_como_revogado() -> None:
    linha = "Art. 5º [redação revogada omitida] (Revogado pela Lei nº 9/2020)."
    blocos = classificar_paragrafos([linha, "I - [redação revogada omitida]"])

    assert [artigo.revogado for artigo in SegmentadorNorma("lei").segmentar(blocos)] == [True]


def test_divisao_vigente_nao_e_revogada_por_conter_artigo_omitido() -> None:
    blocos = classificar_paragrafos(["CAPÍTULO IV", "[redação revogada omitida: Art. 93]"])

    assert not any(artigo.revogado for artigo in SegmentadorNorma("lei").segmentar(blocos))


def test_tabela_numerada_e_uma_unidade_citavel_com_suas_linhas_e_notas() -> None:
    artigos = segmentar(
        "lei",
        [
            *("Art. 1º Texto.", "ANEXO ÚNICO", "1.01 - Serviço.", "TABELA I - IPTU"),
            *("| Item | R$ |", "| 1 | 0,5 |", "[nota da transcrição: conferir]"),
            *("TABELA II-A - TAXAS", "| Item | R$ |", "| 1 | 180,00 |"),
        ],
    )

    assert [(artigo.id, artigo.tipo, artigo.rotulo) for artigo in artigos[-2:]] == [
        ("lei#anexo-unico-tabela-i", "tabela", "Tabela I"),
        ("lei#anexo-unico-tabela-ii-a", "tabela", "Tabela II-A"),
    ]
    assert artigos[-2].texto.endswith("[nota da transcrição: conferir]")


def test_partes_de_tabela_longa_repetem_titulo_e_cabecalho_no_contexto() -> None:
    linhas = [f"| {numero} | {'x' * 50} |" for numero in range(200)]
    artigos = segmentar("lei", ["TABELA I - IPTU", "| Item | R$ |", *linhas])

    assert len(artigos) > 1
    assert artigos[1].contexto == "TABELA I - IPTU\n| Item | R$ |"


def test_remissao_a_tabela_nao_abre_unidade() -> None:
    artigos = segmentar("lei", ["Art. 1º Aplica-se:", "TABELA I da lei anterior."])

    assert [artigo.tipo for artigo in artigos] == ["artigo"]
