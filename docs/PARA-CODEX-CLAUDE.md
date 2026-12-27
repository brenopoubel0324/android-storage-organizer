# Contexto para continuar com Codex ou Claude

## Objetivo e escopo

Organizar arquivos no próprio Android para acesso pelo Storage Share. Cada aparelho mantém uma biblioteca separada. O fluxo principal usa Meus Arquivos e FilePipe. O Termux é opcional.

## Antes de alegar execução no aparelho

Determinar se o agente dispõe de um shell realmente local ao Android, como um ambiente Termux já funcional. Um shell de nuvem em `/workspace` e o uso do chat pelo celular não concedem acesso ao armazenamento Android. Não tratar arquivos deste kit como já importados no FilePipe.

## Materiais e execução

1. Ler `README.md` e `docs/ROTEIRO-ANDROID.md`.
2. Se houver shell local autorizado, localizar o kit extraído e executar primeiro:

```sh
python termux/preparar_android.py --aparelho celular
```

Para o tablet, trocar o identificador. O modo padrão somente lista metadados locais. Conferir raiz, fontes, capturas, fontes inacessíveis e inventário truncado. Ele não cobre automaticamente todas as exportações de apps ou subpastas.

3. Para preparar a estrutura e o perfil desativado no mesmo Android:

```sh
python termux/preparar_android.py --aparelho celular --preparar
```

4. Se o agente só existir no app/navegador, usar o caminho principal de Meus Arquivos + FilePipe. Ajustar os modelos com o inventário que o usuário compartilhar, sem presumir controle remoto.
5. Seguir `docs/FILEPIPE.md` para importar apenas regras, conferir permissões, Preview e piloto.
6. Executar a migração inicial e o aceite conforme `docs/CHECKLIST.md`, registrando o que ocorreu de fato.

## Contratos de organização

- Primeiras quatro regras: mesmas fontes de arquivos soltos; capturas somente na quinta.
- Nenhuma origem será a própria biblioteca, uma pasta de dados internos de app ou uma fonte sobreposta.
- Movimento com sufixo para conflitos; nada de sobrescrever ou excluir automaticamente.
- Projetos/cursos existentes preservados como pastas.
- Idade mínima de um dia; agendamento de quatro horas somente após o piloto.
- Filtros usam RegEx Java; os JSON contêm `\z`, que não pode ser alterado para uma sintaxe de outro mecanismo ao salvar o perfil do FilePipe.
- Backup de regras não é backup de arquivos pessoais.
- Perfis locais gerados continuam desativados e não contêm histórico nem preferências pessoais.

## Estado inicial deste pacote

Os testes usam arquivos sintéticos. Verifique importação, prévia, desfazer e Storage Share no aparelho antes de considerar o fluxo validado.
