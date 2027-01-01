# Regras de extração

Estas regras organizam o que é publicado. Nenhuma impede a publicação: o que falta ou gera dúvida é registrado, para que se saiba o que conferir no original.

O repositório adota as regras com `organizar = true` em `catalogo/repositorio.toml`. A cada coleta, ou com `br-legislacao organizar`, a pasta `organizacao/` é refeita a partir dos textos publicados. Ela não deve ser editada à mão.

## 1. Ficha de qualidade

Toda norma tem uma linha em `organizacao/QUALIDADE.md` e um registro em `organizacao/qualidade.json`, com:

- **origem:** o endereço oficial;
- **leitura:** texto digital, OCR de documento digitalizado ou só link;
- **conferência:** `automatica`, `amostra` (só as divergências entre leitores foram vistas na imagem) ou `integral` (tudo foi comparado com a imagem);
- **medidas:** artigos, tabelas, notas da transcrição e artigos que faltam na sequência;
- **confiança:** `alta`, `media` ou `baixa`, calculada assim:

| Leitura | Conferência | Sem lacuna | Com lacuna |
|---|---|---|---|
| Texto digital | qualquer | alta | media |
| OCR | integral | alta | baixa |
| OCR | por amostra | media | baixa |
| OCR | automática | baixa | baixa |

Confiança é fidelidade à fonte. Ela não diz se a norma está em vigor; para isso, veja `versao_texto` e as ligações.

Uma lacuna que já existe na publicação oficial é declarada na ficha, em `artigos_ausentes_no_original`, e deixa de contar. Artigos revogados em bloco, como "Arts. 757 a 777. (Revogados...)", também não são lacuna.

## 2. Pendências

`organizacao/PENDENCIAS.md` reúne, por norma:

- o que a ficha declara em `pendencias`, como um anexo que ficou de fora;
- o que a coleta encontra: lacunas, notas da transcrição e normas só com link;
- as normas que o acervo altera, revoga ou regulamenta e que ainda não estão nele.

## 3. Ligações entre as normas

`organizacao/ligacoes.jsonl` tem uma linha por artigo de origem, relação e norma de destino. `LIGACOES.md` traz o resumo.

| Campo | Conteúdo |
|---|---|
| `origem_id`, `origem_trecho`, `origem_rotulo` | Norma e artigo em que a ligação aparece; `origem_trecho` é o `id` do JSONL |
| `relacao` | `altera`, `revoga`, `regulamenta`, `alterada_por`, `revogada_por` ou `cita` |
| `destino`, `destino_id` | Norma citada; `destino_id` é nulo quando ela não está no acervo |
| `dispositivos` | Artigos atingidos, quando a relação é `altera` ou `revoga` |
| `frase` | Trecho que justifica a ligação, para conferência |

A leitura é automática, pelo verbo mais próximo de cada citação. Na dúvida, a relação é `cita`.

## 4. Estrutura padrão

- **Pastas:** com o campo `ente` na ficha, o texto fica em `textos/markdown/<ente>/<tema>/<id>.md` e o JSONL no caminho equivalente. Os ids dos trechos não mudam com a pasta.
- **Nomes:** `<ente>-<especie>-<numero>-<ano>`, sem ponto e sem acento, como `sao-luis-lei-4615-2006`. Ids antigos são mantidos, para não quebrar referências.
- **Ordem do arquivo:** cabeçalho YAML, título, avisos, preâmbulo, artigos, assinaturas, anexos e tabelas.
- **Temas:** os mesmos para todos os entes: `constituicao`, `organizacao`, `servidores`, `administrativo`, `tributario` e `urbanismo`.

## 5. Escrita original e consolidação

- O texto publicado pelo órgão é mantido como está, com os erros dele. O possível erro vai em uma linha `[nota da transcrição: ...]`.
- O texto com alterações incorporadas é outro arquivo, feito por um roteiro em `consolidacoes/<id>.toml`. O original continua publicado.
- Cada dispositivo mudado termina com a lei de origem, como `(Redação dada pela Lei nº 6.406/2018)`. Observações vão em `[nota da consolidação: ...]`.

O rótulo do artigo é a exceção: um erro de digitação da fonte, como "Art. l97" (letra L no lugar do 1) ou "Art 1.636" (sem o ponto), é corrigido para que o artigo não se perca dentro do anterior.

Quando a norma está suspensa, revogada em parte ou alterada por outra do acervo, a ficha declara isso em `aviso_vigencia`, que aparece no início do texto, em cada linha do JSONL e no índice.

## 6. Dados pessoais

CPF, endereço particular e dados de saúde não são publicados, mesmo quando estão no documento oficial.
