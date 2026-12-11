# Retomada - Homologacao do SIGI-SD


Documento de retomada registrado em 2026-12-11. Objetivo: voltar exatamente
do ponto em que o trabalho parou, sem depender do historico do chat.

## Estado geral

- LegislaGD: branch `community`.
- SIGI-SD (`modules/SIGI-SD`): branch `hml`, repositorio proprio, com commits
  e PR separados dos do LegislaGD.
- Nenhum push ou PR foi feito ate este registro.
- Nenhum segredo real foi criado, lido ou versionado. Valores locais de
  desenvolvimento nao devem ser reutilizados em homologacao.
- Nao houve acesso ao browser compartilhado nem ao terminal web da VPS;
  nenhum dado da VPS foi presumido.

## O que foi feito

### Item 1 - Levantamento inicial

- Bootstrap SDKA carregado: `.sdka.yaml`, `SD-Knowledge/AGENTS.md` e as
  Skills `sertaodigital-core` e `legislagd`, ambas ativas.
- Manifestos conferidos: LegislaGD e SIGI-SD ativos; Keycloak consta como
  `planned` em `repositories.yaml`.
- Confirmado que nao existe ambiente de HML definido: os arquivos de
  homologacao e producao sao placeholders com `integration-placeholder`.
- ADR-010 vale apenas para desenvolvimento local e nao define a topologia
  de HML ou producao.

### Item 2 - Build reproduzivel do SIGI-SD

- Causa raiz: o `composer.json` preve `importmap:install` nos auto-scripts,
  mas o Dockerfile usa `composer install --no-scripts`.
- Alteracao em `modules/SIGI-SD/apps/backend-symfony/Dockerfile`: adicionado
  `php bin/console importmap:install` antes do `sass:build`.
- Validacao: rebuild da imagem `sigi-symfony-admin` baixou 20 pacotes para
  `assets/vendor`; container recriado sem comando manual respondeu
  HTTP 200 (46.425 bytes), apenas com o aviso nao bloqueante AH00558.
- Pendente: validacao especifica do build de producao (`APP_ENV=prod`,
  `APP_DEBUG=0`, cache aquecido, dependencias de desenvolvimento).

### Item 3 - Banco e migrations

- Confirmado pelo usuario: nao existe banco SIGI com dados a preservar.
- As 5 primeiras migrations eram MySQL e as 6 seguintes, PostgreSQL,
  dependiam delas; nao formavam caminho executavel no PostgreSQL.
- Criada a baseline PostgreSQL
  `apps/backend-symfony/migrations/Version20261211020429.php`, com as
  47 tabelas das entidades e a linha inicial de `protocol_settings`
  (`sequence_scope=daily`, mensagem publica ativada e template padrao).
- Baseline validada somente no banco descartavel `sigi_sd_baseline_test`:
  1 migration, 251 consultas, 48 tabelas no schema `public` incluindo
  `doctrine_migration_versions`, e `doctrine:schema:validate` em sincronia.
- As 11 migrations antigas foram removidas do SIGI-SD e o banco descartavel
  foi apagado.
- O banco local `sigi_sd` nao foi alterado e continua vazio (0 tabelas).
  Nenhuma fixture foi carregada e nenhum `doctrine:schema:update` foi
  executado nesta etapa.

### Item 4 - Keycloak e OIDC

- Realm local `legislagd` usa apenas hosts `*.legislagd.localhost`, nao
  define `clientScopes` e referencia scopes inexistentes (`role_list`,
  `profile`, `email`, `roles`, `web-origins`, `acr`, `address`, `phone`,
  `offline_access`, `microprofile-jwt`).
- Keycloak local usa `start-dev`, `--import-realm`, HTTP e as variaveis
  depreciadas `KEYCLOAK_ADMIN` e `KEYCLOAK_ADMIN_PASSWORD`; nao serve
  para HML como esta.
- O SIGI-SD nao implementa OIDC no Symfony: o login atual e local, com
  `form_login` e usuarios do banco. As variaveis `SIGI_OIDC_*` do override
  local nao sao consumidas pela aplicacao.
- Divergencia aberta: realm e provisionamento tratam o client `sigi` como
  publico com PKCE; o override preve `SIGI_OIDC_CLIENT_SECRET`.
