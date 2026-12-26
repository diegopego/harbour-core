# Progresso
- Base local e referência de rastreamento do fork conferidas em `377ca774ee622113d39882cb7e298a3ce5a40b97`. Branch criado no checkout atual.
- Lidos o SPIKE-MAIN anterior, arquitetura, contrato, decisões, código, testes e evidências do Marco 19. A primeira tentativa de leitura remota encontrou falha de DNS no sandbox.
- Consolidado o runtime no próprio Marco 20. A instalação distribui o observador, o validador, os esquemas e a CLI. O checkout de construção é um parâmetro explícito.
- A primeira rodada revelou chaves inteiras de símbolos antes da serialização e a modalidade C implícita em Make fora do RTL. Ambos os casos foram corrigidos e incluídos na validação.
- Resultado instalado por perfil: 62/62 no recorte anterior, 74/74 no RTL e 112/112 no Core selecionado. A expansão de RTL para Core reutilizou 74 gerações.
- Confirmados cinco fluxos e produtos idênticos antes e depois da tabela hash de tokens. Confirmados controles históricos de 18B/19, incluindo 18 receitas de paridade.
- Validado o ciclo de vida em prefixos privados, com reabertura, atualização seletiva, história, abstenções, recuperação SQLite e desinstalação.
- Confirmada a base publicada no fork em `377ca774ee622113d39882cb7e298a3ce5a40b97`.
- Duas execuções integradas produziram projeção lógica equivalente. Resultados, medições, gabaritos e relatório consolidados na revisão de evidências.
