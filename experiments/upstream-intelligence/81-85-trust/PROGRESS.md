# Progresso

Base conferida em 7c75c4d0669c0063ebeee2d5756d9b09aa3df0c4. O blob da
especificação anterior coincide com a SPEC de 12C. Destino exclusivo
experiment/hbci-81-85-trust no origin diegopego/harbour-core.

Configuração declarada por Diego: GPT-6.2 Sol, Light, Standard, sem subagentes.

81–84 executadas no laboratório externo. Inventário revisado em
[DECISIONS.md](DECISIONS.md). Primeira compilação do provedor recusada
com E0030 devido à colisão do identificador PRIVATE com o define do CH.
Corrigida a fixture e preservado o CH compartilhado como controle.
O primeiro controle de link procurou o símbolo antes do fim do primeiro
parágrafo do mapa, que continha apenas o título. A captura final inclui o
membro do archive e a referência a HB_FUN_READBOUNDARY.

O sandbox externo recusou namespace de rede pelo erro de NETLINK_ROUTE.
As sessões Harbour ocorreram após autorização de execução, dentro de bwrap
com namespaces, ambiente limpo, acesso às bibliotecas de sistema e à área
temporária da fixture. Arquivos DBF e HRB ficaram na área descartável.
