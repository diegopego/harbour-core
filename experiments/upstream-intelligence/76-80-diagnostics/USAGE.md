# Revisar chamadas em uma unidade

Após [preparar intl](SETUP.md), use a mesma pergunta pelas três interfaces.

> No perfil intl, localize chamadas físicas de Len em hbi18n.prg. Quais ocorrências são distintas e que limitações impedem concluir cobertura total? Preserve os arquivos e não execute o aplicativo.

```bash
hbci_intl audit --unit utils/hbi18n/hbi18n.prg --name Len
"$area/client" "$cli" "$PWD" "$area/state" intl audit utils/hbi18n/hbi18n.prg Len
```

O [cliente Harbour](../51-55-calls/client.prg) lê hbci.audit v1. Esperam-se cinco sítios nas linhas 78, 102, 125, 255 e 271. Compare rows, scope e gaps. execution e composição variam por processo. Há fronteiras de posição, PP e opcode. Cada sítio comprova chamada física com essa grafia. Seleção do provedor e execução permanecem em aberto. Consulte [custos e alcance](REPORT.md).

Para propostas e sessões use os perfis dos guias [11](../71-75-refactor/USAGE.md) e [10](../66-70-dispatch/USAGE.md). Salve a resposta integral antes de projetar a tabela. A árvore usa apenas o pai informado pela sessão. Neste exemplo pin é o recibo do ensaio ST.

```bash
hbci_rtl rename --at src/rtl/alert.prg 28 37 --to cColorHigh | tee "$area/proposal.json" | python3 -B "$base/76-80-diagnostics/render.py"
hbci_demo dispatch --name Result --evidence "$pin" --limit 100 | tee "$area/events.json" | python3 -B "$base/76-80-diagnostics/render.py"
```

## Política opcional

Mantenha o comando de build original. Após seu sucesso e a atualização do índice, acrescente a etapa abaixo somente nos projetos participantes. A configuração externa é confiada pelo operador. Este exemplo audita uma regra local de revisão. Nenhuma regra está habilitada na instalação.

```bash
python3 - "$PWD" >"$area/policy.json" <<'PY'
import json, sys
print(json.dumps([dict(project=sys.argv[1], profile="intl", level="audit",
                       unit="utils/hbi18n/hbi18n.prg", name="Len")]))
PY
python3 -B "$lab/policy.py" "$area/policy.json" "$PWD" intl "$area/state" --cli "$cli"
```

Use uma entrada por par de caminho absoluto canônico e perfil. O nível pode ser off, audit, warn ou block. Para exigir cobertura, defina require_coverage como true. Sem entrada o par fica desligado. Remover a etapa restaura o build sem nenhuma dependência do HBCI. Remover a política não desfaz um build já produzido.

A linha de base opcional é o campo baseline com audit igual à resposta integral revisada e digest calculado por migration.pin sobre essa resposta. Preserve o JSON original em armazenamento confiado. O digest detecta alterações acidentais e não autentica o autor. Com existing igual a allow, a política verifica apenas novas ocorrências. Com check, verifica também as anteriores. Uma exceção em exceptions exige origin, reason, until (data ISO inclusiva local), occurrence e baseline (digest). Use apenas com aprovação real. Veja o teste sintético em levels.py. Alteração no perfil, na receita, no projeto, na unidade, na regra ou nos hashes das dependências exige nova revisão. Alterar a linha física da própria chamada pode gerar nova dívida. A revisão deve incluir desaparecimentos e ambiguidades. Nunca atualize a referência automaticamente depois de uma falha.
