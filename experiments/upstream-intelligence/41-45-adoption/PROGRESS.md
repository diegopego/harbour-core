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
