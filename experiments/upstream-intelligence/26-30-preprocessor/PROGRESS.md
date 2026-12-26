# Progresso · Ciclo 2

Configuração declarada pelo operador: GPT-6.2 Sol, Medium, Standard, sem subagentes.

Base local e remota confirmadas em 057e5291fcbcbbc1d7535937130f6ce1f75e6078.
Índice inicial limpo, sem AGENTS.md aplicável e com artefatos de build ignorados.
HBCI-CONSOLIDACAO.md apareceu na raiz após a primeira inspeção e foi lido integralmente.

## 26 · Abertura

Pergunta: qual abertura de CH pertence a qual cadeia e perfil?
Dependências: eventos físicos e candidatos ausentes do PP oficial.
Controles: hbnf, hbmisc e homônimos em dois includes privados, com abertura repetida.
Conclusão: ordem, ancestralidade, criação prioritária, remoção e inversão verificadas.

Resultado: **demonstrada**. A CLI instalada confirmou a abertura repetida,
a busca ausente em a/, o aparecimento prioritário, remoção, inversão e
isolamento do outro perfil. Hbnf e hbmisc abriram CHs em receitas oficiais.
Reprodução: `./experiments/upstream-intelligence/26-30-preprocessor/reproduce.sh 26`.
Próxima ação: registrar identidades de regra e transições no próprio PP.

## 27 · Abertura

Anterior: 5f83c5f530. Pergunta: qual instância realmente participa de
cada expansão? Dependências: seleção, mutação e remoção oficiais de
regras. Controles: PICK redefinido e removido, uso real de regras em
hbclass.ch e confronto PPO/PPT. Conclusão: linha do tempo com identidade
distinta a cada mutação e sem associação por grafia global.

Resultado: **demonstrada**. PICK ativou instâncias diferentes nas linhas
3 e 5, com redefinição na 4 e remoção na 6. O PPO preservou PICK() após
a remoção e o PPT confirmou as substituições Alpha e Beta. A regra CLASS
de hbclass.ch apareceu em uso real no tests/cls.prg. O primeiro controle
de CLASS omitiu -I include e registrou F0029. Repetido com receita
explícita. Reprodução: `./experiments/upstream-intelligence/26-30-preprocessor/reproduce.sh 27`.
Próxima ação: acompanhar os resultados das expansões até o compilador.

## 28 · Abertura

Anterior: 6b841cc59b. Pergunta: quais expansões produzem uma decisão de
chamada, e quando sua origem física pode ser recuperada? Dependências:
clones de marcadores, substituição e concatenação do PP oficial, callback
de símbolo do compilador. Controles: saída e LOCAL com ft_GCD, condicionais,
retornos, argumentos, blocos, regras CH, traduções, encadeamento,
concatenação e duplicação. Conclusão: ligação nativa e trilha navegáveis
com contagens físicas conservadoras.

Resultado: **demonstrada**. A regressão instalada confirmou oito
posições físicas de ft_GCD. O clone do marcador regular perdia o
vínculo físico quando era envolvido pela substituição da regra de
saída. A trilha agora segue cópia e expansão, promove o token capturado
quando único e mantém dois eventos sem posição para DOUBLE. Três QOut
gerados ficaram sem intervalo único. A concatenação em cadeia chegou
à função STATIC GeneratedCall com alvo nativo. Reprodução:
`./experiments/upstream-intelligence/26-30-preprocessor/reproduce.sh 28`.
Próxima ação: navegação inversa por definição física e comparação de snapshots.

## 29 · Abertura

Anterior: 299d09f0d7. Pergunta: quem inclui o CH, quem expande a regra
selecionada e quais chamadas o compilador associou à expansão?
Dependências: árvores de aberturas, DAG de origem, snapshots e paginação.
Controles: duas unidades ativas, uma inativa, dois perfis, edição da
regra em arquivo privado e consulta histórica. Conclusão: percurso
da chamada à regra com evidência explícita, impacto possível e
mudanças observadas distinguíveis.

Resultado: **demonstrada**. Três inclusões, duas expansões e duas
chamadas no perfil padrão. No alternativo, o define ativou a terceira
expansão. Após editar o CH, todos os três dependentes ficaram stale
pelo digest do CH, e recolheram. Somente as duas chamadas do ramo
ativo mudaram. O snapshot anterior devolveu as mesmas linhas, e o
pin de paginação recusou o novo snapshot com exit 3. Reprodução:
`./experiments/upstream-intelligence/26-30-preprocessor/reproduce.sh 29`.
Próxima ação: validação independente, paridade da diretiva gc e lote.

## 30 · Abertura

Anterior: 799da4f0fa. Pergunta: há paridade, coordenadas em bytes,
consultas paginadas e comparação reproduzível após os ajustes da Astra?
Dependências: compilador de referência, toolchain local e CLI instalada
em prefixos privados. Controles: contrib/hbmlzo, uma unidade de utils/hbtest
ainda sem ensaio dedicado, tests/clsicast, CRLF/LF/UTF-8/tabs, encqp,
lote contrib e regressões do Marco 20 e Ciclo 1. Conclusão: primeira
tentativa reservada preservada, regressões e duas áreas limpas,
limites e comparação pública.

Resultado: **demonstrada no recorte Linux/GCC**. Duas áreas limpas
reproduziram as projeções 26–30. O teste de 240 ocorrências paginou em
sete itens. A primeira tentativa reservada aceitou rt_class, clsicast
e showtime e registrou a recusa de receita do hbmlzo. Uma chamada
__clsLockDef de clsicast chegou à regra CLASS de hbclass.ch:233.
A paridade foi comprovada com o observador ligado, desligado e o
compilador de referência. Na primeira tentativa de encqp, o compilador
escreveu a pasta de destino nos diagnósticos. Após normalizar somente
esse diretório, produtos, status e diagnósticos conferiram. A paridade
continuou exigida para as transições do fonte. O primeiro controle
CRLF expôs abstenção para toda linha com CR. A coleta atual confirma
os bytes em CRLF e se abstém quando um CR interior é removido pelo PP.

O lote inicial tinha 14 aceitos em 74 e 146 em 301 PRGs. A execução
sem oferta adicional chegou a 15 e 163. Com seis HBCs oferecidos
explicitamente, chegou a 18 e 226. O Core manteve 112 aceites e as
quatro contagens de símbolos, escopos, referências locais e capturas.
As relações físicas passaram de 6.289 a 6.464. Passaram os oráculos
22 a 25, a reserva anterior, o oráculo operacional e a linha histórica.
Reprodução e resultados nos arquivos `30*.json`. Próxima ação:
consolidar relatório, verificar os caminhos e publicar o branch.

## Fechamento

A etapa 30 está em d20ca462e6. O roteiro publicado foi executado como
escrito e emitiu seis respostas JSON válidas. O percurso encontrou
hbclass.ch:233 e a inversa paginada contabilizou 23 linhas de evidência, incluindo dez tomadas de referência.
O plano diretor e as fontes oficiais conferiram com a base.
A especificação ativa e SPEC.md conferiram byte a byte.
