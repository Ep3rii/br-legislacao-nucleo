# Instruções para o Claude

- Núcleo compartilhado pelos repositórios de legislação. Leia [README.md](README.md) antes de alterar o formato de saída: seis repositórios dependem dele.
- Todo código novo ou alterado segue [CLEAN_CODE.md](CLEAN_CODE.md), com TDD: teste falhando primeiro.
- Antes de enviar: `ruff format --check . && ruff check . && mypy && pytest`.
- Testes não acessam a rede. Reproduza a página do órgão com o menor HTML que mostra o problema.
