# Progresso

Base local conferida e branch criado a partir de ae3f422865caacd0eee391019edf44e1e9adf9c5. Sem AGENTS.md na árvore ou ancestrais. Checkout contém produtos locais ignorados, preservados.

## 36

Pergunta: a tabela de símbolos dos archives da receita experimental reduz a necessidade de indicar C? Controle: Alert e outro símbolo, definição embutida e formatos gc0–gc3. Aceite: separar candidatos de resultados do linker.

## 37

Pergunta: o mesmo objeto pode ter provedores diferentes sob receitas diferentes? Reusar a prova nativa e a regressão de escolha e invalidação de headers.

## 38

Pergunta: onde cada rota cria a tabela de capturas? Controle de escape após retorno com parâmetro e LOCAL, comparação com lexical inadequado dentro do texto macro e com bloco produzido a partir de dados.

## 39

Pergunta: quais fases são observáveis com APIs públicas e marcadores da fixture? Controle comparativo de HRB de arquivo e memória, descarga, classe e cadeia inter-PRG.

### Resultado 36–37

Implementação inicial em 27e30fc3cd. O controle instalado em `results/link.json` encontrou Alert sem fontes C manuais, selecionou dois archives em ordens diferentes com o mesmo PRG, provou C embutido nos quatro modos e preservou o histórico após novo header prioritário. A ausência de provedor deixou o link sem seleção. Primeira tentativa do reprodutor errou a raiz do checkout. A seguinte passou nos quatro modos e recusou Alert sem a receita Make. Corrigidos os dois parâmetros. A configuração Make/RTL é necessária para reproduzir o perfil deste controle.

### Resultado inicial 38

Commit anterior 7a4dd13845. Fixture original revisada linha a linha. A primeira execução terminou com código 0, capturas 34/35/35, macro 12/13/14, PRIVATE 7 e operação NVALUE no controle negativo. Repetir pela CLI instalada com o controle adicional HB_MACROBLOCK e hashes de fonte virtual.

### Resultado inicial 39

Commit anterior 26223728c0. O ensaio explícito produziu HRBs distintos para fonte constante, construída e física. Cada sessão associou o binário, receita, archives e marcadores do programa. O caso de classe observou a implementação em cada entrada e a identidade da pilha da VM. `MIDDLE:RESULT` entrou no corpo INLINE marcado `Parent.Result`.

## 40

Pergunta: por posição ou ID, é possível explicar a prova existente sem misturar build, snapshot e sessão? Controles: Alert, MyFunc entre unidades, RESULT e fontes virtuais. Repetir em área limpa. Testar abstenção sem seleção e conservação do histórico do link invalidado.

### Resultado 40

Commit anterior 162d9a7c77. A CLI instalada devolveu percursos para Alert, MyFunc e RESULT. A primeira tentativa de ligar o PRG inteiro da investigação de runtime usou uma receita sem o compilador convencional na lista de archives e ficou sem seleção. O controle de link foi reduzido à cadeia de chamadas de três PRGs, sem a dependência de compilação dinâmica. A saída da VM permanece associada ao executável do ensaio próprio.

Cumulativa: primeira tentativa recusada pelo nome da área. Repetição com o prefixo histórico passou 18/18. Baterias Core, contrib, PP e semântica passaram nos recortes registrados. A consulta de classes preservou contagem em 105 classes e mostrou a candidata entre unidades de um snapshot. O reprodutor repetiu as fixtures em duas áreas limpas.

### Complemento autorizado de 36 e 40

Base 0dbf035418. Controles: HBP híbrido com C descoberto pelo plano oficial,
prova física por reprodução exata de membros RTL e correlação de envios
calculados pela revisão e linha da fixture. A primeira tentativa de consulta
da prova Make invalidou o próprio contexto porque a ordem bruta do depfile
divergia da ordem canônica do replay. Corrigida a normalização. O relatório
registra as fronteiras que continuam sem cobertura fora dos controles.

### Fechamento de ocorrência, P-code e VM

Base fa9250f881. O observador registra a posição de emissão e acompanha
a remoção de NOOPs, ajustes de frame e outras remoções do buffer oficial.
O opcode final e o slot são conferidos no compilador antes de publicar a
posição. O ensaio de VM usa o C produzido pelo próprio observador com gc0,
registra o offset lido pelo interpretador e associa cada seleção a uma
entrada na mesma sequência de eventos. Foram adicionados controles de
registro de VIRTUALLEAF, valores entre PRGs e macrooperador dentro de bloco
convencional com local destacado. A primeira instrumentação tentou localizar
a função marcadora apenas na tabela dinâmica, que ainda não continha essa
função. A variante instrumentada agora tem referência nominal condicionada
na fixture. Os hashes de HRB e fonte são emitidos sem quebra de coluna.

O ensaio integrado passou. A ocorrência classes.prg:11, coluna 18,
teve emissão no offset 106 e foi observada no offset final 94, slot 6,
nas três execuções da instrução. A compilação com nome de fonte absoluto
passava pelo limite de coluna da saída padrão. A fixture passou a emitir
o nome local, preservando o vínculo pelo hash e a linha. A regressão
operacional e as 18 receitas cumulativas passaram com o novo observador.
