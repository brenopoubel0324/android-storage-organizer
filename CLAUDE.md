# Claude

Leia [AGENTS.md](AGENTS.md) antes de alterar o projeto. Ele contém os contratos comuns para Codex e Claude.

O objetivo é um fluxo apenas em Android, com arquivos genéricos no Git e dados locais dos aparelhos fora do repositório. Para retomar o uso no aparelho, leia [o roteiro de continuidade](docs/PARA-CODEX-CLAUDE.md).

Validação local:

```sh
python -m unittest discover -s tests -v
python scripts/build_package.py
```
