# Instruções para agentes

## Objetivo

Manter um kit de organização pessoal que funcione apenas em Android. Não introduzir um computador, root ou ADB como pré-requisito do caminho principal.

## Contratos

- Um shell em `/workspace` não comprova acesso ao celular ou tablet.
- O auxiliar padrão apenas inventaria metadados. `--preparar` cria pastas e perfis desativados; não deve mover, apagar nem sobrescrever arquivos pessoais.
- Os modelos devem manter `MOVE`, `RENAME_SUFFIX`, idade mínima de um dia, regras desativadas e sem agendamento. Não adicionar `DELETE`.
- Fontes gerais e fontes de capturas precisam permanecer separadas. Biblioteca e dados internos de apps não são origens da automação.
- Preservar pastas contextualizadas de projetos e cursos.
- As expressões do FilePipe usam Java/Kotlin RegEx, incluindo a âncora `\z`. Não trocar pela semântica de outro mecanismo sem verificar.
- Não versionar `gerados/`, inventários, perfis `*-LOCAL*.json`, registros pessoais de dispositivos, credenciais ou URLs privados de entrega.
- Não incluir informações ou conteúdo do armazenamento do usuário em testes; usar fixtures sintéticas e diretórios temporários.
- A preparação no Android e a importação/execução no FilePipe são etapas diferentes. Relatar apenas ações realmente observadas.

## Validação

Executar `python -m unittest discover -s tests -v` e `python scripts/build_package.py` antes de publicar alterações. Conferir os arquivos do ZIP e os arquivos preparados para commit. Testes devem verificar efeitos de filesystem, preservação do acervo e separação dos filtros, sem depender de um Android real.

A distribuição é definida por uma lista fixa no empacotador. Ao alterar a estrutura do repositório, manter válidos os caminhos do auxiliar para `modelos/` e os links da documentação.
