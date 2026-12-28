# Uso atual

Siga a [preparação de intl](../76-80-diagnostics/SETUP.md) no checkout atual, com prefixo vazio em /tmp. Confira hbci_intl version e observer_abi 10. Após mudança de HEAD ou receita use hbci_intl update. Sem compilação válida, preserve a última geração como histórica.

> No perfil intl, em quais linhas e rotinas o compilador observou chamadas físicas de Len em hbi18n.prg? Registre limites de cobertura sem executar o aplicativo.

```bash
hbci_intl audit --unit utils/hbi18n/hbi18n.prg --name Len
"$area/client" "$cli" "$PWD" "$area/state" intl audit utils/hbi18n/hbi18n.prg Len
```

O [fonte compilável](../51-55-calls/client.prg) confere a versão da resposta do processo. Compare rows, scope e gaps. Esperam-se 78, 102, 125, 255 e 271, sem garantia sobre chamadas indiretas ou execução. A política externa desligada não consulta o índice. Em modo estrito a lacuna de pilha impede certificação. Consulte [custos e diferenças](REPORT.md).
