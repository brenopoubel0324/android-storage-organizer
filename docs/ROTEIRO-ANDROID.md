# Roteiro Android: celular e tablet

Não é necessário computador, depuração ADB ou root para seguir o caminho principal deste kit.

## A. Caminho principal — Meus Arquivos + FilePipe

### 1. Preparar o kit no aparelho

1. Baixar e extrair o ZIP em `Download/kit-storage-share` pelo Meus Arquivos.
2. No celular, usar o modelo `modelos/filepipe-celular-MODELO.json`; no tablet, `modelos/filepipe-tablet-MODELO.json`.
3. Se necessário, transferir o ZIP ao tablet pelo Quick Share ou baixá-lo novamente. Isso transfere o kit, não sincroniza a biblioteca.

### 2. Levantar o acervo existente

No Meus Arquivos, conferir:

- Arquivos soltos de Download e Documents.
- Pastas de exportação dos scanners e outros apps que você usa.
- Local real das capturas de tela, frequentemente `Pictures/Screenshots` ou `DCIM/Screenshots`; conferir em Detalhes de uma captura.
- Pastas já organizadas por projeto ou curso, para preservá-las como unidades.

Registrar os caminhos em `dispositivos.csv` ou em uma nota local. Escolher dez arquivos reais de cada aparelho e medir o tempo atual para encontrá-los. O diretório deste kit é material de configuração e fica fora da migração do acervo.

### 3. Criar a biblioteca pelo Meus Arquivos

No armazenamento interno, criar `00_Biblioteca` e, dentro dela:

```text
00_Entrada
01_Documentos
02_Financeiro
03_Trabalho_e_Estudos
04_Referencias
05_Midia
```

Se já houver pastas com esses nomes, conservar o conteúdo. Se algum nome estiver ocupado por um arquivo em vez de pasta, resolver esse conflito individualmente antes de continuar.

### 4. Importar e ajustar pelo FilePipe

1. Exportar um backup atual do FilePipe do próprio aparelho, se já houver regras em uso.
2. Habilitar **All files access** do FilePipe nas configurações do Android.
3. Pelo FilePipe, escolher a opção de **importar/mesclar somente regras** e selecionar o modelo correspondente pelo seletor de arquivos Android.
4. Confirmar cinco regras novas desativadas. Conferir os destinos e selecionar as pastas de origem conforme `FILEPIPE.md`.
5. Manter Capturas com origens separadas das quatro regras gerais. Não incluir a biblioteca nem varrer subpastas.
6. Usar Preview, executar um lote pequeno e testar o desfazer pelo histórico.
7. Incorporar o acervo existente por lotes e preservar pastas já contextualizadas.
8. Depois do piloto, habilitar as regras e o agendamento a cada quatro horas.

O importador e o seletor de pastas são operações locais nos apps. O fato de os JSON terem sido produzidos por Codex/Claude não significa que já foram importados ou ativados.

### 5. Validar o uso cotidiano

- No tablet, abrir arquivos da biblioteca do celular pelo Storage Share.
- No celular, abrir arquivos da biblioteca do tablet pelo Storage Share.
- Conferir também a navegação local de cada biblioteca pelo Meus Arquivos.
- Usar os dez arquivos escolhidos antes da organização; meta de pelo menos oito encontrados em até 20 segundos por arquivo, em cada origem.
- Acompanhar as primeiras execuções do FilePipe e fazer os testes de `CHECKLIST.md`.

## B. Opcional — Termux para preparar o perfil local

Este caminho reduz o preenchimento de pastas e a criação manual da estrutura. O auxiliar não instala agentes, não abre acesso remoto e não controla interfaces de outros apps.

### 1. Preparar o Termux

Usar uma distribuição do [Termux indicada pelo projeto oficial](https://github.com/termux/termux-app#installation). Não é necessário instalar addons para executar este auxiliar Python.

No Termux, instalar Python e conceder acesso ao armazenamento compartilhado:

```sh
pkg install python
termux-setup-storage
```

Concluir a solicitação de armazenamento no Android. Se o Termux não conseguir ler a pasta compartilhada na sua versão do sistema, seguir o caminho A pelo Meus Arquivos e FilePipe.

### 2. Fazer o inventário local, sem alterações

Entre na pasta que contém `termux/` e `modelos/`. O ZIP pode criar uma pasta externa adicional; localize primeiro o script com `find ~/storage/shared/Download -type f -name preparar_android.py`. Se a pasta for diretamente `Download/kit-storage-share`, use:

```sh
cd ~/storage/downloads/kit-storage-share
python termux/preparar_android.py --aparelho celular
```

No tablet, substituir `celular` por `tablet`. A saída é um inventário JSON de metadados, sem ler o conteúdo de documentos e sem gravar arquivos. A análise é limitada a 1000 entradas por pasta e não percorre subpastas; o relatório indica quando houver truncamento ou erro de acesso. Exportações de outros apps e pastas contextualizadas ainda exigem o levantamento descrito no caminho A.

O relatório fica no Termux até você decidir salvá-lo ou compartilhá-lo nesta conversa. Não existe envio automático para Codex/Claude.

### 3. Criar as pastas e gerar o perfil desativado

```sh
python termux/preparar_android.py --aparelho celular --preparar
```

No tablet, usar `--aparelho tablet`. O auxiliar:

- Detecta a raiz compartilhada acessível pelo Termux.
- Identifica Download e Documents acessíveis como origens iniciais.
- Procura capturas em `Pictures/Screenshots`, `DCIM/Screenshots` e `Screenshots`. Se houver mais de uma pasta acessível, inclui todas na regra de Capturas; se nenhuma for encontrada, essa origem fica pendente.
- Cria somente as seis pastas da biblioteca que estiverem faltando.
- Gera o JSON e o inventário em `gerados/celular/` ou `gerados/tablet/`, dentro do kit.
- Mantém todas as regras desativadas, sem agendamento, sem preferências e sem histórico importados.
- Usa nomes de saída novos em execuções repetidas; não sobrescreve perfis anteriormente ajustados.

O caminho exato do perfil gerado aparece na saída como `generated_profile`. Escolher esse JSON na importação do FilePipe, no lugar do modelo vazio, e seguir a conferência de permissões, Preview e piloto. O auxiliar não move arquivos pessoais.

Se o armazenamento do aparelho usar outro caminho, existe a opção `--raiz CAMINHO_REAL`. Usar somente o caminho compartilhado observado, sem presumir a raiz do perfil principal. `--saida PASTA` muda o local dos JSON gerados apenas no modo `--preparar`.

## C. Codex/Claude: onde a execução acontece

- **App ou navegador:** o agente produz e revisa configurações; você executa as etapas locais e pode compartilhar o inventário para ajustes.
- **Agente já funcional dentro do Termux:** pode executar o auxiliar no ambiente Android ao qual tiver acesso e preparar os arquivos locais. Ainda precisa respeitar as permissões do Android e as operações locais do FilePipe/Storage Share.
- **Agente em nuvem:** esta sessão não tem ligação com o armazenamento dos aparelhos. Não há promessa de controle direto sem uma integração efetivamente estabelecida.

Não é necessário instalar Codex CLI ou Claude Code no Android para usar o caminho principal. A instalação e a compatibilidade desses agentes no Termux não fazem parte deste kit.
