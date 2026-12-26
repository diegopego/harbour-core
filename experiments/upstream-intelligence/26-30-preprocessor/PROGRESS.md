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
