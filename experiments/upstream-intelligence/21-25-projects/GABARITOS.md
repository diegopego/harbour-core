# Gabaritos fixados antes da implementação de captura

| Grupo | Receita prevista | Expectativa derivada do fonte |
|---|---|---|
| Desenvolvimento | `contrib/hbnf/hbnf.hbp` | `ft_GCD` definido em `contrib/hbnf/gcd.prg:22`. Testes aninhados ficam fora. |
| Desenvolvimento | `contrib/hbtip/hbtip.hbp` e consumidor de `hbtip.hbc` | Condição Linux referencia hbunix. Ordem e includes dependem de hbmk2. `hbssl.hbc` entra pelo projeto hbtip. |
| Desenvolvimento | `contrib/hbhttpd/hbhttpd.hbp` | `hbssl.hbc` está explícito. Qualquer falta de descrição ou requisito vira diagnosticável. |
| Desenvolvimento | `contrib/hbmisc/hbmisc.hbp` | `NumToTxtEN` definido em `numtxten.prg:6`. |
| Desenvolvimento | `utils/hbtest/hbtest.hbp`, `utils/hbi18n/hbi18n.hbp`, `utils/hbmk2/hbmk2.hbp` | `Main` em hbtest.prg:109 e hbi18n.prg:62 ficam em contextos distintos. O driver hbmk2 tem entrada configurada explicitamente. |
| Desenvolvimento | `tests/cls.prg` direto e testes de controle | Main em cls.prg:5. A coleta de classes depende de hbclass.ch. |
| Reserva | `contrib/hbblink/hbblink.hbp` | `BliDbgHan` definido em blinker.prg:87. |
| Reserva | `tests/clsdata.prg`, `tests/clsscope.prg` e `tests/clsccast.prg`, um programa por perfil direto | Consultas de dependência evidenciam o CH efetivamente aberto. Se a compilação recusar, preservar tentativa bruta e a cobertura parcial. |

### Controles da etapa 24

- `utils/hbtest/rt_math.prg:52` declara Main_MATH. `utils/hbtest/hbtest.prg:149` chama Main_MATH. O índice deve mostrar a declaração candidata, sem seleção de linker.
- `tests/dupvars.prg:7` declara `LOCAL a, a`. A recusa do compilador deve aparecer com cobertura parcial.
- `tests/cls.prg:3` e `tests/clasinh.prg:1` incluem `include/hbclass.ch`. Cada programa tem perfil próprio.
- `contrib/hbtip/tests/base64.prg` é um exemplo de uso de TIPEncoder que requer o pacote no build. A receita direta observa a chamada, sem executar leitura ou escrita e sem provar que o pacote foi ligado.
