# O hash que a VM vê e o significado que o programa lhe dá

Nota de projeto de Diego e Codex · hipótese em investigação

> Estamos começando a separar o tipo físico do dado de sua identidade semântica.
>
> E isso pode ser muito mais valioso para nosso objetivo de refatoração do que criar novos tipos de dados na máquina virtual.

O hash continua sendo um hash Harbour convencional. A pergunta que cabe à
ferramenta é qual conceito do programa aquele valor representa naquele uso.
Queremos preservar a representação em memória, a passagem de argumentos e
a integração com bibliotecas. O conhecimento adicional pode existir apenas
durante a compilação e a análise.

## Um exemplo que vale preservar

Um produto e um serviço podem ter exatamente as mesmas chaves e os mesmos
tipos de valor. Mesmo assim, mudar o nome da chave de preço dos produtos
pode ser uma decisão exclusiva do catálogo de produtos.

* A **identidade nominal** diz qual declaração dá significado ao campo.
  É o que importa para escolher os usos atingidos pela renomeação.
* A **compatibilidade estrutural** pergunta se os campos disponíveis bastam
  para uma operação. Uma rotina que lê um preço pode servir aos dois.

Aceitar ambos em uma operação não autoriza editar a chave de ambos.
Se uma única linha da rotina comum lê a chave dos dois, trocar o texto
naquela linha afetaria também o serviço. A mesma questão aparece em uma
regra de pré-processamento compartilhada por vários módulos.

## Critério para continuar

Quanto conhecimento conseguimos propagar a partir de poucas declarações
explícitas, sem repetir em contratos o programa inteiro? Queremos medir
o que se ganha e onde a informação se perde. Um nome de variável, chaves
iguais e um único chamador observado não provam identidade universal.

O [experimento 23](shapes.md) distinguiu campos usando contratos explícitos
nos retornos e parâmetros de uma amostra controlada. A compatibilidade
estrutural geral e a segurança de uma renomeação em todo um sistema seguem
em aberto. Esta nota preserva uma direção de pesquisa, sem compromisso
com sintaxe nova, imutabilidade ou um tipo nativo.