- Roles `sigi.admin`, `sigi.supervisor` e `sigi.atendente` existem no
  realm, mas nao ha mapeamento, criacao Just-In-Time ou logout ligados
  ao SIGI.

### Item 5 - Configuracao e segredos

- Inventario feito apenas com nomes de variaveis, sem ler `.env` nem
  expor valores.
- Quase todas as variaveis tem default de desenvolvimento; a unica
  obrigatoria para interpolacao e `CHATWOOT_OIDC_CLIENT_SECRET`, mesmo
  sem subir o Chatwoot.
- Geracao de segredos hoje e apenas local (`scripts/ensure-dev-env.sh`);
  nao ha vault, rotacao ou canal de HML definidos.
- Regra vigente em `docs/seguranca/gestao-de-segredos.md`: segredos reais
  fora do Git, em variaveis de ambiente, cofre ou equivalente.

### Proposta de HML elaborada

Arquivos criados no LegislaGD, em estado de proposta, nao aprovados para
implantacao:

- `docs/implantacao/homologacao-sigi-technical-decision-gate.md`
- `infrastructure/compose/docker-compose.homolog.sigi.example.yml`
- `infrastructure/environments/homologation/sigi-hml-env.template`

Proposta: escopo minimo em uma VPS (`symfony-admin`, Redis e PostgreSQL
dedicado; Keycloak com PostgreSQL proprio somente se SSO entrar no
escopo), aplicacao e Keycloak apenas em `127.0.0.1` atras do proxy reverso
da VPS com TLS, segredos obrigatorios por interpolacao, template somente
com placeholders, login local interino sem anunciar SSO, banco vazio com
a migration baseline e sem fixtures completas sem revisao.

Validacao feita: `docker compose config --quiet` do exemplo com
placeholders retornou `compose_config_exit=0`. Nenhum container de HML
foi subido e a VPS nao foi tocada.

## Ambiente local no ponto de parada

- `legislagd-keycloak`, `legislagd-postgres`, `legislagd-nginx` e
  `legislagd-dashboard` validados anteriormente.
- SIGI local: apenas `redis` e `symfony-admin` foram autorizados e
  iniciados, sem os demais servicos do SIGI e sem o PostgreSQL proprio
  do SIGI.
- O ambiente Mandacaru (`observatorio-sertao-digital-*`, em
  `127.0.0.1:80`) nao foi alterado e deve continuar intocado.

## Decisoes pendentes

1. Dominios reais de HML para SIGI, Keycloak e eventual dashboard, e
   estado do DNS.
2. Escopo final: SIGI minimo ou tambem worker, Chatwoot e servicos de IA.
3. Keycloak de HML: instancia nova ou existente, realm proprio ou
   compartilhado.
4. Autenticacao do SIGI: login local interino ou implementacao OIDC
   antes da HML (client publico com PKCE ou confidencial, scopes, claims,
   mapeamento de roles, criacao de usuarios e logout).
5. Referencia Git do SIGI-SD apos reconciliacao entre `dev` e `main`;
   nao presumir que `hml` equivale a `integration`.
6. Dados de HML: base vazia, dados estruturais minimos ou dados
   anonimizados, e responsavel pela anonimizacao.
7. Responsavel pelos segredos reais, canal seguro de entrega, rotacao e
   revogacao.
8. Destino, frequencia e retencao de backups, com restauracao testada.

## Dados necessarios da VPS

Sem enviar senhas, tokens ou chaves, executar no terminal web da VPS e
colar a saida:

```bash vps-check.sh
cat /etc/os-release
uname -a
docker --version
docker compose version
nproc
free -h
df -h
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'
ss -tln
```

Tambem confirmar: proxy reverso existente e emissor dos certificados TLS,
portas publicas e firewall, diretorio da aplicacao, volumes e backups, e
servicos existentes que nao podem ser afetados.

## Proximos passos ao retomar

1. Receber os dados da VPS e fechar as decisoes pendentes.
2. Adaptar o Compose e o template de ambiente a VPS real.
3. Validar o build de producao do SIGI-SD.
4. Aplicar a baseline em banco vazio de HML ou copia descartavel
   equivalente e validar o schema.
5. Definir usuarios iniciais sem fixtures completas nao revisadas.
6. Configurar proxy, TLS, backup, restauracao e rollback.
7. Se OIDC entrar no escopo, executar Cross-Layer Impact Check e a
   sincronizacao funcional correspondente antes da implantacao.
