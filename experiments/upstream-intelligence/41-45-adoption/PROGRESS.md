# Progresso

Base aprovada: `2b548e74ef31b72ecf3cf9e75e2be99e4becd8d1`.

## 41 · Compatibilidade

Pergunta: qual compilador produziu os fatos de um projeto e quais alterações
invalidam a receita? Controles: duas revisões oficiais locais, delta Make,
versão ABI incompatível e alternância entre versões instaladas no mesmo prefixo.
Aceite: diagnósticos distintos e identidade consultável pela CLI.

Resultado demonstrado no recorte. Instalação 0.4.0 → 0.5.0 → 0.4.0
→ 0.5.0 e teste de PRG modificado passaram. Os controles Make e ABI
foram recusados com diagnósticos distintos. A revisão local anterior
tem delta de headers e fontes registrado. A construção continua
restrita à combinação oficial testada. Evidência em
[compatibility.json](results/compatibility.json).

## 42 · Desempenho e armazenamento

Base da medição: `f5377181e2`. Pergunta: quanto custam revisões,
consultas paginadas e revalidação sem mudança? Controles: compilação
fria com cProfile, amostras quentes, CH compartilhado, comparação
canônica e sentinelas em área descartável.

Resultado demonstrado. A primeira execução apagou ambas as sentinelas
com nomes parecidos aos de artefatos do HBCI. A correção limita a remoção
a produtos associados a registros descartados. A repetição preservou
ambas e manteve a projeção canônica das 188 chamadas e a integridade
SQLite. Tentativas sem novo snapshot preservam a sequência de trabalhos
e evitam escrever novamente receitas e contexto. O perfil quente mostrou
custo relevante de inicialização Python e não justificou relaxar a
validação de arquivos. Dados e amostras em [storage.json](results/storage.json).

## 43 · Distribuição

Base: `5fd7ddb42c`. Pergunta: um pacote local pode instalar em dois
prefixos e indexar sem a árvore de experimentos nem o checkout?
Controles: prefixo com espaços, instalação repetida, colisão, pacote
incompleto, alteração de fixture e remoção com projeto e índice preservados.

Resultado demonstrado. O exportador produziu dois inventários idênticos
a partir da mesma instalação. Dois prefixos, um com espaços, instalaram
o pacote anterior e trocaram para o novo. O índice externo foi atualizado
e reaberto, e permaneceu após a remoção. A instalação recusou colisão e
artefato ausente. A execução recusou fixture alterada antes de invocar
os binários do checkout. Inventário e nós de teste em
[distribution.json](results/distribution.json).

## 44 · Uso de manutenção

Base: `7d2333ef09`. Gabaritos anteriores à coleta em
[adoption.py](../hbci/tests/adoption.py). Questões distribuídas por RTL,
hbnf, hbtest e aplicação original. As respostas são capturadas pela
interface pública com tamanho, comando, evidência e resultado inicial.

Resultado demonstrado. A primeira passagem encontrou três atritos.
O campo do catálogo é `class_name`, a consulta por header usava
`--unit`, e chamadas geradas precisavam de `pp-calls`. A CLI passou a
aceitar `impact --header`. Corrigimos a leitura do campo e registramos
o comando de origem indireta no guia. A repetição resolveu 12/12.
A candidata externa em hbnf ainda requer verificação de link.
[Primeira passagem](results/adoption-first.json) · [Repetição](results/adoption.json)

## 45 · Candidato

Base: `8a02012bcb`. Controles: instalação limpa de pacote local,
reabertura em processo distinto, atualização, falha SQLite induzida
em índice descartável e recuperação. Reserva predefinida: extras,
`httpsrv/_cookie.prg`, método GetCookie (declaração 70,
implementação 169). A regressão herdada inclui os ensaios nativos
e as três observações de envio VM.

Primeira tentativa do reprodutor interrompida antes de instalar o pacote:
o cálculo do prefixo seguiu o symlink do launcher até o release.
A repetição usa o caminho do launcher fornecido pelo instalador.

Resultado demonstrado localmente. O candidato verificou o pacote, indexou
a reserva sem executar o serviço e encontrou GetCookie conforme o gabarito.
Uma sessão posterior reutilizou o snapshot. O índice descartável
corrompido foi recusado e reconstruído com integridade, preservando um
diretório sentinela. A CLI recusou a execução dinâmica sem habilitação
explícita. A suíte herdada passou as sete baterias, incluindo 18 receitas
históricas e três despachos de VM instrumentados. A compatibilidade
foi revalidada usando dois branches da fixture PRG e uma regra Make
divergente com a revisão oficial disponível. Os reprodutores de
armazenamento, distribuição e adoção também passaram no fechamento.
