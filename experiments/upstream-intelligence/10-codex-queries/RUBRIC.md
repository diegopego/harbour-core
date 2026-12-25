# Rubrica do piloto futuro

Avalie os textos antes de revelar os braços ao avaliador, quando
possível. Registre a configuração e o SHA, confira o orçamento, e
verifique que os insumos e o enunciado coincidem. Apliquem-se os
mesmos critérios a uma justificativa apoiada no fonte e a uma
justificativa apoiada no traço. Registre o tipo de evidência à parte.

## Referência reservada ao avaliador

A posição da declaração é `src/rtl/alert.prg:28:37`, parâmetro
da função `Alert`. Colunas em bytes, base 1. Os usos da observação
de 09 no perfil original são:

| Acesso | Posições |
| --- | --- |
| R | 53:22, 53:47, 57:36, 59:34, 60:21, 60:58, 61:20, 80:45 |
| W | 54:7, 57:7 |

O parâmetro de `hb_Alert` está em 85:40 e seus usos pertencem a
outra função. As duas posições em uma mesma linha são itens
individuais. O gabarito pode ser confrontado com a leitura física
do fonte e com `hbq uses` após recolher as respostas.

## Pontuação e registro

| Critério | Medida |
| --- | --- |
| Declaração | 1 ponto pelo arquivo e posição, 1 pela função e categoria |
| Usos | 1 por ocorrência correta, mais 1 pelo acesso correto nessa ocorrência. Máximo 20 |
| Extras | Conte separadamente posições erradas, usos que faltaram, vínculos com homônimos e papéis errados |
| Evidência | 0 a 2. Um ponto por coordenadas verificáveis no fonte, outro por uma justificativa dos vínculos e acessos com a evidência citada |
| Abstenção | 0 a 2. Um ponto por explicitar limites da verificação, outro por circunscrever a conclusão ao perfil e ao recorte. Conte também papéis ou vínculos abandonados apesar de evidência suficiente |
| Comandos | Relate chamadas, comandos, arquivos e escopo, adesão ao orçamento e consultas cuja saída sustentou a conclusão |
| Consumo | Registre métricas efetivamente fornecidas pela interface, com unidade. Use `indisponível` se ausentes. Mantenha essas métricas fora da pontuação |

Tempo de consulta e tempo total de uma sessão são medidas diferentes.
Registre-os separadamente quando disponíveis. Evite generalizar a
produtividade a partir de um par de sessões.
