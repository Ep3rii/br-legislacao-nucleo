import json
from collections.abc import Sequence

from br_legislacao_nucleo.organizacao.formatador_intervalos import formatar_intervalos
from br_legislacao_nucleo.organizacao.formatador_tabela import formatar_tabela
from br_legislacao_nucleo.organizacao.qualidade_norma import QualidadeNorma

_APRESENTACAO = """# Ficha de qualidade

Diz de onde veio cada texto, como foi lido e quanto foi conferido. Gerada pela coleta; não edite.

**Confiança** mede a fidelidade à fonte oficial, não se a norma está em vigor:

- **alta:** texto digital sem falha na numeração, ou OCR conferido por inteiro com a imagem;
- **media:** OCR conferido por amostra, ou texto digital com falha na numeração;
- **baixa:** OCR sem conferência, ou com falha na numeração.

"""
_COLUNAS = ("Norma", "Confiança", "Leitura", "Conferência", "Artigos", "Tabelas", "Notas", "Faltam")


def gerar_qualidade_markdown(qualidades: Sequence[QualidadeNorma]) -> str:
    linhas = [
        (
            f"{qualidade.ficha.titulo} ({qualidade.ficha.identificador})",
            qualidade.confianca or "-",
            qualidade.leitura,
            qualidade.conferencia if qualidade.confianca else "-",
            str(qualidade.artigos),
            str(qualidade.tabelas),
            str(qualidade.notas),
            formatar_intervalos(qualidade.lacunas),
        )
        for qualidade in qualidades
    ]
    return _APRESENTACAO + formatar_tabela(_COLUNAS, linhas)


def gerar_qualidade_json(qualidades: Sequence[QualidadeNorma]) -> str:
    registros = {
        qualidade.ficha.id: {
            "ente": qualidade.ficha.ente,
            "tema": qualidade.ficha.tema,
            "fonte": qualidade.ficha.url_oficial,
            "leitura": qualidade.leitura,
            "conferencia": qualidade.conferencia,
            "confianca": qualidade.confianca,
            "artigos": qualidade.artigos,
            "tabelas": qualidade.tabelas,
            "notas_da_transcricao": qualidade.notas,
            "artigos_ausentes": qualidade.lacunas,
            "artigos_ausentes_no_original": qualidade.ficha.artigos_ausentes_no_original,
        }
        for qualidade in qualidades
    }
    return json.dumps(registros, ensure_ascii=False, indent=2) + "\n"
