# HBCI · N2B · Prévia instalada no recorte direto

**Mínimo operacional entregue** em HBCI 0.10.0, ABI 12. O comando
`rename-preview` recebe projeto, perfil, posição ou ID vigente e novo
nome. Entrega JSON com diff unificado ou recusa. O cliente Harbour
distribuído chama o mesmo executável. A consulta não aplica mudanças.
[Guia de operação](../hbci/RENAME-PREVIEW.md) · [Decisões](DECISIONS.md) ·
[Critérios prévios](ACCEPTANCE.md) · [Pergunta separada](RESERVED.md).

Base 740374a9c1f1b4dddeee8478ba2a4fb1c96702f4 confirmada no origin,
descendente de 6826173eb5. SPIKE anterior e SPEC de N2 compartilham
da0e4a754fadfb2a518cdab5aaa804ee8196f07e. A partir de 700c0e0229
as duas especificações N2B compartilham 07c229f232c9a9c94d3124e48c924d355c67315e.
Mantida inclusive a linha vazia final sinalizada por git diff --check
no novo arquivo. Modelo, esforço e velocidade desconhecidos. Sem
subagentes ou revisão cega externa.

## Resultado por etapa

|Etapa|Resultado verificado|
|---|---|
|B1|Pacote ABI 11 limpo, oito declarações por perfil em -w1 e -w3. Retained 1, Missing 0, Folded 0, Enumerator 0. SwapLinks trocou 327 e 339 nos usos 362 e 375. Define passou de zero a duas expansões. A ação antiga recusou.|
|B2|No probe do pacote novo, Enumerator passou a 1 nos dois perfis, com paridade de emissão. A trilha de prévia registrou a obrigação antes da expressão e o descarte ainda no redutor. Ambos os ramos eliminados foram exercitados em casos separados.|
|B3|Implementação inicial fixada em ef19d8a5b4e935d1e37002a7d639027cb9bcf5a9. Compilação oficial e observada no baseline, neutra e candidata, com validação de bytes, receita, dependências e relação inteira de ocorrências.|
|B4|Após a primeira rodada corrigi o diagnóstico vazio de captura, o detalhe da divergência e a rejeição de token compartilhado. Pacote final fixado em 48512fbd534fa95c6be9b5f0c454f2a4a1bd6f0a antes de novas sementes. Quatro positivos, 21 recusas verificadas e testes adicionais abaixo.|
|B5|Instalação limpa, atualização e reversão, controles 12B e N1, cliente, distribuição e regressões executados. Duas expectativas antigas de classes e a igualdade lexical antiga continuam incompatíveis. As suites originais foram mantidas.|

## Evidências auditáveis

[Respostas reais e entradas sintéticas](results/preview.json). O oráculo
gera as duas rotinas independentemente das respostas e mantém os bytes
esperados fora do namespace de consulta. O processo vê apenas o prefixo
testado e a área de trabalho sintética em /tmp. A árvore de experimentos
está oculta. Foram comparados os hashes de todos os arquivos dessa área
antes e depois das consultas, incluindo índice e produtos. O patch foi
aplicado por GNU patch com `--binary --fuzz=0` a outra entrada descartável.
A comparação integral cobriu CRLF, strings, comentários, UTF-8 antes dos
usos, dois usos por linha e os homônimos intactos na segunda rotina.

|Perfil|Alvo|Intervalos editados|Tempo da prévia em ms|
|---|---|---:|---:|
|-w1|parâmetro por posição|4|47,692|
|-w1|LOCAL por ID|3|48,452|
|-w3|parâmetro por posição|4|47,365|
|-w3|LOCAL por ID|3|49,277|

Uma amostra por consulta, sem inicialização do processo ou indexação.
São seis processos de compilação por prévia aceita. Cada unidade fechou
14 obrigações. Os quatro diffs do cliente coincidiram com os da CLI.
Outro ensaio limpo com novos nomes pelo lançador curto levou de 46,655 a
47,978 ms. No ensaio N1 de 8 declarações em cada perfil, indexação inicial
de 118,907 ms e consulta de tipo de 73,306 ms. O campo histórico abi11
desse script designa o segundo prefixo, agora ABI 12.

- Em `swap_input` os dois usos foram permutados mantendo largura, papel
  e quantidade. Em `swap`, o uso [188,197) deveria apontar a [42,51)
  e passou a apontar a [75,84). O comparador recusou. A mutação de dono
  também alterou a relação física.
