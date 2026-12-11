# Fluxo Git e governanca de PRs

Este documento e a referencia tecnica da governanca publica do LegislaGD.

## Canais permanentes

```text
forks e branches de trabalho
            |
            v
       community --homologacao--> integration --publicacao--> main
                                          beta                 estavel
```

- `community` recebe contribuicoes publicas, inclusive de forks.
- `integration` recebe somente `community` do repositorio oficial e e o canal
  beta e a origem do CI/CD da VPS de homologacao do Sertao Digital.
- `main` recebe somente `integration` do repositorio oficial, permanece branch
  padrao e representa a distribuicao estavel.
- `dev` e `hml` permanecem disponiveis para compatibilidade com o trabalho
  interno legado, no fluxo `feature|fix|bugfix|chore|docs -> dev -> hml`.

Nenhuma branch permanente deve ser apagada, recriada como pratica operacional,
receber force push ou alteracao direta fora de Pull Request.

Este fluxo governa somente o repositorio LegislaGD. O seletor
`LEGISLAGD_COMPONENT_BRANCH` controla branches dos repositorios independentes
dos modulos; os nomes nao sao automaticamente equivalentes. Nenhum dos forks
configurados possui atualmente `community` ou `integration`; use referencias
que existam em cada fork e nao interprete `hml` como alias de `integration`.
Consulte `../implantacao/desenvolvimento-local.md` para o estado dos seletores
locais.

## Entrada, aprovacao e rastreabilidade

| Destino | Entrada permitida | Aprovacao minima | Evidencia no corpo do PR |
| --- | --- | --- | --- |
| `community` | qualquer branch ou fork | 1 revisor habilitado | uma ou mais issues reais do LegislaGD em `Issues: #N` |
| `integration` | `community` oficial; autor Guardiao | 1 Guardiao alem do autor | uma issue real em `Publicação: #N`, com homologacao |
| `main` | `integration` oficial; autor Guardiao | 2 Guardioes alem do autor | a mesma issue de publicacao, revisao oficial e tag SemVer quando aplicavel |

O check confirma que referencias sao issues, e nao PRs. Na promocao para
`main`, ele tambem confirma que a mesma issue identificou uma promocao
`community -> integration` ja incorporada ao head atual de `integration`.

O deploy beta na VPS deve partir do commit incorporado em `integration`.
Registre o SHA implantado, o link da execucao de CI/CD e o resultado dos testes
de homologacao na issue de publicacao antes da revisao para `main`.

## Politica de build e imagens

O espaco do registry nao pode ser condicao para aceitar contribuicoes. Portanto:

- PRs para `community` nao publicam imagens e nao dependem de um build de imagem
  para serem mesclados; os checks de codigo, seguranca e governanca continuam
  obrigatorios.
- O build e a publicacao da imagem beta ocorrem depois do merge em
  `integration`. Falhas devem gerar evidencia e permitir nova tentativa, sem
  desfazer ou bloquear o merge. Enquanto nao houver imagem validada, nao ha
  deploy beta nem promocao para `main`.
- A promocao para `main` reutiliza o digest imutavel validado em `integration`,
  sem reconstruir a imagem. A evidencia da homologacao deve identificar esse
  digest.
- A limpeza remove imagens temporarias e versoes antigas sem uso, mas preserva
  as imagens correntes de `integration` e `main` e as releases necessarias para
  rollback.

As permissoes de publicacao devem ser minimas e nao podem ser disponibilizadas
a workflows executados por PRs de forks. A falha de build nao deve ser convertida
em sucesso de check: a publicacao continua visivelmente falha, mas nao e um
requisito de merge em `community` ou `integration`.

Os workflows raiz atuais nao publicam imagens. Antes de alterar a automacao, e
necessario localizar o pipeline que hoje cria ou publica as imagens e alinhar
seus gatilhos, permissoes e checks obrigatorios a esta politica.

## Check seguro para forks

`Validate Branch Flow` usa `pull_request_target` porque o token somente leitura
precisa consultar issues do repositorio base. O workflow:

- faz checkout explicito de `pull_request.base.sha`;
- define `persist-credentials: false`;
- nunca faz checkout do head ou do merge commit do PR;
- executa apenas o validador existente na branch de destino;
- solicita somente leitura de conteudo, issues e PRs;
- revalida eventos `edited` e `synchronize`, evitando que descricao ou commits
  mudem depois de uma verificacao bem-sucedida.

A consulta ao time de Guardioes ocorre em etapa separada, apenas para
`integration` e `main`, usando `LEGISLAGD_TEAM_READ_TOKEN` com privilegio minimo
de leitura da organizacao. Codigo contribuido nunca recebe nem executa com esse
segredo.

## Protecoes e transicao

Os Rulesets devem bloquear exclusao e non-fast-forward, exigir PR, invalidar
aprovacoes obsoletas, resolver conversas e permitir apenas squash. Nao deve
haver bypass permanente.

O check so deve se tornar obrigatorio depois de executar com sucesso em testes
reais de fork, entrada e promocoes. A meta final e:

- `community`: 1 aprovacao;
- `integration`: 1 aprovacao de Guardiao alem do autor;
- `main`: 2 aprovacoes de Guardioes alem do autor;
- CODEOWNERS apontando para
  `@sertaodigitalorg/guardioes-digitais-do-legislagd`, somente depois de o time
  existir, ter tres integrantes ativos e acesso `Write`.

Qualquer excecao deve ser temporaria, auditavel e documentada. `hml -> main`,
`dev -> main` e promocoes originadas de forks sao rejeitadas.

## Federacao municipal

Uma Camara Municipal pode operar um fork ou repositorio independente e manter
o LegislaGD oficial como `upstream`. Contribuicoes retornam por PR para
`community`; calendarios, CI/CD e dados operacionais permanecem locais. Tags
SemVer oficiais saem de `main` e nao impedem versoes municipais identificadas.
