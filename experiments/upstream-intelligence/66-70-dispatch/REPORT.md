# HBCI · Ciclo 10 · Despacho e impacto

**Uma execução de Result mostrou três fatos distintos.** O receptor era Middle, o frame dizia MIDDLE:RESULT e o corpo pertencia a Parent. No callback armazenado, a nova consulta liga a execução do bloco à instância de Middle, ao contador capturado e à escrita que o chamador viu em N. Ainda falta uma correspondência geral entre cada ocorrência de fonte e a instrução do produto.

Base de Diego em diegopego/harbour-core, experiment/hbci-61-65-effects, 834da80c2e08d129f9dd47c5f8c73c74a8144b4e, também verificada no fork. Branch de trabalho experiment/hbci-66-70-dispatch. Configuração declarada pelo operador GPT-6.3 Astra, Medium, Standard. Diego esclareceu que o Ciclo 9 usou Astra Medium embora o relatório histórico conserve Sol Medium. Configurações sem verificação independente. Sem subagentes, sem alteração dos registros publicados, plano ou arquitetura permanente. AGENTS.md ausente. Mapa consultado por objetos Git, sem integrar arquivos ao branch.

## Aceite

| Etapa | Resultado | Controle decisivo e limite |
|---|---|---|
| 66 | Completo no recorte | Em dois perfis, três fragmentos e dois disparos distintos. C gc0 confirma a função estática. Registro manual com corpo em outro PRG, homônimos e handles observados |
| 67 | Completo no recorte ST | 14 seleções de Result, SELF, SUPER, herança simples e múltipla, override, INLINE, aninhamento, repetição e corpo externo. Duas colunas de uma linha ainda não têm bijeção provada com offsets |
| 68 | Parcial | Seletor literal, calculado e ausente, 105 candidatos, referência sem execução, passagem e armazenamento, dois ambientes e três invocações. Associação de instâncias limitada aos objetos vivos da fixture |
| 69 | Completo no recorte | Oito sessões, quatro modos, duas ordens, falha, recarga e descarga em ordem inversa. Mistura de eventos recusada. Sem correlação MT |
| 70 | Parcial | Impacto instalado com efeitos, histórico, perfil reservado, provedor alternativo e recibos. O caminho da VM é observacional. Ligação fonte–produto geral, descoberta independente e paridade integral de B permanecem abertas |

## Identidade e percurso

[Autoridade e fontes](AUTHORITY.md) · [Oráculos](ORACLES.md) · [Perfis C53](results/identity.json). A classe fornece HBGetList em tgetlist.prg 71, hbclass.ch 128 fornece o sublinhado e a declaração fornece ReadModal. Com C53 os bytes de ReadModal ocupam [2754,2763) na linha 78. Sem C53 ocupam [2836,2845) na linha 80. As linhas 146 e 148 disparam a implementação. O nome HBGetList_ReadModal chega ao C como HBGETLIST_READMODAL nos dois casos. Cada steps registra nó, regra, origem da regra e origem do disparo. classes --details conserva os respectivos objetos e pp-origin permite continuar por ID na geração. O código que envia NEW, ADDMETHOD ou ADDINLINE precede a instalação observada na VM.

[Traço ST](results/dispatch.json). No array events, a posição zero é o recibo de link. As demais posições são sequências da VM. select contém instância, classe real, seletor, handle de busca, slot, provedora, handle provedor, símbolo, classe de busca e linha reportada pelo chamador. body contém instância, marca, frame, linha física, argumento e retorno. Os identificadores numéricos são locais à sessão.

* No Main, linha 13, os offsets 143 e 152 produziram 11 e 12. O offset 192 repetiu na linha 16. Middle usou slot 15 com busca na classe 5 e provedora 4. O símbolo __msgEvalInline identifica o avaliador. A marca da linha 53 confirma Parent. O frame sozinho teria indicado outra classe.
* A seleção 70 executa CHILD_RESULT no objeto 4. O envio interno 73 mantém a instância, busca em Parent e executa o corpo da linha 53. O resultado 11 alimenta o corpo da linha 70, que acrescenta 20 por SELF. A execução de Via terminou com retorno 31 e N igual a 31. Side, no outro ramo de herança, continua candidata. SplitClass registra ExternalResult por referência. O mapa, o endereço final, a comparação do ponteiro e a entrada em provider.prg 2 estabelecem elos distintos.
* A sequência 53 avalia o bloco 1 com dois locais destacados, criado para a instância 2 e armazenado no membro callback. Em 54 a contagem é 1. Em 56 o objeto recebe Result e em 58 o chamador observa 11. A mesma instância chega a 12. Outro bloco e outro receptor começam novamente em 1. A função Via é chamada por referência e diretamente. NeverCalled tem referência sem chamada no ensaio. MissingSelector foi consultado e o envio evitado. Nada disso prova ausência de efeitos em outros caminhos.

