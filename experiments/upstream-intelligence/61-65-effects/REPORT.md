# HBCI · Ciclo 9 · Efeitos e identidade

A CLI instalada mostra por que uma escrita de Change pode chegar a X em Main. A mesma rotina chamada por valor atua sobre outra célula. A execução isolada passou de 4 a 5 e depois a 16 quando as duas referências apontaram para X. No controle de projeto, uma troca de folha mudou os efeitos do chamador sem editar os dois PRGs acima dela. A seleção dos dois provedores foi verificada no mesmo PIE.

Base 9a43d6ce7b02ccb08bf6a0ad23f38eb1df8eeab7. Branch experiment/hbci-61-65-effects. Configuração declarada por Diego GPT-6.2 Sol, Medium, Standard, sem subagentes. A referência 0.8.0 foi instalada a partir de 37ca197f380ec376ba3cae009e69be593e02efa0, identidade 41f9804108c92afb985023a9. A variante experimental preserva a versão do pacote, identidade ad06ea946220374166a0e773 e transporte 9. Não há release. A ausência de AGENTS.md no checkout foi registrada. O plano revisado do operador entrou integralmente no primeiro commit. A especificação 8B foi fixada por SHA e a cópia adulterada recusada.

## Aceite

| Etapa | Resultado | Evidência e fronteira |
|---|---|---|
| 61 | Completo no recorte local posicional | Seis resoluções nativas conferidas com A. Duas referências ao mesmo destino, encaminhamento por dois outros PRGs, leitura antes e depois, ramo tomado e evitado. Não cobre FOR EACH |
| 62 | Parcial | Array aninhado, hash, objeto, AClone, duas fábricas e alias de índice desconhecido. Identidade abstrata por contexto e controle ELF. Receptor, clone externo e elemento exato continuam abertos estaticamente |
| 63 | Completo no recorte de execução e build fechado | Escopos, thread, sombreamento, área indireta, dependência transitiva, falha e perfis. Sem resolução estática geral de estado ambiental |
| 64 | Parcial | Criação, captura, passagem, armazenamento, escape e tentativa de invocação separados. Contadores e macros conferidos. Falta ligar instância de receptor ao corpo por ocorrência na sessão |
| 65 | Completo no recorte de consultas limitadas | Seis perguntas em CLI e Harbour, histórico, obsolescência, recursão limitada, resumos entre processos e comparação limpa. Prova conjunta disponível no coordenador experimental. Descoberta independente pendente |

## Arquitetura, autoridade e reversão

O registro de [direção de Diego](../hbci/HBCI-ARCHITECTURE.md) conserva compatibilidade, tipos e contratos explícitos, fronteiras confiáveis e rastreabilidade. Nenhuma nova sintaxe ou inferência de assinatura. A mantém PP, binding, comandos antigos, CFG, índice, perfil e histórico. O overlay privado de B lê o slot antes da emissão em hb_compGenPushVarRef e o operando de POPSTATIC no produto. O percurso linear histórico serve ao controle delimitado de chamadas de 60C. Não decide os efeitos gerais. A integração da referência em refcheck.py é diferencial, sem exigir o overlay no uso comum.

O recorte de C guarda resumos locais serializados fora do frontend. A chave combina formato, identidade da geração e rotina, receita e frame. O conteúdo é conferido por digest e publicado por substituição atômica. Cache truncada gerou recomputação e resposta idêntica. As relações entre unidades são refeitas em cada consulta, inclusive quando o resumo do chamador sobrevive. Não houve migração integral do cache. Use --fresh para ignorá-lo ou reabra a instalação anterior com seu estado compatível. As mudanças do observador são privadas. O compilador distribuído e Make permanecem intactos.

A [auditoria](AUTHORITY.md) discrimina as regras Harbour presentes no código auxiliar e os testes diferenciais. A inspeção do debugger mostrou acesso a frames e o profiler fornece totais por símbolo. Nenhum dos dois basta para identificar o ambiente de uma chamada de bloco escapado. [Decisões e alternativas](DECISIONS.md).

## Identidade e propagação

Uma grafia identifica candidatos. Uma declaração tem arquivo, posição, escopo e geração. O compilador vincula o uso a uma declaração ou registra resolução ambiental. O slot contextualizado representa uma célula abstrata. A referência pode apontar a essa célula ou encaminhar a referência recebida. Ler um valor não transmite automaticamente o endereço da variável. A escrita por formal mantém origens anteriores possíveis e as dos demais formais que poderiam compartilhar destino. Uma atribuição direta a local conhecido substitui sua definição só no caminho visitado. Junções unem possibilidades. As lacunas de chamada permanecem explícitas.