- Em `loss`, `binding` e `discard_loss` o produtor omitiu um registro antes
  do fechamento. As somas de transporte estavam corretas. Divergiram os
  contadores de obligation, bind e eliminated. Sem o observador inteiro
  sobraram dez expressões sem resolução. A remoção do selo foi recusada.
- `no_candidate` substituiu a candidata pela neutra, causando divergência
  de intervalos. `no_candidate_receipt` repetiu o recibo, recusado como
  recompilação independente ausente. Alterações de PRG, CH e perfil após
  o baseline foram detectadas. Colisão, injeção, truncamento, mudança
  de PP, macro, captura, ID obsoleto e descarte não liberaram diff.
- [Caminhos nativos](results/paths.jsonl). DoArgument e RefArgument
  emitiram A. DO WITH permitiu prévia. Na chamada com @, o nome da
  função ficou sem exclusão provada. A duplicação produziu dois vínculos
  e a fusão produziu join. Ambas recusadas. Missing permitiu mudar só a
  declaração e o teste isolado de FOR EACH mudou declaração e enumerador.
- [Alcance real](results/real.jsonl). Alert e ADir tiveram respectivamente
  85 e 65 referências no índice, com seis e duas dependências. Recusa de
  ambas as prévias por expansão ou origem composta de PP. Hash intacto,
  sem executar aplicações reais.

## Compatibilidade e reprodução

Core oficial 4b1fbdf964b8520ccd3a03d710512e50df682f53. SHA-256 da
referência d428e5fcca0e78523e582548a754a76112e60cd597726ec3fc1afcd6c4f9593f,
observado 51e756c2528d901975e1db789e2475cd9c68fd21c0bae62f6650ac2984ea3cd3,
instrumento 40aacff075e76458bfb4095d7bb5c713f455155385b36455963c6f32b07d12fe.
Release 3ee8c176b5428be37fd4727e. Atualizado prefixo 60ce8560701b3b8cf9447e1a,
índice anterior recusado como stale, reativado o release anterior com
resposta de symbols idêntica exceto query_ms. O protocolo do índice
usa identidade do release, receita e ABI. Não há tradução de evidências
obsoletas. A ação antiga continua em authority.rebinding.

N1 passou com fonte válida em dois níveis e inválida nas três variantes
oficial, desligada e ligada. O controle histórico de adulteração mudou
somente o número de partida de 11 para 12 em /tmp. Supressão, omissão,
ID e ABI adulterados, conflito em CH, HBP e cliente exercitados. Sete
negativas no congelamento histórico ABI 10, seis na autoridade instalada.
Inventário e consumidores revisados sem reativar as réplicas expiradas.

Nas ABIs 10, 11 e 12, regression.py parou em classes de tgetlist e
runtime_link.py em next_candidate_offset. Na ABI 12, M19 62/62, Core
112/112 e RTL 74/74 antes da asserção. Em montagens separadas, isolando
somente as dependências antigas de classes, passaram controles posteriores
de link, histórico, integridade, desinstalação, receita híbrida e cinco
mutações de traço da VM em fixtures. A comparação histórica original de
projeção lexical parou em real-gc0. No ensaio separado, paridade de
status, stdout, stderr e produtos nas 18 receitas, duas inválidas.
Nas 16 válidas, sem perdas, quatro arestas A adicionais em FOR EACH,
dirscan.prg 57, 91, 121 e menuto.prg 305. Não há igualdade lexical total.

PP 26–30, posição reservada, paridade e pragmas passaram. Lote de 74
descritores com 226/226 elegíveis aceitos. Armazenamento, proveniência
e distribuição passaram. Adoção 11/12, pendente o registro de GetReadVar.

```bash
lab=experiments/upstream-intelligence/native-rename-b
bash "$lab/reproduce.sh" preview
bash "$lab/reproduce.sh"
```

O primeiro comando foi repetido em área limpa. A validação completa
foi executada por componentes. O segundo comando reúne os componentes
e verifica as divergências conhecidas. Use o checkout atual com o Core
construído, hbmk2, bibliotecas de teste, GCC, Bison, Python, bwrap e patch.
Cada execução imprime a área privada de resultados.

## Limites e encerramento

A entrega passa da observação incompleta à prévia restrita ao perfil
direto e à unidade cuja cobertura fecha. A confiança depende da instalação
e do frontend oficial. As revalidações não constituem bloqueio transacional
contra um terceiro que adultere simultaneamente todos os insumos e provas.
A revisão humana permanece necessária. Recomendo conservar recusas até
existir prova de origem e exclusão para mais produções e perfis. A entrega
termina em B5. N3 e 91–95 permanecem suspensas.
