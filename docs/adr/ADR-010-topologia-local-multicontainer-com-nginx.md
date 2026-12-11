# ADR-010: Topologia local multicontainer com NGINX

## Status

Aceita para desenvolvimento local.
Validacao ponta a ponta dos componentes depende dos checkouts ausentes no workspace.

## Contexto

O LegislaGD agrega componentes mantidos em repositorios independentes. A
orquestracao local ja executa aplicacoes e dependencias em containers separados,
com projetos Compose por componente e infraestrutura; `make up` e apenas o
comando que os inicia em conjunto. O PostgreSQL local e um servico
compartilhado, com databases e usuarios separados por componente.

A VPS Integrator Host usa um proxy NGINX gerenciado pelo provedor e containers
independentes por servico. O proxy local anterior usava Traefik e descoberta
dinamica por labels e acesso ao socket Docker, diferindo do destino de
homologacao.

## Decisao

- Usar NGINX como proxy HTTP do ambiente local, mantendo cada aplicacao e
  dependencia em seu proprio container. Os projetos Compose dos componentes
  permanecem separados; dependencias locais podem pertencer ao projeto do
  componente que as utiliza.
- Manter os projetos de cada componente separados e conecta-los ao proxy por
  uma rede Docker compartilhada `legislagd`.
- Configurar as rotas locais por nome de servico; nao usar labels de Traefik nem
  montar o socket Docker no proxy.
- Vincular as portas do NGINX e do PostgreSQL ao loopback do host. Os demais
  servicos nao devem publicar portas no host sem necessidade local documentada.
- Manter o PostgreSQL central no desenvolvimento local, com databases e
  usuarios separados. Esta decisao nao define a topologia de banco da HML ou da
  producao.
- Preservar os comandos existentes para iniciar um modulo por vez. `make up`
  continua sendo a conveniencia para iniciar os modulos habilitados.

## Limites

Containers separados nao bastam para caracterizar uma arquitetura de
microservicos. Este ADR trata apenas da topologia de desenvolvimento e do proxy;
nao divide os componentes em servicos internos nem altera contratos, ownership
de dados ou repositorios.

O Plenario Digital Core continua respeitando o boundary logico documentado no
ADR-008, sem criar microservicos internos no MVP. As integracoes entre
componentes continuam seguindo APIs e contratos, conforme ADR-003.

As rotas auxiliares do SIGI sao exclusivas do ambiente local e nao devem ser
copiadas para uma implantacao publica. A HML continua exigindo Compose, dominios,
secrets, volumes e proxy proprios.

## Consequencias

- O ambiente local usa o mesmo tipo de proxy HTTP previsto no iContainer.
- O NGINX nao precisa ler o socket Docker; as aplicacoes permanecem
  independentes do proxy.
- A configuracao estatica de rotas precisa acompanhar mudancas nos nomes dos
  servicos e portas internas.
- A conexao a PostgreSQL pelo host continua disponivel apenas em loopback.
- A mudanca nao migra nem remove dados e volumes existentes.

## Alternativas consideradas

Manter Traefik: rejeitada para a topologia local principal porque diverge do
proxy disponivel no destino de homologacao e depende de labels e acesso ao
socket Docker.

Separar cada database em um container PostgreSQL nesta etapa: adiada. A
topologia atual ja separa containers de aplicacao e databases logicos; migrar
dados locais ampliaria o escopo e exigiria decisao e validacao especificas.

## Cross-Layer Impact Check

- Tecnico: altera apenas o proxy e os arquivos de orquestracao/documentacao local
  do LegislaGD.
- Funcional: nao altera fluxos, APIs, dados funcionais ou comportamento das
  aplicacoes.
- Transversal: nao requer atualizar Skills no SD-Knowledge.
- Seguranca: elimina o socket Docker do proxy e limita as portas publicadas a
  loopback no host de desenvolvimento.
- VPS: nenhuma configuracao, container, volume, dominio ou dado do iContainer
  foi alterado.
