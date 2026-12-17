#include "registro.ch"
RECORD Cliente( nome, idade, saldo )
UNION Forma = Circulo( raio ), Retangulo( largura, altura ), Vazio, Triangulo( a, b, c )
UNION Entrega = Retirada( loja ), Cancelada( motivo )
UNION Reserva = Confirmada( codigo ), Cancelada( data )
RECORD Pedido( cliente, forma )
