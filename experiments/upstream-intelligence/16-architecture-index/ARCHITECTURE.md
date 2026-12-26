# Arquitetura recomendada

Recomendo um observador opcional integrado aos pontos de decisão do
compilador oficial, executado inicialmente em subprocesso. O índice local
consome eventos versionados e conserva a prova por fase. O compilador decide
expansão, vínculo, redução, símbolos e emissão. O frontend C, as ferramentas
de objeto e o linker informam suas próprias etapas. O consumidor aplica
validação, transformação relacional e consultas sobre as observações.

```mermaid
flowchart LR
    B["Invocação real do build"] --> H["Compilador oficial Harbour"]
    H --> O["Observador opcional por contexto"]
    H --> C["C emitido ou HRB"]
    C --> T["Ferramentas C, objeto e linker"]
    O --> E["Transporte versionado com início e fim"]
    T --> E
    E --> N["Normalização e validação de evidência"]
    N --> D["Índice local e referência à prova bruta"]
    B --> V["Validação da revisão e do perfil efetivo"]
    V --> Q["Consultas locais"]
    D --> Q
```

## Capacidades, dependências e decisões

| Capacidade | Ponto oficial e evidência | Dependências e limites | Decisão |
| --- | --- | --- | --- |
| Invocação, diagnóstico e opções | `hb_compMainExt`, `hb_compInitPP` e `cmdcheck.c`. O 06 preservou PPO, PPT, C e diagnósticos em três perfis reais. | Regras embutidas e explícitas, includes, switches e callbacks interagem antes e durante a unidade. | Preservar o contexto oficial. Reescrever a captura de invocação como manifesto versionado. |
| Origem e multiplicidade do PP | `ppcore.c`, leitura, `hb_pp_matchResultAdd`, cópias literais, concatenação e `hb_pp_tokenGet`. 02–05 e 08 provam argumento, literal, memória, duplicação e composição. | 03–05 acumulam patches e fixtures. Tokens normalizados e ramos arbitrários exigem cobertura explícita. O 06 demonstrou limite da sonda autônoma. | Preservar arestas e bytes. Reescrever a trilha e eliminar a sonda paralela como backend semântico. |
| Registro e proveniência de declaração | `complex.c`, `harbour.y`, `hb_compFunctionAdd` e `hb_compRegisterFunc`. 07/08 ligam entrega, ação e aceite. | Transporte dependeu de versão do Bison, arquivos `harboury.*` gerados e hashes fixos de objetos. Os IDs Bison/PP são locais. | Preservar ligação entre produtor e consumidor. Reescrever transporte no mesmo build do parser, com teste de paridade. |
| PARAMETER, LOCAL, STATIC e acessos | `hb_compVariableAdd`, `hb_compVariableFind` e `include/hbexprb.c`. 09 e 11 observam objetos, fusões e consumo. | 11 depende do 09, além do transporte 07 e da origem 08. Slots, ponteiros, offsets de pcode e eventos de descarte são locais. Vínculo e acesso podem ter graus de prova diferentes. | Preservar decisões e fusões, reescrever identidades laterais por contexto. |
| Bloco, quadro e captura | `BlockVarList`, `hb_compCodeBlockStart/End`, `pDetached` e tabela gerada. O 12 liga descritor ao LOCAL, com parâmetro próprio separado. | Depende de 11, marcador da chave do PP e passes de geração. Bloco curto medido, caminhos inválidos e variações exigem abstenção. | Preservar a separação. Adiar cobertura adicional da VM e macrocompilação. |
| Chamadas e referências | `hb_compExprNewFunRef`, `hb_compSymbolFind`, `hb_compGenPushFunCall` e associação de registro. 13 comprova seleção e destino local posterior. | 13 carrega 12/11 e usa símbolos locais à coleta. Reduções e reconstruções de objeto podem perder prova. | Preservar eventos distintos. Adiar cobertura geral de `DO` e cópias nativas. |
| Mensagem e código de instalação | `hb_compGenMessageData`, casos de envio em `include/hbexprb.c`, regras `include/hbclass.ch`. 14 distingue ordem física e de pcode e liga a instalação à referência. | Depende de 13 e da atribuição nativa do receptor. A regra que gera instalação medida não cobre toda instalação possível. | Preservar seletor, operação e instalação. Isolar despacho de VM em evidência própria. |
| C, objeto e link | `genc.c`, `hbdefs.h`, `gtfunc.c` e `gtapi.c`. 01 e 15 ligam tabela C, relocação, macro, fonte e membro selecionado. | Depende de 14/13 e do build Linux/GCC. Há Clang, ELF x86-64, DWARF, ABI de `HB_SYMB`, archive e GNU ld. Auxiliar inlined pode desaparecer do objeto. | Isolar adaptadores por toolchain. Preservar a distinção de fases. Adiar outros formatos e execução. |
| Consulta e atualidade | 10 demonstrou resposta por revisão e abstenções. 16 mede uma importação comum com consulta SQL e atualização transacional. | As CLIs antigas relêem instantâneos e I/O. Identidade local, cobertura parcial e caminhos históricos são inevitáveis nos dados disponíveis. | Substituir as CLIs encadeadas por uma projeção consultável com escopo explícito. |

