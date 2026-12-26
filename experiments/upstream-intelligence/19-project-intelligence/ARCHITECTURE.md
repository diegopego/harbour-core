# Arquitetura

O compilador oficial instrumentado é a única fonte de decisões Harbour.
O build monta um overlay com os arquivos individuais do patch aplicado
diretamente sobre `4b1fbdf964b8520ccd3a03d710512e50df682f53`. A referência e
o instrumentado usam as mesmas tabelas Bison, códigos de token e regras
embutidas. Os executáveis e produtos ficam na área de trabalho em /tmp.

```mermaid
flowchart LR
    M["Make de RTL"] --> R["Captura de argv e produtos"]
    R --> P["Receita de replay"]
    D["Receita direta"] --> H["Harbour oficial instrumentado"]
    P --> H
    H --> V["TSV selado e validador"]
    V --> G["Gerações locais SQLite"]
    G --> S["Visão de projeto"]
    H --> C["C gerado"]
    C --> O["AST C, DWARF, ELF e relocações"]
    N["C nativo"] --> O
    O --> L["GNU ld, mapa, trace e executável"]
    R --> S
    L --> S
    S --> Q["CLI de projeto"]
    G --> U["CLI intramódulo"]
```

## Coleta e armazenamento

O 18B publicava, por unidade e digest de receita, um ponteiro para a última
geração validada. Ele retinha a identidade do símbolo selecionado, seu alvo
local e os usos sem intervalo na proveniência. A consulta intramódulo não
abria inversas entre unidades. O catálogo de projeto usa diretamente os
fatos locais, com novas tabelas para reservas, membros, snapshots,
ponteiros e evidências de build no mesmo SQLite. O ID de execução continua
local à coleta. O TSV v3 ganha registros laterais de slot e mensagem. O
SQLite 190 exige nova coleta dos bancos antigos. O transporte e o
consumidor são distribuídos juntos.

A visão nomeada escolhe no máximo um perfil por unidade. Unidades
independentes ou com a mesma revisão e receita são reutilizadas. A própria
visão é uma nova publicação quando o conjunto ou as gerações mudam. A
visão histórica usa as gerações que ela publicou. A atual revalida as
dependências físicas e os candidatos de include ausentes de todos os
membros válidos, e suspende a projeção de relações quando há divergência.
Membros explicitamente recusados reduzem a cobertura observada. Não
inferimos ausência de provedor fora dos membros aceitos.

## Build, ligação e mensagens

A execução real do Make usa seus alvos e regras do RTL em uma área nova,
com diretórios originais por referência, configuração Linux/GCC e `-MD`
para dependências C. Os wrappers temporários delegam às ferramentas e
registram argv, cwd, status e hashes diagnósticos. A receita de replay tem
escopo limitado às opções capturadas que o adaptador valida. O perfil
direto conserva as opções do 18B. Nenhum dos dois representa a configuração
histórica das bibliotecas preexistentes.

O endereço de um ponteiro na tabela é obtido pela posição emitida em
`genc.c` e pelo layout medido com C. A ast do frontend Clang verifica a
entrada e os argumentos C. GCC produz o objeto e as dependências. ELF
verifica a relocação naquela entrada. GNU ld observa a resolução por
trace, contribuição no mapa e símbolo no executável. A linguagem e a
proveniência física do fornecedor são atribuídas quando a definição
comprovada tem gabarito nativo correspondente. O mesmo destino pode
servir a várias expressões Harbour. `gc0` usa a tabela e as relocações
sem os pushes `hb_xvmPush*` que o adaptador observa no `gc3`.

A seleção de mensagem vem do gerador oficial. A expressão do seletor
carrega o token Bison sempre que preservado. O índice liga um argumento
`@Função()` ao vínculo selecionado para a mesma expressão viva. Para
expansões de `hbclass.ch`, observa argumentos de construção e de
registro. A reprodução atual demonstra o código de registro observado
e a referência ao alvo, com associação à instância da classe e
despacho dinâmico em aberto.
