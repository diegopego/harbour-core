# HBCI · Entrega nativa 1

A instalação privada HBCI 0.9.0, ABI 11, consultou parâmetros formais e
LOCAL de PRGs novos. A resposta vem de um evento emitido pelo compilador
quando registra a declaração. A CLI devolve `explicit`, `absent`,
`unknown` ou `conflict`. O cliente Harbour consulta o mesmo índice
em processo separado. O [guia de uso](USAGE.md) inclui instalação,
perfil direto e hbmk2, posição em bytes, ID e reversão.

Configuração declarada por Diego, GPT-6.3 Astra, Medium, Standard,
sem subagentes. Checkout base
`573e372b998048645ce3a433fbb1fe46ee979615`. Especificação idêntica
na raiz e no arquivo histórico desde o primeiro commit `08a5ad9207`.
Implementação fixada em `391b9eef8276dacfee46f0040e14ca8a94fe5110`
antes das sementes de validação. As etapas 91–95 estão suspensas no
plano ativo.

|Etapa|Estado|Evidência|
|---|---|---|
|E1|Feito|Nome, escopo e tipo adulterados individualmente e em conjunto mantiveram o ID oficial histórico. Ao permutar rótulos, a alegada contradição acompanhou o nome do caso. O leitor antigo repetiu um resultado inventado de uma matriz sem PRG. A CLI ABI 10 recusou o comando novo.|
|E2|Feito|O lexer e o parser do Core atestaram tipo presente ou produção vazia. A sonda ligou a evidência ao ID de inserção efetivo em -w1 e -w3.|
|E3|Feito|CLI instalada por posição e ID, receita HBP e cliente Harbour com caminho de projeto informado no momento de uso. Edição de PRG, CH, receita ou perfil invalidou a resposta velha.|
|E4|Feito no protocolo fixado|Duas sementes geraram nomes e posições inéditos. Cobertura de homônimos, mesma linha, multibyte, comentário falso, ANYTYPE explícito, array dimensionado, remoção de AS, posição movida, dono alterado, CH e Core real. Conflito em posição física compartilhada. ID e ABI adulterados foram recusados. Perda de evento deixou `unknown`, inclusive no build de controle com índice limpo.|
|E5|Parcial quanto às suítes históricas e revisão externa|Congelamento, medidas, uso, testes de instalação e reversão completos. Duas suítes antigas param nos mesmos bloqueios de classes na ABI 10 e na ABI 11. A pergunta reservada fica disponível para outro revisor.|

## Evidência e paridade

A interface recebe raiz, estado, perfil e posição física ou ID emitido.
O nome, o dono, a categoria e o intervalo do identificador acompanham
o ID nativo. O tipo é a produção observada, com nome do token
proveniente dos códigos Bison gerados e valor de `HB_VARTYPE`. Os
extremos físicos e expandidos disponíveis vêm da trilha PP observada.
O índice liga esses dados à receita, ao binário e à geração atuais.
A [descrição nativa](NATIVE.md) detalha o overlay, os valores padrão
internos e os limites da origem. [Errata das etapas 87 e 89](ERRATA.md).

O Core oficial fixado é `4b1fbdf964b8520ccd3a03d710512e50df682f53`.
Nesta construção privada, referências oficiais ABI 10 e ABI 11 deram
o mesmo SHA-256
`d428e5fcca0e78523e582548a754a76112e60cd597726ec3fc1afcd6c4f9593f`.
O instrumento ABI 11 teve SHA-256
`dcd68bd886522ac6019ed46a3d6e7b4790b9e11f77a96184fa6600799b8633e7`
e seu compilador
`056a9c6e69c8dcf0b334c7667dcdb0fcee87377ddb947ff3500e032e538beb1c`.
A ABI 10 anterior tinha release `f60db4754ea6fe9b82bd5b38`. O
instalador reativou esse release no mesmo prefixo após a rejeição de
um manifesto ABI 10 em uma instalação ABI 11.

A variante oficial e a instrumentada desligada e ligada tiveram
status, diagnósticos e produtos idênticos em -w1, -w3 e fonte
inválido. As 18 receitas históricas passaram na comparação de
paridade e de projeção lexical do observador. O inventário 12B,
suas sete recusas e a verificação de tamanho foram exercitados com
os consumidores da ABI 10 congelada. O teste da autoridade instalada
recusou enumeração incompleta, truncamento e alterações do manifesto.
A variante ABI 11 preservou os bloqueios de módulos retirados.

- Core 112/112 em ambas as ABIs. RTL Make 74/74 coletadas e 74/74
  reaproveitadas em ABI 11.
- PP 26–30, posição reservada, paridade de emissão e pragmas passaram.
  Lote hbmk2 contrib 74 descritores, 226/226 PRGs elegíveis aceitos.
- A sonda VM em fixtures isoladas manteve stdout, resultados dos três
  envios e as evidências dos programas virtuais HRB em ambas as ABIs.
- Integridade do armazenamento, distribuição e inventário reproduzível
  passaram. Adoção 11/12, com a lacuna conhecida de GetReadVar.
- `regression.py` e `runtime_link.py` ainda esperam resultados de
  classes ou candidatos que a instalação bloqueia. As duas falhas
  foram reproduzidas na ABI 10. A versão direta de `cumulative.py`
  requer o adaptador instalado. O lançador de paridade de 12B exerceu
  as 18 receitas com esse adaptador.

Sementes `137650013` e `137650031`. Um oráculo separado calcula as
posições e as expectativas apenas no ensaio. O HBCI recebe o PRG, CH
e receita, com os resultados de 86–90 e suas anotações ocultados
por montagem privada. Uma anotação e matriz falsas no projeto foram
ignoradas. A [pergunta reservada](RESERVED.md) é para outra pessoa
ou sessão. A concordância CLI/Harbour comprova interoperabilidade.

## Medidas

Amostras por processo em Linux, sem estimativa de percentis. No PRG
idêntico da semente 137650031, coleta com compilação em 1,620 ms
na ABI 10 e 1,244 ms na ABI 11, com fluxo de 8569 e 9526 bytes.
Atualização inicial de 121,109 e 121,206 ms. A consulta comum
`symbols` levou 72,069 e 72,077 ms. A primeira consulta
`declared-type` levou 79,809 ms em ABI 11. A carga Core 112 levou
17,43 s e 16,15 s a frio, e 279 ms e 197 ms com reaproveitamento.
Essas amostras isoladas medem cargas equivalentes, com variação
de execução. Tokens e créditos indisponíveis.

O [reprodutor](reproduce.sh) faz instalações separadas, congela a
base histórica, gera casos após a implementação e isola os controles
em `/tmp`. O programa analisado é compilado para coleta, sem ser executado.
