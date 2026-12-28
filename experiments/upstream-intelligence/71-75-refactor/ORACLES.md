# Controles fixados antes da consulta

Receita PRG gc0, include do Core para fontes RTL. Inspeção manual.
71. Quais bytes pertencem ao terceiro parâmetro de Alert na linha 28? Onze posições incluindo declaração, zero a partir de 85. ADir.nDirLen na linha 52 tem quatro com declaração. Recusar posição de uso.
72. Em fixture com comentário e string homônimos só declaração e dois usos são editáveis. Recusar captura por bloco, destino ocupado no perfil alternativo sem C53 e macro dinâmica.
73. Uma STATIC chamada e tomada exige três posições. Outra só tomada exige duas. Mudar um byte invalida.
74. Dois PRGs incluem o mesmo cabeçalho indireto. Verificar alternativas C53, expansão encadeada, remoção e redefinição. Uma unidade isolada não fecha consumidores.
75. Em fixture privada comparar saídas iguais, arestas e bytes fora da seleção. Falha após escrita deve restaurar original integral. Sem equivalência geral.
