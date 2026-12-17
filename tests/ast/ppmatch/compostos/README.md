# Composição no PP do Harbour

Em Linux com Harbour no PATH, nesta pasta, execute

    hbmk2 main.prg descrever.prg -i.. -gtstd -w3 -es2 && ./main
    python3 testar.py "$(dirname "$(command -v harbour)")" resultados

Use uma pasta de saída nova. A primeira execução imprime Ana 21 suspenso erro.
Python só orquestra os ensaios. As regras estão em composto.ch, registro.ch
e match.ch. Inclua dominio.ch antes dos outros cabeçalhos do protótipo
para ativar PM_EXPLICIT_FIELDS desde o início.

CONTEM liga o único campo de uma variante ao tipo interno já declarado.
O MATCH interno usa um LOCAL previamente declarado e requer seu próprio
END MATCH. A atribuição a esse LOCAL permanece depois do ramo. Cada ramo
com padrão de registro deve listar todos os campos na ordem declarada.
CAMPO acessa o hash original. Não há cópia ou proteção de escrita.

O PP valida a estrutura dos padrões explicitamente compostos. Um RAMO
simples pode ignorar o conteúdo, sem exigir outro MATCH. Não há validação
do tipo do argumento fornecido a NOVO ou da origem de um hash. Em particular,
trocar a ordem de dois campos pode inverter valores sem erro no construtor.
Consulte os diretórios positional_* gerados pelo teste para comparar os PPO.
