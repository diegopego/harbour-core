# Reprodução do Spike 02

Leia o [relatório](REPORT.md) e o [protocolo](EXPERIMENTS.md). Em Linux/GCC,
com Git, Make, Bison, M4, GNU time e Python 3 disponíveis, rode
`./experiments/code-intelligence/spike-02/reproduce.sh` a partir do checkout
do fork. O script baixa o controle público em um diretório temporário. Para
reusar uma cópia local do histórico upstream, passe seu caminho como
primeiro argumento. Os SHAs são fixos e o diretório temporário é exibido.

Para repetir só os casos com as três árvores já construídas, use
`python3 -B audit.py CAMINHO_A CAMINHO_B CAMINHO_C NOVO_DIRETORIO RESULTADO.json`
a partir deste diretório. As sondas usam as bibliotecas do controle C e o
parser regenerado. O protótipo P1 copia os cabeçalhos para uma sobreposição
temporária e compila um novo observador sem escrever nas árvores A/B/C.
Os eventos brutos, PPO, PPT, HRBs, executáveis e logs ficam nessa execução.

O [JSON](results/cases.json) registra as assertivas e medições da execução
de referência. Os caminhos dos artefatos temporários variam a cada rodada.
Compare valores semânticos e diferenças de comportamento. Tempos,
memória e caminhos absolutos são próprios de cada reprodução.
O [resumo dos controles](results/controls.txt) registra a rodada de builds
e das suítes preexistentes.
