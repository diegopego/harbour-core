# Decisões do Ciclo 8

| Etapa | Gabarito independente | Controle negativo |
|---|---|---|
| 56 | A lista oficial de Receive tem omissão, NIL, referência local, referência de função, bloco e argumento extra, nessa ordem. Pair recebe um argumento e tem dois parâmetros | A segunda posição de Pair não tem expressão do chamador |
| 57 | Só a escrita de 20 alcança o retorno de Overwrite. Em Branches o laço pode executar zero ou mais vezes e as duas escritas do IF permanecem possíveis | O literal 99 de Dead não deve aparecer no fluxo final |
| 58 | A e B recebem retornos separados em duas instâncias de DoubleValue. A pilha de ocorrências limita a expansão de Recursive | O literal 10 não alcança a escrita de B e 20 não alcança a escrita de A |
| 59 | B, as duas ligações argumento–formal e os dois retornos chegam à adição em Main | Sem folha, o elo de provedor de MyFunc1 falta. Sem LOCAL, a ligação dinâmica de X fica em aberto |
| 60 | Editar apenas leaf.prg invalida o snapshot corrente e reaproveita as outras unidades. A reconstrução limpa concorda no perfil equivalente | IDs antigos apontam para uma geração ausente na consulta corrente e continuam válidos no histórico |

O recorte inicial é o P-code final do compilador oficial, com as listas de argumentos do observador. O perfil alternativo usa gc3. A execução dinâmica se restringe aos produtos de fixture explicitamente construídos pelo reprodutor.
