# Inspecionar Main e MyFunc

No Codex, use o prompt abaixo em um perfil app criado pelo Ciclo 8.

> Usando o HBCI instalado, localize a chamada de MyFunc em Main e siga a origem até o consumidor de A. Indique quais relações dependem da seleção do provedor. Compare com a prova de link de um único produto em results/project.json.

Pela CLI, leia a lista de nós para obter o ID da escrita B e percorra seus consumidores.

```bash
hbci --project "$project" --state-dir "$state" --profile app value-flow --name Main --details
hbci --project "$project" --state-dir "$state" --profile app value-flow --name Main \
  --value "$b_id" --direction forward
```

O cliente Harbour consulta o mesmo índice e agrega as páginas.

```bash
"$area/client" "$cli" "$project" "$state" app forward Main 32 "$b_id" "" 1
```

O modo values do Ciclo 8 testa a consulta, o cliente e a sequência de IDs. O modo project deste ciclo produz os vínculos de link para as duas unidades chamadoras. O modo summaries testa a composição por processo e a recusa de snapshots correntes durante falha parcial. A ferramenta experimental aceita a projeção de dependências de retorno abaixo, com o banco e a área de trabalho de um build de teste.

```bash
python3 -B summaries.py query "$database" standard MYFUNC:0 "$work"
```

Passe --snapshot com o identificador para consultar um build histórico. Sem área de trabalho, a consulta identifica o resultado como o último snapshot verificado.
