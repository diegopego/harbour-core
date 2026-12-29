# Critérios de conferência externos

Na entrada de [fresh.json](results/fresh.json), outer.ch inclui
transitive.ch com o conteúdo de header. A primeira rotina muda quatro
intervalos na proposta de parâmetro e três na de LOCAL. O literal 73,
a segunda rotina, o comentário, a string e os CRLF ficam intactos.
A fixture de acceptance.py constrói bytes completos antes das consultas.
Um nome que ativa a regra, um caminho sem prova ou uma dependência
divergente exigem recusa sem diff. O resultado de outro projeto depende
das evidências do seu perfil.

Para o Core, [oracle.py](oracle.py) lista linhas revistas manualmente.
Em savebuff, o primeiro parâmetro muda na linha 49, uma vez na 51
e duas vezes na 52. As outras funções ficam intactas. O controle
aplica cada diff a um arquivo descartável e compara o conteúdo inteiro.
A reserva ReadKey foi medida após o congelamento da implementação.
O gabarito por linhas foi escrito após a primeira medição e conferido
em nova rodada. A mesma sessão conhece as respostas. Não há revisão
cega. Os módulos de teste ficam fora da instalação.
