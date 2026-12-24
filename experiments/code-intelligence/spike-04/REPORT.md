# Piloto técnico · Spike 04

A apresentação causal reduziu em **7.951 bytes (18,2%)** o total de
requisições e respostas da reprodução ao vivo, antes de pedidos
adicionais. No controle curto, recuperar uma resposta completa já
custou mais que usar JSONL integral. A comparação de decisões do Codex
aguarda as duas sessões independentes.

## Base e controles

Checkout de referência `aad1d7870ff624c81cc281102aa2d38249daba48`.
Build privado do compilador `d91a5b913ce46a6aa37274e9e31f2e374cfb1f02`,
Linux x86-64 7.0.0-44-generic, GCC 13.3.0, Bison 3.8.2, Python 3.12.3.
Reprodução com `JOBS=12`, `HB_REBUILD_PARSER=yes`,
`HB_BUILD_CONTRIBS=no` e `HB_BUILD_DYN=no`. Os 5.033 testes `hbtest`
passaram, assim como as suítes de snapshots, edições rejeitadas,
análise incremental versus análise limpa e fronteiras JSONL.

O oráculo histórico recuperou **14/14** usos com B (nove vínculos,
cinco candidatos exatos). C ficou como controle da chamada composta,
com vínculo adicional demonstrado, e integrou o replay de sua sessão
histórica na íntegra. O controle inverteu a ordem de expansão com
paridade nativa no recorte do Spike 03.
[Totais da regressão](results/regression.json) · [Revisão do Spike 03](../spike-03/REVIEW.md)

## Replay e bytes

Comparei o JSON completo de cada registro pela ordem de publicação,
reassociando caminhos, snapshots e cursores. Foram **47/47** respostas
iguais após essa substituição, incluindo as 19 históricas, 14 extras B e
14 extras C. O recorte inclui páginas truncadas, âncora de outra versão,
cursor inválido, edição com bytes divergentes, sobreposição, entrada
malformada, finitude numérica, leitura pós-liberação e recuperação do
snapshot íntegro. O diagnóstico E0020 distingue a edição inválida da
versão base. O controle W0032 mantém o aviso no perfil correspondente.

| Registros | Requisições | Respostas integrais | Respostas compactas expostas | Campos omitidos | Total integral | Total compacto | Total em lote Spike 03 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Arquivo normalizado (47) | 4.420 | 37.323 | 29.936 | 5.188 | 41.743 | 34.356 | 28.254 |
| Replay ao vivo (47) | 4.934 | 38.727 | 30.776 | 5.752 | 43.661 | 35.710 | 29.715 |

Bytes UTF-8 incluindo newline. O transporte integral é o JSONL entre o
cliente de replay e o processo original. Para o compacto, a tabela aplica
o mesmo adaptador usado pela CLI às respostas ao vivo e soma a saída
que chegaria ao shell. O adaptador roda no mesmo processo que a API,
portanto não há transmissão integral intermediária quando se usa a
CLI compacta. Campos omitidos foram medidos pela diferença entre
serializações densas, descontado o handle. A economia total inclui
também a densificação do JSON e o custo do handle.

`byte_count` reproduziu exatamente **41.743 / 28.254** com os arquivos
normalizados. Os totais ao vivo do relatório anterior foram 43.809 /
29.800. O replay atual produz IDs e caminhos de área de trabalho novos,
inclusive o caminho da cópia com avisos. O comparador exige igualdade
estrutural após substituir esses identificadores. O lote usa
referências a objetos escolhidos com acesso às respostas futuras.
[Contagens por sessão](results/pilot.json) · [Implementação](pilot.py)

## Causalidade e recuperação

Cada resumo mantém origem física, fragmentos, perfis, snapshots, escopo,
validade, contagens, candidatos e alvos confirmados, emissão, limites
dinâmicos, cobertura parcial, erros e paginação quando retornados pela
API. A apresentação guarda opções, includes, revisão, metadados técnicos
e campos de evidência bruta para recuperação. Módulos e opções só
permitem conclusões no perfil observado. O resumo tem um handle legível e
dispensa reconstruir tabelas. Ao comparar todos os prefixos das três
sessões, remover ou substituir o futuro preservou os resumos do prefixo.

