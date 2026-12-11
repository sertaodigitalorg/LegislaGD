# Technical Decision Gate - SIGI-SD em homologacao

Status: PROPOSTO - aguardando decisoes e dados da VPS. Nao aprovado para implantacao.

## Contexto verificado

- O build do backend Symfony passou a executar importmap:install e foi validado localmente.
- A baseline PostgreSQL do SIGI-SD foi validada em banco descartavel e substituiu as migrations incompativeis no working tree do SIGI-SD, ainda sem commit ou PR.
- Nao existe ambiente de HML definido no LegislaGD: os arquivos de homologacao e producao atuais sao placeholders.
- O SIGI-SD ainda nao implementa OIDC no Symfony; o login atual e local, com form_login e usuarios do banco.
- O realm local do Keycloak referencia client scopes nao definidos e usa apenas hosts localhost.
- As variaveis SIGI_OIDC_* do override local ainda nao sao consumidas pela aplicacao.
- Segredos reais nao devem ficar no Git, conforme docs/seguranca/gestao-de-segredos.md.

## Proposta inicial

Escopo minimo de HML, em uma unica VPS, com containers separados:

- symfony-admin do SIGI-SD, em APP_ENV=prod e APP_DEBUG=0, apos validacao especifica do build de producao;
- redis, sem porta publicada;
- PostgreSQL dedicado ao SIGI-SD;
- Keycloak de HML em container proprio, com PostgreSQL dedicado, somente se o SSO entrar no escopo desta etapa;
- proxy reverso da VPS terminando TLS e encaminhando apenas para portas vinculadas a 127.0.0.1;
- sem Portainer, pgAdmin, Traefik com socket Docker, Botpress, Ollama, Qdrant ou Chatwoot nesta etapa;
- sem worker do SIGI ate que filas e jobs necessarios sejam confirmados.

Arquivos de proposta:

- infrastructure/compose/docker-compose.homolog.sigi.example.yml
- infrastructure/environments/homologation/sigi-hml-env.template

Os arquivos sao exemplos. Nao devem ser usados como configuracao final sem fechar as decisoes abaixo, revisar dominios, proxy, volumes, backup e referencias Git.

## Autenticacao

Proposta interina: manter o login local do SIGI em HML e nao anunciar SSO enquanto o OIDC nao estiver implementado e testado no SIGI-SD.

Se OIDC entrar no escopo, sera necessario decidir e implementar:

- client publico com PKCE ou confidencial com secret;
- scopes e claims;
- mapeamento das roles sigi.admin, sigi.supervisor e sigi.atendente para o Symfony;
- criacao ou vinculo de usuarios locais;
- logout local e no Keycloak;
- realm de HML completo, sem depender dos scopes ausentes do realm local.

## Segredos e configuracao

- Usar arquivo de ambiente fora do Git, com permissao restrita, ou cofre equivalente.
- Variaveis sensiveis no Compose proposto usam interpolacao obrigatoria, para falhar sem valor definido em vez de cair em default de desenvolvimento.
- Nao reutilizar senhas locais, APP_SECRET local, secrets do Chatwoot ou senhas de usuarios de teste.
- A DATABASE_URL de HML deve ser fornecida como segredo completo ou montada com senha segura para URL.
- O secret do Chatwoot nao deve bloquear a subida do SIGI quando o Chatwoot estiver fora do escopo.

## Banco e dados

- Criar banco PostgreSQL vazio para HML e aplicar a migration baseline do SIGI-SD.
- Nao usar doctrine:schema:update em HML.
- Nao carregar fixtures completas sem revisao; elas incluem usuarios, posts e contatos iniciais.
- Definir se HML tera base vazia, dados estruturais minimos ou dados anonimizados.
- Testar backup e restauracao antes de considerar o ambiente homologado.

## Validacao minima antes da implantacao

- Confirmar branch ou SHA do LegislaGD e do SIGI-SD.
- Commit e PR proprios no SIGI-SD para Dockerfile e baseline de migrations.
- Build de producao reproduzivel, sem dependencias de desenvolvimento quando aplicavel, com cache aquecido e assets presentes.
- Migration baseline aplicada em banco vazio de HML ou em copia descartavel equivalente.
- HTTP interno validado e acesso externo somente via HTTPS no dominio de HML.
- Logs sem segredos e sem erros recorrentes.
- Backup gerado e restauracao testada.
- Plano de rollback por tag de imagem e backup de banco.

## Dados necessarios da VPS

Sem enviar senhas, tokens ou chaves, confirmar:

- sistema operacional e versao;
- versoes do Docker e do Docker Compose;
- CPU, RAM e disco disponiveis;
- se ja existe proxy reverso, qual e ele e quem emite os certificados TLS;
- dominios ou subdominios de HML e estado do DNS;
- portas publicas liberadas e politica de firewall;
- diretorio previsto para a aplicacao, volumes e backups;
- se ja existem servicos ou containers na VPS que nao podem ser afetados.

## Decisoes pendentes

1. Dominios reais de HML para SIGI, Keycloak e eventual dashboard.
2. Escopo final: somente SIGI minimo ou tambem worker, Chatwoot e servicos de IA.
3. Keycloak de HML: instancia nova ou existente, realm proprio ou compartilhado.
4. Modelo de autenticacao do SIGI: login local interino ou implementacao OIDC antes da HML.
5. Referencia Git do SIGI-SD apos reconciliacao das branches.
6. Origem dos dados de HML e responsavel pela anonimizacao, se aplicavel.
7. Responsavel pelos segredos, canal seguro de entrega, rotacao e revogacao.
8. Destino, frequencia e retencao de backups.

## Cross-Layer Impact Check

- Tecnico: cria proposta de topologia, Compose e template de ambiente de HML; nao altera codigo funcional nesta etapa.
- Funcional: manter login local em HML nao muda o fluxo atual, mas adia o SSO esperado. Implementar OIDC mudara o fluxo de login e exigira sincronizacao funcional.
- Seguranca e privacidade: exige TLS, segredos reais fora do Git, menor privilegio, dados controlados ou anonimizados e backup testado.
- Transversal: nao copiar rotas administrativas locais nem defaults de desenvolvimento para HML.
- Pendencia: se a decisao de autenticacao ou escopo alterar o comportamento percebido pelo usuario, registrar a sincronizacao funcional correspondente antes da implantacao.
