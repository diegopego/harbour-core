# HBCI · Ciclo 6 · Proveniência

O candidato local HBCI 0.6.0 associa a ocorrência compilada e o P-code
final aos três envios calculados da fixture distribuída. O transporte
recusa a cadeia se a sequência, o contexto ou o encerramento divergirem.
O percurso instalado também pode explicar uma chamada em bloco aninhado
ou localizar a prova nativa disponível para um build Linux/GCC.

Base aprovada `dd77991884c44cfd1f090d6fbaae198c48328665`. Branch
`experiment/hbci-46-50-provenance`. Configuração declarada por Diego
GPT-6.2 Sol, Light, Standard e sem subagentes. A execução ocorreu sem
subagentes. Modelo, esforço e velocidade são declarações do operador.
Não houve medição de custos de modelo.

## Aceite

| Etapa | Estado | Gabarito e controle negativo | Limite |
|---|---|---|---|
| 46 | Completo no recorte | Candidato 0.5.0 instalado e exercitado antes de trocar a raiz. Referências Git fixas aceitas após a troca. Cópia do SPEC do Ciclo 5 adulterada recusada | A reprodução pressupõe acesso aos objetos históricos do Git |
| 47 | Completo no recorte | Três envios com resultados 31, 12 e 11 e três rotas HRB com 13, 14 e 15. Perda, duplicação, reordenação, mistura de sessões e ausência do fim recusadas | Transporte de uma fixture síncrona. Registro HRB interno e concorrência seguem sem cobertura |
| 48 | Completo no recorte | Slot 1 nas colunas 19 e 33 da linha 2. Offsets 7 e 12 no produto, 0 e 5 no bloco interno. Ramo morto conservou emissão 11 sem posição final. O C gc0 coincidiu com a referência oficial | A validação cobre o corpo copiado em blocos curtos, incluindo um bloco estendido otimizado. Outros descritores, prólogos de debug e percurso da VM dentro do bloco pedem gabaritos próprios |
| 49 | Completo no recorte | HBP com PRG, CH e C, gc0–gc3, C embutido, ordem invertida de archives, ausência de provedor e prova Make sem DWARF de Alert e HB_ATX | O replay Linux/GCC prova os produtos que constrói. A seleção do linker e a origem nativa conservam seus contextos. A execução usa outro experimento isolado |
| 50 | Parcial | Instalação em prefixo privado, ocorrência reservada, paridade entre coordenada, ID e nome, duas páginas, dois perfis, histórico e reindexação. Duas sessões instrumentadas no ensaio da VM | O teste de uso foi roteirizado. A descoberta independente de comandos sem gabarito e o cliente Harbour ficaram sem demonstração |

O perfil com regra `SHOW NATIVE` origina a chamada em
`hybrid.prg:3:16`. O grafo detalhado associa a expansão a
`hybrid.ch`. O slot e o produto C ligam a chamada à relocação, ao
objeto selecionado e à prova de `planned.c`. Em outro ensaio, os
mesmos insumos PRG selecionam `first.c` ou `second.c` conforme a
ordem dos archives. Nos perfis Make, os bytes do membro selecionado
foram reproduzidos antes de localizar o símbolo na variante de
diagnóstico. Em gc3, a ocorrência P-code continua sendo evidência do
compilador. O teste de interpretação instrumentada usa gc0.

Em `Middle:Result`, o frame reporta `MIDDLE:RESULT`, o corpo
marcado é `Parent.Result` e a seleção aponta para a implementação
INLINE da VM. São evidências distintas no mesmo envio. As três rotas
HRB preservaram a observação de disponibilidade antes, durante e
depois da carga. Essas observações descrevem as sessões medidas.

## Regressão e medições

| Perfil ou bateria | Resultado |
|---|---|
| Receitas históricas | 18/18, incluindo comparação de produtos e projeções autorizadas |
| RTL Make | 74/74 unidades aceitas, 74 coletadas. O universo de 112 unidades inclui 38 excluídas neste perfil |
| Core Make | 112/112 aceitas, 74 reaproveitadas e 38 coletadas |
| Perfil direto m19 | 62/62 aceitas e coletadas |
| Lote contrib | 74 descritores, 15 aceitos, 58 recusados e 1 excluído. O universo histórico de 301 descritores é outro recorte |
| PP e semântica | Cinco etapas PP, quatro controles de revisão PP e seis grupos semânticos com integridade SQLite |
| Runtime | Três envios, três rotas HRB, duas sessões com protocolo VM e cinco fluxos mutados recusados |
| HBP híbrido e gc0–gc3 | Um HBP híbrido e quatro perfis diretos. Os insumos gerados e a origem nativa carregam suas próprias identidades |
| Reserva de consultas | Uma unidade em dois perfis, gc0 e gc3, e duas ocorrências paginadas |
| Reserva de adoção | Uma unidade de `extras/httpsrv` em uma instalação limpa, com atualização, falha e recuperação |

