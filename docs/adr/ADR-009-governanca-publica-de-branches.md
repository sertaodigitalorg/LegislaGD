# ADR-009: Governanca publica de branches

## Status

Aceita. Substitui o ADR-006 para o caminho de distribuicao publica.

## Contexto

O fluxo historico `dev -> hml -> main` foi criado durante uma fase de mantenedor
unico e nao aceitava contribuicoes de forks. A politica institucional dos
projetos publicos do Sertao Digital define `community -> integration -> main`,
com homologacao beta, Guardioes e rastreabilidade por issues.

O check antigo tambem estava associado apenas aos nomes das branches e ao
commit. Isso nao bastava para validar a descricao editavel de cada PR nem para
distinguir dois PRs que compartilhassem o mesmo commit.

## Decisao

Adotar `community` como entrada publica, `integration` como beta e `main` como
referencia estavel e branch padrao. Preservar `dev` e `hml` como canais internos
legados, sem permitir `hml -> main`.

Validar cada evento de PR por metadados atuais, incluindo issues, origem,
autoria e continuidade da issue de publicacao. Usar `pull_request_target` sem
executar codigo do head: o checkout e fixado no SHA da base e credenciais nao
sao persistidas. A verificacao de membro do time usa credencial separada e
somente leitura.

O time `Guardiões Digitais do LegislaGD` deve ter pelo menos tres membros
ativos e acesso `Write`. CODEOWNERS e protecoes dependentes do time somente sao
ativados depois dessa pre-condicao e dos testes reais do check.

## Consequencias

- forks passam a contribuir diretamente para `community`;
- promocoes exigem um Guardiao como autor e revisores distintos do autor;
- a mesma issue acompanha homologacao e publicacao estavel;
- edicoes de descricao e novos commits reexecutam a validacao;
- o workflow nao executa codigo nao confiavel com segredo;
- regras administrativas sao ativadas em etapa posterior, depois dos testes;
- `dev` e `hml` continuam existindo, mas deixam de publicar em `main`.

## Cross-Layer Impact Check

- Tecnico local: workflow, validador, testes, template e documentacao mudam no
  LegislaGD.
- Transversal: a decisao aplica a politica institucional ja vigente; nenhuma
  nova regra reutilizavel exige alteracao no SD-Knowledge.
- Funcional/institucional: nao ha mudanca funcional; a politica MASTER no Drive
  ja prescreve este fluxo.
- Seguranca: menor privilegio, ausencia de checkout do head e segregacao do
  token de leitura do time reduzem a exposicao a PRs de forks.
