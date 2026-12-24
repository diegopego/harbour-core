# Base e proveniência

| Referência | SHA |
| --- | --- |
| Master inicial do fork e master local inicial | `c3ab0b9d45ddeadb1cea90dcd2f299bc4e622d64` |
| Master oficial verificada e base fixa do spike | `4b1fbdf964b8520ccd3a03d710512e50df682f53` |
| Master do fork após avanço direto de seis commits | `4b1fbdf964b8520ccd3a03d710512e50df682f53` |

O fork é `diegopego/harbour-core` e o oficial é `harbour/core`. Ambos
anunciaram `refs/heads/master` como HEAD. A comparação fork…oficial deu
`0  6`, com ancestralidade confirmada. O laboratório
`experiment/upstream-01-tools` saiu da master local atualizada. Checkout e
laboratório usam o mesmo diretório Git. O controle é um export dentro dele.

O experimento começa no SHA oficial. A série anterior continua acessível pelas
referências abaixo, registradas antes das operações Git.

| Referência local | Ponta registrada |
| --- | --- |
| `experiment/consolidate` | `7b912a607f761a3d17cad4cf40252a9a5e31cec1` |
| `experiment/spike-01-code-intelligence` | `c9a86aab9d08917242833694c13d41adb768b670` |
| `experiment/spike-02-ast-audit` | `abd5f5de3a4404c1d5bb518cf8b24d1404f88d5e` |
| `experiment/spike-03-semantic-queries` | `82d4aa4bc840a4c655d8a879caae09566385accc` |
| `experiment/spike-03-review` | `aad1d7870ff624c81cc281102aa2d38249daba48` |
| `experiment/spike-04-agent-evaluation` | `c2f3c4bf41fa729201514d7747686a1e038cf0a0` |

O build verifica cada blob de `src`, `include`, `config`, `utils` e
`tests` antes de gerar arquivos. Para os BAT, a comparação aplica a
normalização LF indicada pelo `.gitattributes`, pois o export materializa
CRLF. O compilador a partir do export informa `3.2.1dev (r2612232314)` e usa
os dados do ChangeLog. A referência reprodutível é o SHA Git da tabela.

Para localizar o trabalho anterior e o atual em um clone que contém as
referências:

```sh
git branch -a --list '*experiment/spike-*' '*experiment/consolidate'
git show experiment/consolidate:doc/ast/STATUS.md
git log --oneline master..experiment/upstream-01-tools
git diff --stat 4b1fbdf964b8520ccd3a03d710512e50df682f53..experiment/upstream-01-tools
```

[Base oficial no GitHub](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53)