O recorte instalado de consultas mediu 111,827 ms na primeira coleta e
77,217 ms na atualização sem mudança. As 20 consultas por ID tiveram
mediana de 66,759 ms e respostas de 2.951 a 2.952 bytes. A série
completa está no JSON. O pico global dos processos filhos foi de
27.608 KiB e os arquivos do estado ocuparam 245.419 bytes. Cache do
sistema operacional habilitado. Os tempos incluem a inicialização da
CLI e devem ser comparados entre cargas iguais.

O ensaio isolado mediu 315,19 ms para o build da fixture convencional
e 5.918,58 ms para o build que recompila a unidade da VM privada.
Os processos executaram em 5,30, 5,46 e 5,39 ms, inclusive o isolamento.
As duas configurações produziram executáveis de 2.624.720 e
2.629.232 bytes. Essas amostras descrevem ensaios diferentes.

Na carga de armazenamento com 34 atualizações quentes por versão, a
referência histórica da etapa 41 teve p50 de 75,92 ms e p95 de 81,17 ms.
O candidato teve p50 de 74,15 ms e p95 de 81,48 ms. O índice antes da
retenção ocupou 3.407.872 e 2.961.408 bytes, respectivamente. Após
retenção ambas as execuções ocuparam 974.848 bytes. A projeção das
188 chamadas permaneceu idêntica. O pico de RSS dessa carga foi de
27.468 e 27.804 KiB, respectivamente.

[Evidência da base 0.5.0](results/baseline.json) ·
[Posições em blocos](results/blocks.json) · [VM](results/runtime.json) ·
[Trilha nativa](results/native.json) · [Consultas](results/queries.json) ·
[Regressão por perfil](results/regression.json)

Os exercícios herdados de compatibilidade, armazenamento, distribuição,
adoção e candidato passaram. A compatibilidade recusou Make divergente
e ABI 999 e testou a troca com 0.4.0 no mesmo prefixo. A distribuição
verificou dois prefixos e o retorno ao pacote 0.5.0. A adoção conferiu
12 respostas com os gabaritos, sem divergências. O candidato instalado
reabriu o índice, recusou a corrupção induzida e recuperou a reserva,
preservando a sentinela e o índice na desinstalação.

## Reprodução e migração

```bash
lab=experiments/upstream-intelligence/46-50-provenance
"$lab/reproduce.sh" integrity
"$lab/reproduce.sh" provenance
"$lab/reproduce.sh" runtime
"$lab/reproduce.sh" all
```

O reprodutor usa áreas privadas em /tmp. O modo runtime precisa dos
binários e archives locais, de `unshare` e de `bwrap`. A fixture
executa com rede e montagem isoladas, bibliotecas de sistema montadas
somente para leitura e entrada vazia. A CLI de indexação nunca
executa o programa analisado.

O observador emite ABI 7, com leitura de 4 a 7. O transporte privado
da VM usa versão 1 e a resposta da consulta usa `hbci.path` versão 1.
O índice existente permanece legível. A versão corrente do perfil
requer `update` após trocar o candidato. A reversão reinstala o pacote
anterior no mesmo prefixo e atualiza o perfil. Os guias descrevem o
uso pelo [Codex](../hbci/AGENTS-HBCI.md), pela
[CLI](../hbci/ADOPTION.md) e os passos de
[instalação e reversão](../hbci/INSTALL.md). O cliente Harbour está
programado para a etapa 55.

## Próximos critérios verificáveis

1. Confirmar coordenadas de blocos longos, descritores com capturas e
   prólogos de debug e ligar uma ocorrência de bloco ao seu PC no HVM.
2. Delimitar o transporte concorrente, o canal próprio e a proveniência
   de registros persistidos. A sessão atual é local ao processo.
3. Ampliar a matriz de recipes Make/hbmk2 e verificar outros objetos
   despojados de DWARF mediante evidência reprodutível.
4. Repetir o exercício de descoberta com operador independente sem
   fornecer o comando. Registrar os passos e comparar com o gabarito.
5. Levar à interface de consulta a junção persistente entre a trilha
   estática e sessões verificadas. O candidato oferece `path` para o
   índice e `observe-runtime` para o ensaio síncrono.

[Decisões](DECISIONS.md) · [Tentativas e correções](PROGRESS.md)

## Commits de implementação

| Etapa | SHA local |
|---|---|
| 46 | `2ca6799c6fad6a7683540331545ecf176307a8b0` |
| 47 | `7ea2691be76d01bb48c1584fba2836ecd18da0a4` |
| 48 | `13aaf6ff8497548b8d179eb782616a4081f2cef3` |
| 49 | `02a67d4e10be476338412e4af98d3d5da361868a` |
| 50 | `87f045a45a2979b23f5e37ba12252d64aefeec0a` |
