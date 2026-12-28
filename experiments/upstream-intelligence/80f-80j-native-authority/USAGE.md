# Uso disponível após 80J

Faça a [preparação](SETUP.md). A pergunta para Codex está em [DISCOVERY.md](DISCOVERY.md). Dois processos novos consultam o mesmo perfil.

```bash
hbci_intl audit --unit utils/hbi18n/hbi18n.prg --name hb_FNameExtSetDef
"$area/client" "$cli" "$PWD" "$area/state" intl audit utils/hbi18n/hbi18n.prg hb_FNameExtSetDef
```

O [cliente Harbour compilável](../51-55-calls/client.prg) valida o envelope v1 e usa hb_processRun. Confira state, rows, anchor.caller e gaps. [Gabarito](DISCOVERY-EXPECTED.md) e [amostras em ms e bytes](results/discovery.json). O processo do cliente inclui a CLI. Não somar os dois tempos. ABI 10 não lê logs de laboratório. A sessão nativa é exclusiva de reproduce.sh native. Nenhuma ativação no produto.
