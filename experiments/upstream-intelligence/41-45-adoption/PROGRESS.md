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
