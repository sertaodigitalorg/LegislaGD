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

### Build e publicacao de imagens

A criacao ou publicacao de imagens nao e requisito para mesclar contribuicoes em
`community` nem para mesclar a promocao em `integration`. PRs para `community`
nao publicam imagens; os checks de codigo, seguranca e governanca permanecem
obrigatorios.

Depois do merge em `integration`, o pipeline constroi e publica a imagem beta.
Falha de build ou de armazenamento deve ser registrada e permitir nova tentativa,
mas impede deploy, homologacao baseada nessa imagem e promocao para `main` ate
que exista um artefato validado.

`main` nao executa um segundo build: promove o mesmo digest imutavel que foi
construido e validado em `integration`. A retencao remove imagens temporarias e
versoes antigas sem uso, preservando as imagens correntes dos canais e as
releases necessarias para rollback. O job de publicacao usa permissao minima e
nao executa com credenciais em PRs de contribuidores.

## Consequencias

- forks passam a contribuir diretamente para `community`;
- promocoes exigem um Guardiao como autor e revisores distintos do autor;
- a mesma issue acompanha homologacao e publicacao estavel;
- edicoes de descricao e novos commits reexecutam a validacao;
- o workflow nao executa codigo nao confiavel com segredo;
- indisponibilidade de armazenamento de imagens nao bloqueia merges em
  `community` ou `integration`, mas bloqueia a promocao e o deploy sem artefato
  validado;
- `main` recebe o digest validado em `integration`, sem build duplicado;
- regras administrativas sao ativadas em etapa posterior, depois dos testes;
- `dev` e `hml` continuam existindo, mas deixam de publicar em `main`.

## Cross-Layer Impact Check

- Tecnico local: a politica de imagens fica registrada neste ADR e no fluxo Git.
  Os workflows raiz atuais nao publicam imagens; o pipeline responsavel ainda
  precisa ser localizado e alinhado a esta decisao.
- Transversal: a decisao aplica a politica institucional ja vigente; nenhuma
  nova regra reutilizavel exige alteracao no SD-Knowledge.
- Funcional/institucional: nao ha mudanca funcional; a politica MASTER no Drive
  ja prescreve este fluxo.
- Seguranca: menor privilegio, ausencia de checkout do head e segregacao do
  token de leitura do time reduzem a exposicao a PRs de forks; a publicacao de
  imagens fica restrita ao pipeline confiavel de `integration`.
