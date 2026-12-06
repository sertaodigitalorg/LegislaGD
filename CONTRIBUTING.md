# Contribuindo

Obrigado por contribuir com o LegislaGD.

## Regras

- Preserve licencas, autores e creditos dos projetos originais.
- Nao envie segredos, tokens, senhas, certificados ou bases reais.
- Documente mudancas de arquitetura em ADRs quando afetarem mais de um componente.
- Em componentes derivados de terceiros, avalie se a melhoria deve voltar ao upstream.
- Em SIGI-SD, siga a governanca interna das equipes do Sertao Digital.

## Fluxo de contribuicao

1. Abra uma ou mais issues de trabalho no LegislaGD.
2. Crie uma branch curta, no repositorio oficial ou em um fork.
3. Abra o Pull Request para `community` e inclua `Issues: #123` na descricao.
4. Inclua documentacao e validacoes proporcionais ao risco.
5. Obtenha pelo menos uma aprovacao de revisor habilitado.

## Fluxo de branches

O caminho publico aprovado e:

```text
fork ou branch de trabalho -> community -> integration -> main
```

| Destino | Origem | Aprovacao minima | Rastreabilidade |
| --- | --- | --- | --- |
| `community` | qualquer branch, inclusive de fork | 1 revisor habilitado | `Issues: #123` ou `Issues: #123, #456` |
| `integration` | `community` do repositorio oficial, PR aberto por Guardiao | 1 Guardiao alem do autor | `Publicação: #789` com evidencias de homologacao |
| `main` | `integration` do repositorio oficial, PR aberto por Guardiao | 2 Guardioes alem do autor | a mesma `Publicação: #789`, revisao oficial e tag SemVer quando houver release |

`integration` e o canal beta de homologacao. `main` e a branch padrao e a
referencia estavel de distribuicao. `dev` e `hml` sao preservadas para o fluxo
interno legado (`branch de trabalho -> dev -> hml`), mas `hml -> main` nao e
mais um caminho de publicacao.

O check `Validate Branch Flow` e reexecutado quando commits ou a descricao do
PR mudam. Para aceitar forks com seguranca, ele usa `pull_request_target`, faz
checkout somente do commit da branch de destino e nunca executa codigo do head
contribuido.

### Configuracao dos Rulesets

Somente depois de validar o workflow em PRs reais, habilite o check exato
`Validate Branch Flow` como obrigatorio. O time
`@sertaodigitalorg/guardioes-digitais-do-legislagd` deve existir, ter ao menos
tres integrantes ativos e acesso `Write` antes de ser exigido por CODEOWNERS ou
Rulesets. O segredo organizacional `LEGISLAGD_TEAM_READ_TOKEN`, limitado a
leitura de membros da organizacao, e necessario apenas nas promocoes.

Validacao manual esperada:

| Origem | Destino | Resultado |
| --- | --- | --- |
| fork `feature/teste` | `community` | permitido com issues validas |
| `community` oficial | `integration` | permitido a Guardiao com issue de publicacao |
| `integration` oficial | `main` | permitido a Guardiao com a mesma issue de publicacao |
| `feature/teste` oficial | `dev` | permitido como legado |
| `dev` oficial | `hml` | permitido como legado |
| fork `community` | `integration` | negado |
| `hml` | `main` | negado |
| `dev` | `main` | negado |
