# Configuração do FilePipe

## Importação dos modelos

Os JSON de `modelos/` são bases pendentes de configuração. Os JSON opcionais de `gerados/`, produzidos no próprio Android pelo auxiliar Termux, já incluem a raiz e as origens acessíveis detectadas, mas continuam desativados e precisam de conferência no FilePipe.

- Todas as cinco regras estão desativadas.
- Não existe agendamento.
- Nos modelos, todas as listas de origem estão vazias. Nos perfis gerados localmente, origens não encontradas ou inacessíveis continuam pendentes.
- Os modelos propõem `/storage/emulated/0/00_Biblioteca`, a confirmar no Android. Os perfis gerados pelo Termux usam a raiz local detectada.
- `settings` é nulo e o histórico está vazio; não há preferências pessoais nem histórico de outro aparelho no modelo.

### Sequência

1. Criar a biblioteca pelo Meus Arquivos ou pelo auxiliar opcional e exportar o backup atual do FilePipe de cada Android para arquivos separados.
2. Ativar **All files access** nas configurações do FilePipe/Android. O acesso seletivo por pasta não permite selecionar diretamente Download.
3. Abrir a opção de **importar/mesclar somente regras** e escolher pelo seletor Android o JSON do aparelho, da pasta `modelos/` ou `gerados/`. Usar o modo que preserva histórico e preferências existentes, em vez de restaurar um backup completo.
4. Conferir que apareceram cinco regras com o prefixo `SS-Biblioteca-Celular-v1` ou `SS-Biblioteca-Tablet-v1`.
5. Em cada uma das primeiras quatro regras, selecionar ou conferir as mesmas pastas de entrada mapeadas no inventário; acrescentar exportações identificadas que ainda não estejam no perfil local. Não incluir a pasta de capturas entre elas.
6. Na quinta regra, selecionar exclusivamente a pasta real de capturas de tela.
7. Conferir todos os destinos e manter a opção de subpastas desativada.
8. Fazer Preview, executar o piloto e testar o desfazer, seguindo `CHECKLIST.md`.
9. Só após essa validação, configurar cada regra para executar **a cada quatro horas** e habilitá-la.

Os nomes prefixados reduzem colisões com regras pessoais existentes. A importação por mesclagem atualiza regras que tenham exatamente o mesmo nome; por isso, importar este modelo apenas na configuração inicial. Depois, utilizar os backups do próprio aparelho para manutenção. Não importar o histórico de um Android no outro.

Se a versão instalada não reconhecer a importação/mesclagem ou algum campo, manter o modelo sem execução e preencher as cinco regras pela receita abaixo na interface disponível. A compatibilidade em um APK instalado ainda não foi testada.

## Receita das regras

| Regra | Tipos | Filtro de nome | Exclusões adicionais | Destino |
|---|---|---|---|---|
| Financeiro | PDF e imagens I | Palavras K, modo RegEx | Nenhuma | `02_Financeiro` |
| Documentos | D | Sem filtro | F | `01_Documentos` |
| Mídia | M | Sem filtro | F | `05_Midia` |
| Outros | All files (`*`) | Sem filtro | E | `00_Entrada` |
| Capturas | Imagens I | Sem filtro | Nenhuma | `04_Referencias` |

As quatro primeiras usam as pastas de entrada mapeadas; Capturas usa outra origem, exclusiva. Toda regra inclui as exclusões comuns C.

- **D — documentos:** `pdf, doc, docx, xls, xlsx, ppt, pptx, odt, ods, odp, txt, rtf, csv, epub`
- **I — imagens:** `jpg, jpeg, png, webp, gif, heic, heif`
- **M — mídia:** `jpg, jpeg, png, webp, gif, heic, heif, mp4, mkv, mov, webm, avi, 3gp, mp3, m4a, aac, ogg, opus, wav, flac`

Todos os filtros de nome e exclusão usam o modo **RegEx**, que o FilePipe compara sem distinguir maiúsculas de minúsculas. Os JSON já contêm as expressões e as listas de extensões.

### K — palavras financeiras

```regex
(comprovante|boleto|fatura|recibo)
```

### F — arquivos financeiros excluídos das regras gerais

```regex
(?s)(comprovante|boleto|fatura|recibo).*\.(pdf|jpg|jpeg|png|webp|gif|heic|heif)\z
```

O padrão considera somente PDF e imagens: `boleto.mp3`, por exemplo, permanece na categoria Mídia. A expressão cobre nomes com quebras de linha e exige o fim real do nome após a extensão.

### E — extensões já tratadas, excluídas de Outros

```regex
\.(pdf|doc|docx|xls|xlsx|ppt|pptx|odt|ods|odp|txt|rtf|csv|epub|jpg|jpeg|png|webp|gif|heic|heif|mp4|mkv|mov|webm|avi|3gp|mp3|m4a|aac|ogg|opus|wav|flac)\z
```

### C — exclusões comuns, como expressões separadas

```regex
\A\.
```

```regex
\.(crdownload|part|partial|tmp|temp|download)\z
```

As barras acima são as expressões a inserir no app; os JSON escapam essas barras conforme o formato JSON. A âncora `\z` é do mecanismo de expressões regulares Java usado pelo FilePipe.

## Parâmetros comuns

- Operação: **Move**.
- Conflito: **Rename / RENAME_SUFFIX**; nunca sobrescrever.
- Idade mínima: **um dia**, calculada a partir da última modificação.
- Idade máxima e limites de tamanho: não definidos.
- Varrer subpastas: desativado.
- Recriar subpastas no destino: desativado para arquivos soltos.
- Agendamento após o piloto: a cada quatro horas.
- Notificações de execução: habilitar para conferir as primeiras rodadas.
- Exclusão automática: nenhuma regra de Delete neste kit.

A idade mínima e os filtros de temporários não detectam universalmente uma gravação em andamento. Uma fonte que mantenha arquivos incompletos com nomes definitivos fica fora da automação até que o fluxo de conclusão possa ser identificado. Arquivos recentes continuam na origem até ficarem elegíveis.

## Acervo existente e classificação por assunto

- Usar as mesmas regras, primeiro em lote pequeno e depois por origem, para os arquivos soltos já existentes.
- Pastas prontas de projetos/cursos vão como unidades para `03_Trabalho_e_Estudos`; outras pastas pessoais já contextualizadas podem ficar em `01_Documentos`, preservando sua organização.
- Registrar manualmente a origem e o destino de pastas realocadas fora do FilePipe.
- Arquivos importantes com nomes genéricos serão renomeados individualmente com palavras de busca, como `manual_maquina_lavar.pdf` ou `curso_ingles_aula_03.pdf`.
- O reconhecimento automático é por metadados de nome/extensão; um comprovante chamado `documento123.pdf` irá para Documentos até ser identificado manualmente.
- Conteúdo ainda guardado em apps deve ser exportado/salvo pelas funções desses apps antes de entrar na biblioteca.
