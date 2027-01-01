# Arquitetura

## S3 · HBCI 0.17.0

Use o [guia de evidência nativa](NATIVE-EVIDENCE.md). A prova de
seleção exige o perfil --native-evidence, build explícito, resposta
hbci.product-provider 3, referência externa e guarda de automação.
Estado 2 e banco 201 requerem área nova. As orientações anteriores de
link por observe-link, linker_selected, contexto de usos e produto 1
ou 2 descrevem o histórico. Planos sem eventos são exploratórios.

```mermaid
flowchart LR
    T["Prefixo hbci e releases"] --> O["Compilador oficial observado"]
    S["Fontes do projeto"] --> O
    M["Make confiável Linux/GCC"] --> R["Receitas capturadas"]
    R --> O
    O --> V["Fluxo selado e validador"]
    V --> I["SQLite externo ao projeto"]
    O --> C["C gerado"]
    C --> L["GCC, Clang, ELF e GNU ld"]
    L --> I
    I --> Q["CLI e snapshots"]
```

O instalador aplica um único patch a arquivos oficiais individuais.
O observador trabalha sobre descritores e eventos do compilador. As
tabelas e códigos de token Bison são comparados entre variantes.
O build deixa no release dois executáveis, o manifesto, componentes
Python e esquemas. O checkout usado para preparar o release pode sumir
depois da instalação. Nenhum módulo Python anterior integra o runtime.

O perfil direto usa descoberta explícita e cwd definido pelo operador.
O perfil Make usa as listas `PRG_SOURCES` de módulos revisados, captura
a execução dos alvos de geração C e amostra alvos de objetos. Preserva
o argv capturado, inclusive flags de C dos alvos amostrados, ordem de
includes, modo e diretório. Um replay autorizado transfere as opções
para um diretório vazio estável na área do índice. A configuração de
Make é verificada antes da execução. A captura fica identificada como
observação de build e os fatos são produzidos pelo replay instrumentado.
Os caches de receita são específicos do conjunto de alvos, regras e
ferramentas. Flags não previstas são recusadas. O modo compacto
implícito vem da inicialização de `hbcomp.c` na revisão fixada.

Um bloqueio de projeto compartilhado permite leitores simultâneos.
Atualizações, manutenção e publicação de evidência usam o bloqueio
exclusivo. O banco guarda reservas, gerações, snapshots imutáveis,
receitas, links e metadados. Uma transação publica a visão atual depois
de conferir os documentos e o estado das gerações. Validação física
é compartilhada dentro de uma passagem. Cada publicação faz uma
passagem independente antes do commit. O estado bruto de coleta é
consumido em área privada. C gerado fica disponível para o adaptador
nativo. SQLite conserva prova estruturada e origens ainda que o fluxo
bruto tenha sido descartado.

O adaptador C usa depfiles de GCC, AST de Clang, tabelas e relocação ELF,
mapa, trace e símbolos finais de GNU ld. As bibliotecas Core preexistentes
são entradas explícitas do ensaio. Na consulta atual do contexto, o
adaptador confere as entradas observadas, repete a resolução de
dependências C com GCC e repete a linkedição em temporário. Assim detecta
novos headers prioritários e escolhas divergentes do linker sem
implementar as buscas dessas ferramentas. Uma consulta histórica abre
a evidência guardada. Os executáveis ligados são inspecionados como
artefatos. O runtime não os executa.

## Receitas de projetos

O runtime permanente deriva da implementação do Marco 20. O patch,
observador e build promovidos continuam byte a byte iguais para
a regressão histórica. Os fontes oficiais e seus avisos permanecem
no checkout de construção com a [licença do Harbour](../../../LICENSE.txt).
[Implementação de origem](https://github.com/diegopego/harbour-core/commit/fded0d4d5fd8fdeca4c49e8e1ef05687700a203e)

O perfil HBP guarda a configuração verificada, o plano oficial de
hbmk2 e a invocação do compilador observado. A descoberta corrente lê
a configuração e a lista física de entradas. A consulta não reexecuta
o planejador. Na publicação, o plano e o snapshot entram na mesma
transação. A geração guarda os produtos e a validação observada do
replay. Uma projeção de pacote vem do processamento de HBC registrado
por hbmk2. Relações Harbour continuam limitadas ao perfil consultado.
