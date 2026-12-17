# Tipos compartilhados

Com Harbour e hbmk2 no PATH, execute nesta pasta em Linux.

    hbmk2 loja.hbp && ./loja

Saída, desconsiderando espaços de formatação.

    Pedido 42 120
    invalido 0

Edite include/dominio.ch e acrescente ", Pendente" ao fim da UNION.
Repita o comando. Corrija um MATCH de cada vez em src/texto.prg e
src/total.prg, acrescentando RAMO Pendente antes de END MATCH e atribuindo
"aguardando" a texto ou 0 a valor. O build só deve voltar a passar
após a segunda correção. Não execute um binário anterior após erro.

O exemplo usa -head=full. Para reproduzir toda a sequência em cópias
temporárias com o hbmk2 do fork, escolha uma pasta de saída inexistente.

    python3 testar.py "$(command -v hbmk2)" resultados

Com a versão original que apresentou falso sucesso em -head=native,
acrescente --original para validar a reprodução dessa falha específica.
O teste aguarda mudanças de timestamp e também executa Pendente.
