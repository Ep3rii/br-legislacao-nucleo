# br-legislacao-nucleo

Biblioteca comum aos repositórios de legislação brasileira listados abaixo. Ela lê um catálogo de normas, baixa cada texto na fonte oficial e o converte para formatos que IAs leem bem.

## O que ela gera

Para cada norma do catálogo:

- `textos/markdown/<id>.md`: texto completo, com metadados no cabeçalho YAML, divisões como títulos e um título por artigo.
- `textos/jsonl/<id>.jsonl`: um trecho citável por linha (artigo, item, súmula ou texto de anexo), para busca semântica e RAG. Os campos estão [descritos abaixo](#campos-do-jsonl).

Para o repositório inteiro:

- `llms.txt`: índice no padrão [llmstxt.org](https://llmstxt.org).
- `relatorio-coleta.json`: o que foi verificado e o que falhou, com o motivo.
- `organizacao/`: ficha de qualidade, pendências e ligações entre as normas, nos repositórios que adotam as [regras de extração](REGRAS_EXTRACAO.md).

### Campos do JSONL

| Campo | Conteúdo |
|---|---|
| `id` | Identificador único, como `lgpd#art-7`, `nr-12#anexo-i-item-1-1` ou `constituicao-maranhao#adct-art-1` |
| `unidade` | Identificador comum às partes de um mesmo artigo ou item |
| `tipo` | `artigo` (inclui súmulas), `item`, `tabela` (tabela numerada, como "Tabela II-A") ou `trecho` (preâmbulo, notas e anexos) |
| `hierarquia` | Livro, título, capítulo e seção em que o trecho está |
| `texto` | Até 6.000 caracteres |
| `parte`, `total_partes` | Posição do trecho, quando o artigo foi dividido |
| `contexto` | Início do artigo, ou título e cabeçalho da tabela, repetido a partir da segunda parte |
| `revogado` | `true` quando todo o artigo ou item está revogado, ou a súmula foi cancelada |
| `versao_texto`, `fonte` | Situação do texto e endereço oficial |
| `ente` | Estado ou município, quando a ficha informa |
| `aviso_vigencia` | Situação da norma a conferir antes de usar, como uma suspensão judicial; ausente nas demais |
| `lido_por_ocr` | `true` nos textos lidos de documento digitalizado; ausente nos demais |

O sufixo `-rep2` indica um rótulo que a própria fonte repete.

## Como decide o que publicar

- **Redação vigente.** Para leis federais, usa a compilação dos dados abertos do Senado ou o texto articulado do [normas.leg.br](https://normas.leg.br). O campo `versao_texto` diz se o texto é `compilada`, `original` ou `publicada_pelo_orgao`, e o texto original leva um aviso no início. Trechos riscados são omitidos, tanto em HTML quanto em PDF. No PDF, onde a nota "(Revogado...)" vem depois do risco, uma marca como `[redação revogada omitida: Art. 27]` ocupa o lugar do trecho.
- **Norma certa.** Cada ficha declara um trecho que precisa aparecer no início do texto, como `10.406` no Código Civil. Sem ele, nada é gravado.
- **Nada se perde.** A coleta falha se algum parágrafo do Markdown, fora os títulos de divisão, não estiver no JSONL.
- **Só mudança real.** O arquivo só é regravado quando o conteúdo muda. Assim o histórico do Git mostra as alterações da norma.
- **Respeito ao órgão.** O coletor se identifica, obedece ao `robots.txt` e não contorna bloqueios. Por isso o Planalto, que recusa programas, não é fonte de coleta.

## Uso

```bash
pip install "br-legislacao-nucleo @ git+https://github.com/Ep3rii/br-legislacao-nucleo@main"
br-legislacao validar --raiz .   # confere o catálogo, sem rede
br-legislacao coletar --raiz .   # baixa e converte
br-legislacao organizar --raiz . # refaz a pasta organizacao/, sem rede
```

Ficha mínima, em `catalogo/*.toml`:

```toml
[[norma]]
id = "codigo-civil"
titulo = "Código Civil"
especie = "lei"
identificador = "Lei nº 10.406/2002"
tema = "civil"
url_oficial = "https://legis.senado.leg.br/dadosabertos/legislacao/lei/10406/2002.json"
trecho_identificador = "10.406"
formato = "dados_abertos_senado"
```

Campos opcionais:

| Campo | Uso |
|---|---|
| `formato` | `html` (padrão), `pdf`, `pagina_com_pdf`, `dados_abertos_senado`, `articulado_normas_leg`, `transcricao` ([documentos digitalizados](#documentos-digitalizados)), `consolidacao` ([leis alteradas](#leis-alteradas)) ou `somente_link`, que só entra no índice |
| `padrao_arquivo_pdf` | Expressão regular que identifica o PDF certo em `pagina_com_pdf` |
| `seletor_css` | Parte da página que contém a norma |
| `versao_texto` | `compilada` ou `original`, quando a fonte não informa |
| `inicio_do_corpo` | Linha em que começa a norma, quando ela vem depois do ato que a aprovou (CLT) |
| `paginas` | Intervalo do PDF que contém a norma, como `2-37` |
| `paginas_com_tabelas` | Intervalo de páginas com quadros de bordas desenhadas, contado dentro de `paginas`, como `6-6`; cada quadro sai em linhas `\| a \| b \|` |
| `recorte_inicio`, `recorte_fim` | Primeira linha da norma e primeira linha do ato seguinte, em edição de Diário Oficial |
| `ente` | Estado ou município, como `sao-luis`; separa os textos em pastas por ente e tema |
| `conferencia` | `automatica` (padrão), `amostra` ou `integral`: quanto da transcrição foi comparado com a imagem |
| `aviso_vigencia` | Situação que o leitor precisa saber antes de usar a norma, como uma suspensão judicial; aparece no início do texto, em cada linha do JSONL e no índice |
| `pendencias` | Lista do que falta na norma, como um anexo não transcrito; com algum item, ela conta como pendente |
| `observacoes` | Lista de cuidados de leitura em que não há nada a fazer, como um erro da publicação oficial |
| `artigos_ausentes_no_original` | Lista de artigos que a própria publicação oficial pula |
| `trecho_ignorado` | Texto de navegação a remover, como "VEJA MAIS" |

### Normas salvas pelo navegador

Alguns órgãos publicam a norma, mas não aceitam programas. Nesse caso, uma pessoa baixa o arquivo no navegador e o salva como `<id da norma>.pdf` ou `<id da norma>.html`:

```bash
br-legislacao coletar --raiz . --entrada PASTA --exigir-todas
```

O coletor usa o arquivo salvo no lugar da rede e mantém `url_oficial` como fonte. Com `--exigir-todas`, o comando devolve erro se qualquer norma falhar. No Windows, [ferramentas/atualizar.ps1](ferramentas/atualizar.ps1) coleta, confere e envia todos os repositórios.

### Nomes e normas a incluir

`catalogo/repositorio.toml` aceita dois blocos opcionais, usados em `organizacao/PENDENCIAS.md` e nos gráficos de barras:

```toml
[nomes]
sao-luis = "Município de São Luís"

[[a_incluir]]
norma = "Lei nº 7.113/2023"
ente = "sao-luis"
tema = "servidores"
motivo = "Mudou a tabela de vencimentos do magistério."
```

`nomes` diz como escrever os entes e temas. Cada `a_incluir` é uma norma que ainda não está no acervo e conta como pendente.

### Documentos digitalizados

Quando o órgão só publica a imagem da norma, o texto lido por OCR e conferido fica em `transcricoes/<id>.txt`, com um parágrafo por linha, e a ficha usa `formato = "transcricao"`. A fonte continua a ser `url_oficial`. O texto sai com um aviso de leitura por OCR e o link do original. A escrita do original é mantida, com os erros dela; quem transcreve aponta o possível erro em uma linha `[nota da transcrição: ...]`. Tabelas entram com uma linha de título, como `TABELA II-A - TAXAS`, e as linhas entre barras verticais. Antes de salvar a transcrição, remova dados pessoais, como o CPF que aparece em assinaturas digitais.

### Leis alteradas

Quando o órgão não publica o texto atualizado, o roteiro `consolidacoes/<id>.toml` aplica as alterações sobre uma transcrição, e a ficha usa `formato = "consolidacao"`:

```toml
base = "sao-luis-lei-6289-2017"

[[alteracao]]
lei = "Lei nº 6.940/2021"
artigo = "342"
acao = "revogar"
dispositivo = ["II", "c)"]
```

As ações são `substituir` (só o dispositivo), `substituir_bloco` (com o que está dentro dele), `acrescentar` (depois do dispositivo indicado), `revogar` e `anotar`. Sem `dispositivo`, a ação vale para o caput ou, em `substituir_bloco`, `acrescentar` e `revogar`, para o artigo inteiro. Para trocar uma tabela, deixe `artigo` vazio e use `dispositivo = ["TABELA 2"]`. Em `revogar`, `texto` é opcional e mantém o nome do que foi revogado. Um dispositivo que não existe no texto interrompe a coleta da norma.

## Repositórios que usam o núcleo

| Repositório | Tema |
|---|---|
| [br-leis-federais-codigos](https://github.com/Ep3rii/br-leis-federais-codigos) | Constituição, códigos e leis federais |
| [br-tributos-e-regimes-fiscais](https://github.com/Ep3rii/br-tributos-e-regimes-fiscais) | Tributos e regimes fiscais |
| [br-diario-oficial-atos](https://github.com/Ep3rii/br-diario-oficial-atos) | Índice diário do Diário Oficial da União |
| [br-negocios-trabalho-regulatorio](https://github.com/Ep3rii/br-negocios-trabalho-regulatorio) | Trabalho, empresas, eleições e agências |
| [br-leis-estaduais-municipais](https://github.com/Ep3rii/br-leis-estaduais-municipais) | Maranhão e São Luís |
| [br-jurisprudencia-tribunais](https://github.com/Ep3rii/br-jurisprudencia-tribunais) | Súmulas dos tribunais superiores |

## Desenvolvimento

```bash
pip install -e ".[dev]"
ruff format --check . && ruff check . && mypy && pytest
```

O código segue [CLEAN_CODE.md](CLEAN_CODE.md). O ruff, o mypy e `tests/test_politica_codigo.py` cobram as regras que podem ser verificadas automaticamente.

## Limites

A conversão é automática e pode conter erros. Em caso de divergência, vale a publicação oficial, indicada no campo `fonte` de cada arquivo.

## Licença

Código sob a licença [MIT](LICENSE). Textos de leis, regulamentos e decisões judiciais não são protegidos por direito autoral (Lei nº 9.610/1998, art. 8º, IV).
