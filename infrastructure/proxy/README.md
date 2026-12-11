# Proxy local

O ambiente local usa um container NGINX como ponto de entrada HTTP. Os
componentes continuam em containers e projetos Compose separados; o proxy nao
agrega os processos e nao monta o socket Docker.

## Entradas locais

| Host | Uso |
| --- | --- |
| `legislagd.localhost` | Painel operacional central do LegislaGD |
| `id.legislagd.localhost` | Keycloak Legislativo |
| `portal.legislagd.localhost` | PortalModelo-SD |
| `sapl.legislagd.localhost` | SAPL-SD |
| `plenario.legislagd.localhost` | Plenario Digital |
| `sigi.legislagd.localhost` | SIGI-SD |
| `chat.sigi.legislagd.localhost` | Chatwoot-SD |
| `ecidade.legislagd.localhost` | e-Cidade-SD |

As rotas auxiliares do SIGI (`bot`, `ia`, `qdrant`, `pgadmin` e `portainer`)
existem apenas para desenvolvimento local. Nao devem ser copiadas para uma
implantacao exposta na rede publica.

`docker-compose.base.yml` e `docker-compose.dev.yml` sao arquivos legados de um
ambiente de placeholders e nao fazem parte do fluxo local suportado. Use o
Makefile para iniciar e parar os projetos Compose dos componentes.

O SIGI-SD mantem um proxy proprio para execucao standalone; o override do
LegislaGD o deixa no profile `standalone`, portanto o fluxo integrado usa
somente o NGINX local.

O NGINX publica sua porta somente em `127.0.0.1`; o PostgreSQL local tambem
publica apenas em loopback para ferramentas executadas no host. Os demais
servicos nao precisam publicar portas no host. A imagem publica do NGINX e
validada com a configuracao montada em modo somente leitura.

O painel central e servido pelo container `legislagd-dashboard`, com arquivos
estaticos em `infrastructure/proxy/dashboard`.