A prova dos experimentos continua utilizável quando suas implementações são
retiradas do caminho da ferramenta. Os `reproduce.sh` anteriores encadeiam
patches, compiladores intermediários, versões de GCC/Bison, objetos excluídos,
hashes e caminhos do build local. `07-declarations/build.py` inspeciona tabelas
geradas. `14-class-messages/collect14.py` chama coletores anteriores.
`15-harbour-c/native.py` traduz a toolchain do recorte. Nenhum deles vira
interface permanente por ter validado uma hipótese.

## Integração nativa

| Alternativa | Manutenção, paridade e atualização | ABI, reentrância e isolamento |
| --- | --- | --- |
| Processo oficial e apenas PPO, PPT, dependências e C | Atualização simples e paridade natural de saída. O par 02 e a resolução local de 09/13 demonstram fatos indisponíveis nessas saídas. | Interface de processo estável o suficiente para orquestração. O isolamento é bom e a origem fina permanece desconhecida. |
| Observador compilado junto ao compilador, ativado por sessão | Patches pequenos nas decisões nativas, com revisão de upstream e comparação de saídas com gancho desligado e ligado. Uma única revisão do build substitui a cadeia 03–15. | Estruturas internas ficam no mesmo binário. A ABI externa é um protocolo de eventos. O contexto guarda estado por invocação e cada processo isola falhas. Reentrância exige teste próprio, mesmo com estado por sessão. |
| Biblioteca com callback/ABI para um host em processo | Reaproveita decisões nativas e reduz inicializações. Exige contratos de threads, memória, compatibilidade binária e lifecycle em todas as integrações. | Um erro do observador pode afetar o host. É preciso provar chamadas concorrentes, reentrância, descarte e falha de callback. Evitar expor ponteiros de objetos internos. |

Escolho a segunda alternativa. O histórico dá prova direta de observação
com paridade nos recortes instrumentados, e a fronteira de processo evita
tornar a ABI das estruturas um compromisso. Reavaliaria a opção em processo
se medições do fluxo real mostrarem custo dominante de lançamento, e se o
compilador oferecer um contrato de contexto e reentrância aferido em
paralelo. Se os ganchos exigirem patches extensos a cada atualização, reduziria
o recorte e revisaria os pontos de emissão. Uma proposta ao Harbour oficial
depende de revisão e autorização futuras.

## Representação e fronteiras de implementação

| Alternativa | Vantagem | Custo relevante |
| --- | --- | --- |
| SQLite com chaves, contribuições ordenadas e índices | Consulta inversa, buscas por região, seleção por build e troca atômica com ferramentas já disponíveis. A prova reabre o banco e mede a carga e o acesso. | Adaptadores e migrações de versão. A projeção duplica parte do JSON e ocupa mais bytes que os insumos comprimidos desta amostra. |
| Arquivos JSONL/CBOR por coleta com manifesto | Fácil de transportar, reter, inspecionar e regenerar. Bom formato para transferência do processo nativo. | Inversa e busca seletiva exigem índices auxiliares. Troca parcial exige manifesto atômico, controle de arquivos órfãos, referências consistentes e política explícita para concorrência. |

SQLite é a escolha da prova. O contrato de eventos permanece independente
do motor. Em **C**, o observador captura valores efêmeros, escopo e ciclo de
vida no ponto onde o compilador decide. Um sumidouro versionado recebe cópias
de registros. Semântica e estado da VM continuam no código oficial. Em
**Harbour** pode ficar a integração com hbmk2 e a exposição de consultas a
clientes Harbour, se o empacotamento favorecer esse caminho. Uma ferramenta
auxiliar pode receber eventos, validar, importar e consultar em SQLite.
Python foi suficiente para a prova e não decide o empacotamento de produção.

## De uma receita real a uma unidade arbitrária

Capturar a execução do Harbour no ponto em que hbmk2 ou outro build o
invoca. Registrar executável e build, argumentos ordenados e arquivos de
resposta, diretório de trabalho, configuração de ambiente que influencia a
compilação, opções efetivas, recursos do PP, bytes consumidos e as buscas
bem-sucedidas e malsucedidas que levaram a cada include. Capturar a entrada
virtual junto à API quando autorizada. Anexar os elos C e link das invocações
que de fato consomem os produtos, identificando-as por bytes e contexto.

O processo observado precisa funcionar a partir dessa receita, inclusive
em uma unidade inédita. O manifesto deve ser produzido pela observação e
validado antes de promover a geração na transação. Usar parâmetros
persistidos e descobertos pelo build elimina listas de fixtures e hashes
editados a cada análise. Falhas de leitura, divergência de configuração,
resultado incompleto e ausência de prova de atualidade devem impedir a
promoção. A última geração válida continua histórica. A ferramenta deve
detectar mudanças que criem um include prioritário novo, mesmo se a entrada
anterior conservar o hash.

Primeira entrega utilizável proposta para etapa posterior, sem execução neste
spike. Unificar transporte de origem, registro e vínculos em um compilador
oficial da revisão suportada. Rodar com a receita efetiva de um PRG real
novo, consultar declaração e inversa, editar PRG ou CH em fixture de
aceitação, reanalisar e promover a geração em transação. Exercitar
diagnósticos, falha de observador, concorrência entre duas unidades,
paridade binária de saídas públicas e sombreamento de includes. C/link e
VM podem continuar como evidência histórica até haver captura equivalente.