Os controles verificaram um candidato exato ainda marcado como
`candidate` e com emissão desconhecida, os intervalos e truncamento da
página e a presença do diagnóstico no resumo inválido. Recuperar a
resposta de diagnóstico voltou a expor o HRB e demais metadados
(75 bytes de pedido + 635 de resposta). Versão cruzada, liberação,
troca de sessão e limite de retenção rejeitaram o handle. Durante
a validação, a sonda herdada escreveu `trace.hrb` na pasta de
ferramentas. O adaptador passou a direcionar essa sonda à área
temporária da sessão e a verificação por hashes passou.

## Consultas curtas e repetição

| Cenário ao vivo | Pedidos | Respostas integrais | Respostas compactas | Compacto com uma recuperação¹ |
| --- | ---: | ---: | ---: | ---: |
| Abertura, uma página detalhada e edição | 332 | 4.091 | 3.062 | 5.839 |
| Abertura, oito páginas repetidas e edição | 1.159 | 24.630 | 18.919 | 21.696 |

¹ Respostas compactas mais 75 bytes do pedido extra e 2.702 da resposta
recuperada. Some os pedidos comuns para comparar o custo completo.
Uma recuperação após cada página repetida custaria mais que o integral.
A inicialização incluiu subprocesso e snapshot novo (~71–86 ms);
na sessão aquecida as consultas ficaram abaixo de 0,5 ms e a edição
reconstruiu apenas `app.prg` (~11–15 ms). São medidas locais, sem
limpar o cache do sistema operacional. A perda da sessão exige nova
abertura e reexecução dos overlays úteis, com os custos dessas operações.

No controle textual, `rg -n 'FUNCTION Medida' oficina.prg` localizou a
declaração com 20 bytes de saída e 1,8 ms, dado um arquivo e uma grafia
conhecidos. A CLI compacta abriu o HBP e recuperou a âncora e o total de
referências em 1.504 bytes de resposta, com 255 bytes de pedido, ~59 ms
para iniciar e ~0,17 ms para consultar. O JSONL integral expôs 1.800 bytes
com os mesmos pedidos. O controle mede localização textual com alvo
conhecido e uma pergunta semântica ligeiramente mais ampla para a API.
A comparação de ponta a ponta com agentes ainda é necessária.

O HBP versionado `tests/ast/hooks/project/example.hbp` abriu como
snapshot válido no perfil padrão em cópia privada, com `app.prg`,
`leftside.prg`, `rightside.prg` e `service.prg`. O protótipo usa
observação de módulos Harbour em um HBP autocontido. Manutenção de C
exige evidência do compilador e das regras de build de C, inclusive
macros e despacho, além da inspeção de integração PRG/C quando aplicável.
[HBP](../../../tests/ast/hooks/project/example.hbp)

## Pacotes e transferência

A semente 4137 permuta a ordem dos seis pares e alterna a atribuição
dos membros nessa ordem. Cada braço recebeu seis projetos. O modo
econômico usa localização simples e CH por perfil, com orientação
invertida entre esses dois pares. Validei os 12 projetos com build e
execução, os dois perfis, a duplicação em PPO, a ausência e o retorno
da emissão em C gerado, e falha e reparo da chamada dinâmica após
renomeação em cópia privada. O pacote B executou abertura, posição,
referências, edição simulada, recuperação e liberação nos seis
projetos. A conferência de arquivos antes e depois verificou a
separação dos braços e a ausência de alterações nos pacotes.
[Validação](results/validation.json)

O avaliador aceitou os fatos corretos e identificou inversão de escopo
e perfil, emissão falsa, contagem de tipo incorreto, segurança falsa
com risco omitido e tarefa ausente. A rubrica separa prova do vínculo,
limites e impacto. Esta sessão criou e verificou o gabarito, portanto
teve acesso às respostas.
[Controles do avaliador](results/evaluator.json) · [Rubrica](PROMPT-AVALIACAO.txt)

Os resultados técnicos são condicionais. H1 tem redução de texto sem
recuperação, com contraexemplo quando a sessão curta exige a resposta
completa. H2 tem controles de perfil e módulo, mas o trabalho do agente
ainda precisa ser medido. H3 tem um caso de busca textual mais econômica,
com alvo conhecido. Os pares são aproximadamente equivalentes por
construção. Diferenças de redação, ordenação, experiência do agente e
aprendizado na sessão podem influenciar a comparação de dois braços.
Oportunidade de acesso a gabarito ou ao braço oposto depende do isolamento
real configurado por Diego. Não houve observação de tokens, créditos,
modelo, esforço ou velocidade declarados pelo operador neste piloto.
[Comandos de reprodução e modo econômico](README.md)
