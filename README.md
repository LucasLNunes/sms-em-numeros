# SMS em números

Projeto integrador de análise de dados. Usei mensagens reais da SMS Spam Collection para comparar duas formas de detectar spam. A primeira olha para medidas como tamanho e quantidade de dígitos. A segunda usa a frequência das palavras.

## Pergunta de pesquisa e resultados

**Usar as palavras de um SMS melhora a identificação de spam em relação a usar apenas características numéricas do texto?**

Nesta base, sim. O modelo com palavras alcançou **93,0% de F1** para spam, contra **87,0%** do modelo tabular. No mesmo teste, o modelo de palavras sinalizou 9 mensagens legítimas e deixou passar 13 spams. O tabular sinalizou 22 legítimas e deixou passar 20 spams.

O baseline, que classifica tudo como legítimo, chegou a **87,6% de acurácia** e deixou passar os 160 spams do teste. Isso ilustra por que usei F1 de spam como métrica principal.

![F1 de spam dos três modelos](docs/comparacao.svg)

## Página e automação

[Relatório no GitHub Pages](https://lucaslnunes.github.io/sms-em-numeros/)

[![Análise e GitHub Pages](https://github.com/LucasLNunes/sms-em-numeros/actions/workflows/analise.yml/badge.svg)](https://github.com/LucasLNunes/sms-em-numeros/actions/workflows/analise.yml)

[Código da análise](src/analisar.py) · [Tabela de métricas](docs/metricas.csv) · [Pergunta registrada antes da análise](docs/pergunta.md)

## Dados

- **Fonte:** Almeida, T. e Hidalgo, J. (2011). *SMS Spam Collection*. UCI Machine Learning Repository. [DOI 10.24432/C5CC84](https://doi.org/10.24432/C5CC84).
- **Obtenção:** 21 de dezembro de 2026. Foi utilizado o arquivo `SMSSpamCollection` do [pacote oficial da UCI](https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip). O código de coleta está em [data/coletar.py](data/coletar.py) e a análise confere a impressão SHA-256 do arquivo.
- **Licença dos dados:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A licença MIT do repositório se aplica ao código. O texto bruto é baixado na reprodução e fica fora do Git.

| Variável | Tipo | Significado |
|---|---|---|
| `classe` | Categórica | Rótulo da UCI. `spam` é mensagem indesejada. `ham` é legítima. |
| `texto` | Texto | Conteúdo do SMS, em geral em inglês. |
| Comprimento | Inteiro | Total de caracteres no texto normalizado. |
| Palavras | Inteiro | Quantidade de segmentos separados por espaços. |
| Proporção de dígitos | Numérica | Caracteres numéricos divididos pelo total de caracteres. |
| Exclamações e interrogações | Dois inteiros | Contagens separadas de `!` e `?`. |
| Símbolos monetários | Inteiro | Contagem total de `£`, `$` e `€`. |
| Vetor de palavras | Numérico esparso | Contagem dos tokens do vocabulário aprendido no treino. |

## Metodologia

1. Normalizei caixa e espaços. Das 5.574 linhas, ficaram 5.159 mensagens únicas. Nenhum grupo de duplicatas normalizadas tinha rótulos conflitantes. Fiz essa etapa antes da divisão para evitar que uma cópia da mesma mensagem aparecesse em treino e teste.
2. Separei 3.870 mensagens para treino e 1.289 para teste, com sorteio estratificado por classe e semente 42. O teste contém 160 spams.
3. Usei o **baseline** “sempre legítimo”. No **modelo tabular**, ajustei um Naive Bayes gaussiano sobre seis colunas numéricas. No **modelo de texto**, tokenizei as palavras, montei um Bag of Words com termos que apareceram em pelo menos dois documentos de treino e ajustei um Naive Bayes multinomial com suavização de Laplace. O vocabulário final tem 2.958 palavras.
4. Medi acurácia, precisão, recall e F1, além dos erros por classe. Precisão indica quantos alertas eram spams de verdade. Recall indica quantos dos spams foram encontrados. F1 resume a relação entre os dois. Registrei precisão zero para o baseline porque ele nunca prevê spam.

Referências de método: [Naive Bayes](https://scikit-learn.org/stable/modules/naive_bayes.html) e [extração de atributos de texto](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction). Os modelos foram implementados em Python usando apenas a biblioteca padrão.

## Reprodução

Requer Python 3.14.2, fixado no workflow, e acesso à UCI para a coleta. A análise foi executada em um ambiente virtual novo, sem pacotes externos, usando o arquivo oficial baixado pelo navegador. O ambiente local bloqueou a conexão do terminal com a UCI.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python data/coletar.py
python src/analisar.py
```

Abra `docs/index.html` no navegador. O script também gera `docs/metricas.csv`, `docs/comparacao.svg` e `docs/resumo.json`. Se a rede bloquear o script de coleta, baixe o ZIP oficial e extraia o arquivo `SMSSpamCollection` em `data/`. Não há chaves nem serviços pagos.

## Limitações e próximos passos

A base reúne SMS antigos de origens diferentes. Parte do spam veio de relatos de usuários no Reino Unido e muitas mensagens legítimas vieram de um corpus de Singapura. O modelo pode aprender marcas dessas fontes. Campanhas com textos parecidos ainda podem cair nos dois conjuntos, mesmo após remover duplicatas. A diferença observada vale para esta divisão e para essas duas combinações de atributos e modelos.

Uma mensagem legítima marcada como spam pode esconder uma informação importante. Eu testaria o modelo em mensagens mais recentes, em português, e separaria campanhas semelhantes antes de avaliar novamente. A página divulga apenas contagens e métricas, porque o texto original pode incluir telefones ou outros dados de pessoas.

**Custo:** leitura, treino e avaliação levaram cerca de **0,10 s** em uma execução local em CPU, sem contar o download. O pipeline usa **zero tokens de LLM** e não precisa de GPU.

## Autoria e contato

Lucas Nunes · [GitHub](https://github.com/LucasLNunes)

**Uso de IA:** usei o ChatGPT para propor o recorte do estudo, elaborar e revisar código, estruturar a documentação e montar a página e o workflow. As métricas são saídas da execução do código sobre o conjunto oficial. A coleta, a análise e a geração da página são reproduzíveis sem um modelo de linguagem.