## HRB

[Oito sessões](results/hrb.json). A é fonte física, B buffer constante e C buffer construído. Primeira e segunda letras abaixo representam a ordem escolhida, AB ou BA. CollisionTen começa ausente. ExistingTen começa no host. O arquivo ausente produziu erro 6102 sem mudança das duas consultas. O registro load inclui hash do HRB, lista local, igualdade do símbolo com o lookup público de CollisionTen e resultado de hb_hrbDo. Nas linhas por fase constam nome, presença no dynsym, disponibilidade e resultado público, nulo quando indisponível.

| Modo | Com os dois módulos | Após descarregar o segundo | Depois de descarregar ambos e recarregar |
|---|---|---|---|
| DEFAULT | Primeiro vence, até hb_hrbDo do segundo retorna o primeiro. Host permanece | Primeiro continua público | Nome persiste sem função. Recarregar o primeiro ou C torna a função pública |
| LOCAL | Primeiro público, segundo executa seu próprio corpo pelo módulo. Host permanece | Primeiro continua público | Nome persistente faz a recarga ficar local. C também roda só pelo módulo |
| OVERLOAD | Segundo assume os dois nomes | Ambos ficam sem função pública. Nem primeiro nem host são restaurados nessa consulta | Recarregar o primeiro expõe ambos de novo. Após nova descarga, C expõe apenas CollisionTen |
| FORCELOCAL | Só execução interna para CollisionTen, host intacto | Sem mudança pública | CollisionTen continua sem entrada pública, inclusive com C |

A conclusão vale para o acesso por nome, os bytes registrados e essa ordem de descarga. Não mede toda a memória retida pela VM. Sequência, sessão, produto, insumos, thread e snapshot são conferidos. O transporte não aceita rastreamento concorrente. A integridade de um arquivo fixado por SHA não autentica seu produtor.

## Projeto, interfaces e custo

[Guia com prompt, CLI e Harbour](USAGE.md). Protocolo adicional hbci.dispatch v1, --name, --details, --evidence SHA256@arquivo, --snapshot, --expect-snapshot, --offset e --limit. Consulte candidate, occurrence, dynamic, observed, build_selected e lifecycle conforme o recibo. entry.scope explicita o contexto e first_missing localiza a fronteira. observed no envelope conta registros. A cobertura continua parcial mesmo em página vazia. Não há nova versão do pacote nem migração do banco. A instalação temporária 0.8.0 teve identidade 70fd0f4efd904232c3b38b8b. O guia conferiu 14 linhas estáticas, 28 com sessão e 14 detalhadas nas duas interfaces. [Pergunta reservada](DISCOVERY.md) e [gabarito](DISCOVERY-EXPECTED.md). A validação foi roteirizada pela sessão de implementação.

[Dois produtos](results/product.json). O coordenador confirmou em cada PIE as duas seleções Main → MyFunc → MyFunc1, slots 1 nos offsets 17 e 11, com leaf.o ou alternate.o. Sem recibo, uses conserva external_candidate. O build não comprova execução desse PIE. [Atualidade](results/freshness.json). No controle sem proteção, hbmk2 retornou sucesso com produto antigo nas duas edições e na remoção. Após a correção do coordenador, zero PRGs recompilados na atualização quente, um por edição, quatro após CH transitivo ou troca de perfil. Saídas 22, 23, 24 e 25 em sessões próprias. Sete composições válidas coincidiram com o limpo. Sem folha, os dois builds falharam e o último recibo ficou histórico.

[Impacto](results/impact.json). Tempos em ms, uma amostra por cenário com processos de regressão concorrentes. Perfil direto gc0 de A e VM ST construída pelo hbmk2 com os mesmos fontes, receitas distintas. O tempo até a resposta observada inclui a consulta estática, a construção do executável, a sessão e o transporte. O build privado do overlay já estava pronto. A coluna limpa mede apenas a indexação de um novo perfil. Sem comparação de velocidade entre cargas diferentes.

| Mudança | Indexação | Coleta / decode / persistência | Até estática / observada | Índice limpo | Efeito em N | Corpo externo |
|---|---:|---|---|---:|---|---:|
| Inicial | 205,17 | 8,16 / 39,34 / 15,76 | 281,99 / 963,04 | 81,34 | 11,12,31 | 106 |
| CH indireto, incremento 11 | 133,25 | 5,25 / 35,60 / 10,86 | 276,23 / 743,59 | 83,24 | 12,13,32 | 106 |
| Classe ganhou membro | 134,36 | 5,37 / 35,52 / 8,78 | 280,47 / 747,91 | 79,22 | 12,13,32 | 106 |
| Troca do corpo externo | 90,04 | 1,08 / 0,67 / 4,41 | 235,76 / 740,32 | 79,54 | 12,13,32 | 206 |

