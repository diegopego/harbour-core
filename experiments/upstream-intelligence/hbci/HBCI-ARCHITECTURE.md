# Direção arquitetural do HBCI

Diego, proprietário do projeto, propõe analisabilidade gradual e opcional
para Harbour, com tipos explícitos, contratos e fronteiras confiáveis.

- Preservar retrocompatibilidade integral com extensões desabilitadas e
  ativá-las opcionalmente por flags.
- Permitir declarações explícitas de tipos e verificação explícita de
  compatibilidade. Inferir automaticamente declarações de tipos fica fora
  dos objetivos do projeto.
- Investigar fluxo interprocedural de valores e contratos explícitos de
  efeitos e fronteiras confiáveis. Rastrear a origem e a validade de cada
  premissa.
- Distinguir prova estática, observação de execução, premissa declarada
  pelo programador e capacidade sem suporte.
- Tratar compilador, pré-processador, macrocompilador e VM oficiais como
  fontes autorizadas sobre a linguagem. Ferramentas auxiliares podem
  transportar, validar, armazenar e consultar evidências.
- Manter gramática e semântica no Harbour oficial. Usar busca textual
  para descoberta e inspeção, com prova semântica proveniente de evidência
  autorizada.

O ciclo 5 trata de distribuição, desempenho e adoção. Sintaxe, sistemas de
tipos, contratos e flags de linguagem ficam para ciclos futuros.

## Decisão de Diego após 8B

Fechamento em 9a43d6ce7b02ccb08bf6a0ad23f38eb1df8eeab7. Transição híbrida progressiva e reversível. A (0.8.0, 37ca197f380ec376ba3cae009e69be593e02efa0) continua referência operacional e de cobertura. Integrar seletivamente de B fatos locais onde o compilador os estabelece, via observação de leitura por contexto. Experimentar resumos de C, composição de projeto e invalidação fora do frontend. Tratar hbmk2 como coordenador de primeira classe e preservar Make.

Descartadas nesta revisão a substituição integral de A (lacunas em Alert e ramos), a promoção do interpretador linear e a seleção por unicidade (60C demonstrou uma prova mais forte em ELF). Reconsiderar com paridade diferencial em perfis e projetos reais, metadados oficiais de emissão e dependências, custos comparáveis e reversão testada. Linguagem definitiva, retirada de Python, serviços persistentes e plugins mutáveis seguem abertos. Efeitos observáveis e premissas rastreáveis integram a proposta de Diego. Não inferir assinaturas de retorno ausentes.

## Decisão permanente de Diego ao encerrar o Ciclo 12

Conhecimento léxico, sintático ou semântico do Harbour implementado independentemente e sujeito a divergência em relação ao compilador, PP, macrocompilador ou VM oficiais só é admissível em experimentos temporários de viabilidade. Isso inclui validade e normalização de identificadores, resolução, comportamento de opcodes e efeitos sobre a pilha. A restrição vale também para código integrado ao processo do compilador.

Reutilizar a implementação oficial ou uma fonte única compartilhada. Quando um experimento autorizado depender de duplicação, identificá-la como temporária, registrar a autoridade, os consumidores e os limites da evidência. Manter os resultados existentes e evitar ampliar essas dependências. É legítimo derivar relações sobre fatos oficiais preservando origem, hipóteses e lacunas. Uma derivação que precise decidir novamente uma regra da linguagem continua sujeita à restrição.

O [inventário do Ciclo 12](../76-80-diagnostics/REPORT.md#autoridade-semântica-e-risco-de-drift) registra as dependências encontradas. A auditoria sistemática e a eliminação das duplicações ficam reservadas ao Ciclo 12B, mediante autorização própria.

## HBCI · decisão permanente de Diego

Não introduza nem amplie réplicas de regras léxicas, sintáticas ou semânticas do Harbour, inclusive em C, PRG, geradores e dados. Use a implementação oficial, fatos diretos ou fonte única compartilhada. Experimentos temporários exigem escopo, prazo e isolamento. Após 80E só reproduza réplicas herdadas como histórico. Revise inventário e consumidores de 80a-80e-authority em cada mudança. Diferencial não confere autoridade.

## Encerramento experimental de 80E

O [registro por consumidor](../80a-80e-authority/rules.json) e o [relatório diferencial](../80a-80e-authority/REPORT.md) delimitam o que restou operacional em A. A ABI 10 preserva decisões observadas e retira dependências de simulação. O ensaio é parcial. Diego ainda precisa decidir sobre uma eventual fonte compartilhada de transferências e registro. Nenhuma escolha de extensão, linguagem ou serviço foi feita.

## S3 · Evidência de construção

Para certificar um fato, siga a proveniência até o produtor, inclusive
descoberta, filtros, vetos, caches e dependências indiretas. Não use
mensagens humanas, dumps, trace de console, tabelas de apresentação
ou cabeçalhos de mapas para decidir sucesso, cobertura ou semântica.
Mudar o transporte para JSON não muda a autoridade. Exija contrato,
versão e escopo dos canais estruturados. Não replique decisões de
hbmk2, GCC, ld ou carregador. Separe plano, execução da ferramenta,
seleção no produto, origem física e execução do aplicativo.

Em S3 somente o perfil explícito de eventos e a resposta de produto
v3 admitem a seleção no recorte documentado. Verifique a referência
externa, teste a perda de cada testemunho e preserve controles
positivos em projetos originais. Planos antigos e recibos N6/N7
não certificam o link. Mantenha a revisão de autoridade e o commit
exclusivo do recibo. N8, 91–95, inferência, despacho certificado e
edição automática continuam suspensos.
