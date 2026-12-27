# Android Storage Organizer

**Protótipo 0.1.0** · Kit de configuração para Android. O repositório contém modelos e um auxiliar opcional em Python. Não há APK próprio.

Auxiliar para organizar arquivos de celulares e tablets Android e encontrá-los pelo Samsung Storage Share. A execução é feita no próprio Android, com Meus Arquivos, FilePipe e, opcionalmente, Termux. Sem computador ou root como requisito.

O auxiliar levanta metadados, cria uma estrutura local e gera um perfil do FilePipe ainda desativado. A movimentação dos arquivos é feita depois pelo FilePipe, com prévia e histórico.

## Estrutura em cada aparelho

```text
00_Biblioteca/
├── 00_Entrada
├── 01_Documentos
├── 02_Financeiro
├── 03_Trabalho_e_Estudos
├── 04_Referencias
└── 05_Midia
```

As bibliotecas permanecem independentes. Storage Share permite acessar a origem; este projeto não implementa sincronização ou busca unificada.

## Começar no Android

1. No GitHub, selecione **Code → Download ZIP** e extraia o arquivo pelo Meus Arquivos.
2. Para usar apenas apps Android, seguir [o roteiro completo](docs/ROTEIRO-ANDROID.md).
3. Para criar as pastas e preparar o perfil automaticamente, instalar [Termux por uma fonte indicada pelo projeto oficial](https://github.com/termux/termux-app#installation) e executar:

```sh
pkg install python
termux-setup-storage
```

Concluir a permissão no Android. No Termux, entrar na pasta **extraída do kit**, que contém `termux/` e `modelos/`. Se o ZIP criar uma pasta externa adicional, navegar por ela também; o caminho pode ser localizado com:

```sh
find ~/storage/shared/Download -type f -name preparar_android.py
```

Dentro da pasta do kit, fazer o inventário local:

```sh
python termux/preparar_android.py --aparelho tablet
```

Para criar a biblioteca e gerar o perfil desativado:

```sh
python termux/preparar_android.py --aparelho tablet --preparar
```

No celular, trocar `tablet` por `celular`. O caminho do JSON aparece em `generated_profile`; os arquivos ficam em `gerados/<aparelho>/`. Importar esse JSON no FilePipe e usar Preview antes da primeira movimentação.

**Importação no FilePipe:** abrir Settings/Configurações, a seção de backup e a opção de importar/mesclar regras. Escolher o arquivo `filepipe-<aparelho>-LOCAL.json` gerado no próprio Android. Preservar histórico e preferências existentes. Os nomes de menus podem variar conforme a versão; [receita e parâmetros](docs/FILEPIPE.md).

O chat de Codex/Claude no app ou navegador não recebe acesso automático ao armazenamento Android. Ele pode preparar e revisar configurações; as operações locais exigem os apps ou um agente realmente executando no Android.

## Comportamento e limites

- Modo padrão: inventário de metadados, sem gravar ou ler o conteúdo de documentos pessoais.
- `--preparar`: cria pastas e JSON locais; não move nem apaga arquivos pessoais.
- Regras geradas: desativadas, sem agendamento, sem histórico ou preferências pessoais importados.
- Download e Documents acessíveis viram fontes iniciais; pastas de capturas são tratadas separadamente. Exportações de outros apps exigem conferência adicional.
- A análise não percorre subpastas e limita a listagem a 1000 entradas por pasta, indicando truncamento.
- Classificação por nome e extensão; documentos com nomes genéricos exigem revisão por assunto.
- Idade mínima de um dia desde a última alteração; ativar o intervalo de quatro horas só depois do piloto.
- Nomes repetidos serão preservados por sufixo. Nenhuma regra de exclusão automática.

Após importar, confira as origens e os destinos das cinco regras no FilePipe. Se alguma origem estiver vazia, selecione a pasta manualmente. Use arquivos de teste para validar a prévia, a movimentação e o desfazer antes de ativar qualquer agendamento. O fluxo completo com FilePipe e Storage Share ainda precisa de validação em aparelho.

## Desenvolvimento e pacote

Requer Python 3.10+ para os comandos de desenvolvimento; o auxiliar usa apenas a biblioteca padrão. Os testes usam diretórios temporários. O teste de expressões do FilePipe usa Java 11+ quando disponível; os demais testes não precisam de Java.

```sh
python -m unittest discover -s tests -v
python scripts/build_package.py
```

O ZIP é criado em `dist/kit-storage-share-android.zip`. O empacotador usa uma lista fixa de arquivos genéricos; inventários e perfis locais não entram na distribuição. O workflow de CI executa os testes e gera o pacote como artefato.

## Documentação e agentes

- [Roteiro Android](docs/ROTEIRO-ANDROID.md)
- [Configuração do FilePipe](docs/FILEPIPE.md)
- [Checklist de validação e desfazer](docs/CHECKLIST.md)
- [Continuidade com Codex/Claude](docs/PARA-CODEX-CLAUDE.md)
- [Instruções para agentes](AGENTS.md)

Inventários podem conter nomes e caminhos pessoais. Mantenha a pasta de saída, os perfis locais e os dados de dispositivos fora do Git e de compartilhamentos públicos.

Projeto independente: FilePipe, Samsung Storage Share e Termux são projetos de seus respectivos responsáveis. Não há uma licença de distribuição aberta definida neste repositório.