Atualização quente em 74,96 ms com duas unidades reutilizadas. Em cada mudança com timestamp idêntico uma unidade foi reutilizada e uma recolhida. A projeção estática normalizada coincidiu com a limpa. As páginas anteriores permaneceram idênticas no histórico. A falha deliberada recusou uma unidade e impediu reaplicar a sessão como corrente. O perfil sem C53 rejeitou o recibo do original. Estado total de 9.747.254 bytes incluindo perfis auxiliares, pico de filho de 150.236 KiB incluindo compilação. Fluxo inicial de 365.782 bytes.

Seis processos novos, mesma pergunta, mesmo recibo e 15.213 bytes de linhas por resposta. Medianas em ms de 74,39 pelo processo, 65,70 por version como aproximação de inicialização, 2,70 construção, 0,385 composição incluindo validação e travessia, 0,004 página e 0,099 serialização das linhas. [Travessia isolada](results/traversal.json) de 77 registros em 14 caminhos com mediana de 0,032 ms em 12 repetições. Não somar essa mediana à composição. Seis processos totalizaram 457,64 ms. Uma amostra de lote no mesmo processo, ainda validando cada consulta, levou 125,78 ms. Ambos devolveram 99.687 bytes, conteúdo conferido exceto tempos. O ensaio não justifica serviço permanente.

## Regressões e reprodução

[Resultados com denominadores e motivos](results/regression.json). As 18 receitas passaram no diferencial, duas com rejeição esperada. m19 62/62, RTL 74 elegíveis entre 112 com 38 fora do perfil, Core 112/112. Na carga separada de chamadas, Core frio 14.345,80 ms, quente 163,87 ms e 69.866.628 bytes. Contrib em 74 descritores teve 15 aceitos, 58 recusados e um excluído. Não extrapolar para o universo de 301. Passaram cinco grupos PP, quatro de revisão, seis semânticos, link gc0–gc3, três envios e três HRBs históricos, cinco mutações recusadas, compatibilidade, armazenamento, distribuição, rollback, recuperação e 12 consultas de adoção sem divergência.

A suíte historical rodou com HEAD estável e instalações intermediárias durante implementação. Na variante final foram repetidos runtime, adoption e distribution de 41–45, os quatro modos próprios de 61–65 e os testes novos. A repetição de all no commit 79fd8eaddbc9324bf5a11405ce249d5a8a69b1ee passou. Os arquivos de resultados representam amostras distintas, com identidades locais a cada processo. Os registros de 08, 8B e 9 foram conservados. O [diário](PROGRESS.md) registra as falhas de atualidade e de validação do undef corrigidas. A primeira consulta ao remoto falhou por DNS no sandbox e funcionou com acesso aprovado.

```bash
lab=experiments/upstream-intelligence/66-70-dispatch
"$lab/reproduce.sh" all
"$lab/reproduce.sh" historical
```

Também há modos identity, vm, hrb, product e impact. Os reprodutores usam diretórios privados descartáveis. Apenas fixtures revisadas são executadas. Os novos processos de aplicação usam ambiente mínimo, namespace de rede isolado e bwrap. A indexação não executa o aplicativo.

## Arquitetura, mudança e continuidade

Manter A para PP, identidade, grafo, perfis e história. A registrou 13 relações na consulta de chamadas de Alert. O caminho linear de B encontrou uma fronteira antes da chamada. O replay separado da receita Make registrou quatro funções e 300 instruções. Os controles de bloco convencional e estendido mantiveram duas ocorrências cada em A. O HBP real de hbformat aceitou dois PRGs de três entradas, com a mesma chamada dinâmica na linha 832 do perfil direto. O seletor calculado continua desconhecido. Os perfis C53 conservaram o nome com origens diferentes. Não há paridade que autorize substituir A. Adotar somente a leitura seletiva dos fatos nativos no ensaio e a recomposição externa. A cache local de 9 continua opcional. Reversão e alternativas em [DECISIONS.md](DECISIONS.md). Nenhuma alteração do compilador distribuído, extensão de linguagem, inferência de assinatura ou instalação permanente.

A principal mudança é poder seguir no mesmo resultado candidatos, seleção observada, corpo, captura, retorno e escrita. O risco transferido é confundir identidade de uma sessão com vínculo de fonte universal. A [matriz de 17 capacidades](READINESS.md) e a [dívida priorizada](DEBT.md) recomendam limitar o início de um eventual Ciclo 11 a propostas revisadas para vínculos físicos diretos, exigir negativos de colisão, perfis, captura e referência sem execução, e recusar origem ambígua. Testar reversão byte a byte antes de qualquer aplicação. Preservar a proposta de Diego para tipos, contratos, efeitos e fronteiras de confiança opcionais. Encerrado na etapa 70.