Um sítio de alocação inclui rotina, ocorrência de chamada e offset. Chamadas distintas de Factory e Counter não se fundem. Repetições do mesmo sítio em laço ainda podem produzir várias instâncias. O ID não representa endereço em execução. A relação de conteúdo alcançável conserva o recipiente e não decide igualdade de índices. O ambiente de captura guarda holder, declaração e slot do compilador por contexto. Não há prova automática de que um envio dinâmico invoque aquele ambiente.

* [Referências](results/references.json). Um processo hbmk2 por variante compilou três PRGs com o frontend integrado. O índice adicional de A compilou três PRGs em três processos do observador, confirmados por execve em strace separado. Contagens excluem GCC e linker. C gerado idêntico e mesmo SHA do executável com gancho ligado ou desligado. A CLI apresenta cinco escritas com destino X, incluindo a inicialização. No primeiro Relay as duas escritas de Change atingem apenas os formais do intermediário. Nos demais, cada par tem o mesmo destino X. A ligação continua candidata nessa fixture sem prova ELF.
* [Agregados e ambiente](results/runtime.json). Shared produziu 9,1,1,8,7. A mutação de conteúdo de Touch aparece ligada à primeira fábrica. A substituição posterior de T por valor não troca a célula do chamador. UnknownAlias mantém duas origens e índice incerto. A prova de cópia e do setter é comportamental. Scopes produziu 6,3 para PRIVATE sem parâmetros sombreando PUBLIC e retorno, 1,2 para STATIC e 1,1,2 para THREAD STATIC. Campo declarado, MEMVAR e nome ambíguo produziram 11,12,11. A área foi de 1 para 2 por bloco e voltou a 1. DBF descartável em tmpfs.
* [Blocos](results/runtime.json). Dois contadores, cópia do primeiro, armazenamento em array e bloco estendido com bloco interno produziram 1,2,1,3. No controle cumulativo, MakeMixed inicializa nLocal em 40, soma a macro textual 2 + 3 e emite 45 e 50. O texto que tenta alcançar o local nValue produz NVALUE. A sessão testemunha o resultado, sem selecionar estaticamente o receptor.
* O prefixo linear da entrada antes do primeiro desvio, chamada ou fronteira sustenta mandatory no fluxo normal suportado. Os demais caminhos suportados são possible. branches registra uma testemunha de saltos, sem garantir predicados. unknown identifica lacunas. observed é usado nas sessões de VM. Na CLI, o campo numérico observed conta linhas da consulta. A ausência de escrita não certifica pureza. Early conserva dois retornos. Again, FlowMutual e FlowChain de doze passos assinalam context_budget com profundidade oito.

## Projeto e atualidade

O [recibo experimental](results/project.json) reúne Main, MyFunc, MyFunc1 e IndependentProfile pelo HBP, HBM e HBC de 8B, GNU ELF64 x86-64 com dois jobs. Os slots 1 das chamadas nos offsets 17 e 11 têm relocação 48 nos respectivos objetos. O controle confere os hashes, a tabela de símbolos, a extensão do objeto no mapa e o destino final dos dois slots. Cada sessão de execução registra o hash do mesmo produto. O efeito de escrita STATIC da folha no offset 11, slot 1, chega ao resumo do caminho através das duas seleções. A comparação direta com A confere chamada, posição e operação sem transferir a prova entre receitas. O primeiro elo que falta na CLI sem recibo é link_selection. Sem folha também aparece external_provider. Recibo do perfil errado foi recusado.

| Cenário | PRGs recompilados | Build incremental / limpo em ms | Resumos reutilizados por A | Controle |
|---|---:|---:|---:|---|
| Frio | 4 | 315,0 / 306,6 | 0 | Saída 22 |
| Quente | 0 | 3,9 / 299,4 | 3 | Mesmo conjunto de fatos |
| Edição um | 1 | 252,4 / 314,0 | 2 | Saída 23, mesma projeção de escrita |
| Edição dois | 1 | 273,0 / 358,9 | 2 | Saída 24, nova escrita STATIC |
| CH indireto | 4 | 316,9 / 322,6 | 3 | Mudou a unidade independente |
| Define alternativo | 4 | 302,4 / 309,5 | 0 | Fatos do outro perfil |
| Remoção | falha | ambos falharam | histórico | Falta HB_FUN_MYFUNC1 |
| Substituição | 4 | 307,1 / 308,7 | 2 | alternate.o, saída 25, sem a escrita anterior |

Cada tempo é uma amostra. Verificação e composição do recibo levaram de 19,7 a 26,8 ms adicionais. O controle sem proteção devolveu status zero e reteve o produto anterior nas duas edições com mtime igual e na remoção. O coordenador confere conteúdo de PRG e isola nova área de build quando muda CH, descritor, ferramenta hbmk2 ou perfil. A lista é fechada na fixture, com flags fixas e toolchain local constante. Na dúvida um CH invalida o build inteiro. A aquisição direta de A confere suas dependências separadamente. As sete comparações válidas conferiram hashes dos fatos por unidade, provedor e efeitos com rebuild limpo. A falha não publicou resultado corrente e manteve o último resumo válido como histórico. A solução não é um coordenador universal de projetos.

## Interface e custo

[Guia reproduzível](USAGE.md) com prompt, CLI e [fonte Harbour](../51-55-calls/client.prg). Protocolo aditivo hbci.effects v1, --name ou --id, --effect, --variable, --call-depth, --build, --snapshot, --expect-snapshot, --limit e --offset. Consultar path, branches, source, targets, origins, certainty e first_missing. A paginação fixa snapshot. Histórico preservou as linhas, inclusive no cliente. Edição ainda sem coleta produziu stale. A projeção comum de tests/passref.prg manteve 77 nós iguais em tipo, nome e offset. A descoberta independente tem [pergunta](DISCOVERY.md) e [gabarito separado](DISCOVERY-EXPECTED.md). A sessão aqui foi roteirizada.

[Oito pares alternados](results/effects.json) em processos novos com a mesma pergunta de sete escritas de Main, mesma evidência e 6.817 bytes de linhas idênticas. Medianas em ms. Houve concorrência com testes históricos. Não há base para atribuir a diferença à arquitetura.

| Estratégia | Processo | Construção | Composição | Filtro e página | Serialização repetida das linhas | RSS máximo KiB |
|---|---:|---:|---:|---:|---:|---:|
| Recalcular | 81,09 | 2,94 | 1,47 | 0,009 | 0,058 | 27.828 |
| Reusar três resumos | 79,20 | 3,03 | 1,44 | 0,009 | 0,059 | 27.972 |

A aproximação de inicialização com version teve mediana de 68,39 ms. O envelope completo variou de 14.450 a 14.451 bytes com a telemetria. A coleta inicial de sete unidades levou 217,05 ms de ponta a ponta. As somas internas de coleta, decodificação e persistência foram 10,59, 36,71 e 37,17 ms. A edição da folha até a resposta levou 257,28 ms, incluindo recusa por obsolescência e update de 101,73 ms. Uma unidade recolhida, dois resumos de três reaproveitados e projeção normalizada igual à aquisição limpa. Estado de teste com histórico e controle real de 705.249 bytes, incluindo 83.443 bytes de cache. A comparação é interna ao caminho híbrido. A matriz completa de troca de arquitetura de 8B não foi repetida.

## Regressão, falhas e reprodução

[Resultados por perfil](results/regression.json). As 18 receitas mantiveram paridade, inclusive duas rejeições intencionais. m19 62/62, RTL 74/74 elegíveis entre 112, Core 112/112. Na medição separada de chamadas no Core, frio 15.144,19 ms, quente 205,09 ms e 69.866.628 bytes. Contrib 74 descritores, 15 aceitos, 58 recusados e um excluído, com motivos individuais. O universo de 301 não foi usado como denominador. Passaram cinco grupos PP, quatro de revisão, seis semânticos, gc0–gc3, três envios e três HRBs, cinco mutações de evento recusadas, compatibilidade, reversão, distribuição, armazenamento, 12 consultas de adoção e recuperação. Calls, values, runtime, upgrade e os quatro modos novos passaram. As suítes foram executadas ao longo dos commits, com instalações intermediárias e a variante final nos controles de efeitos.

O [diário](PROGRESS.md) registra as primeiras falhas, inclusive troca concorrente de HEAD durante duas execuções. A repetição cumulativa completa com HEAD estável terminou com código zero. O mapa independente não integra o branch. Execução limitada a fixtures revisadas, com ambiente mínimo, unshare e bwrap nos novos ensaios de VM. Nenhum aplicativo indexado foi executado.

```bash
lab=experiments/upstream-intelligence/61-65-effects
for mode in references runtime project effects historical; do
    "$lab/reproduce.sh" "$mode"
done
```

## Mudança, riscos e continuidade

O Ciclo 9 acrescenta consulta conservadora de efeitos, integração diferencial de referências e provas experimentais de atualidade e seleção no mesmo produto. A [dívida](DEBT.md) concentra os riscos em alias de heap, opcodes incompletos, correlação de sessões, custo de recomposição e dependências de build reais. Recomenda-se manter A como referência, o overlay opcional e a composição externa. As etapas restantes devem preservar essas fronteiras antes de permitir qualquer edição. Execução encerrada na etapa 65.
