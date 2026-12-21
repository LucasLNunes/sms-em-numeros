"""Gera o relatório estático a partir da avaliação."""
from html import escape


def pct(valor):
    return f"{100 * valor:.1f}%".replace(".", ",")


def desenhar(saida, metricas):
    cores = ("#728494", "#46758c", "#0a8064")
    linhas = []
    for indice, (cor, item) in enumerate(zip(cores, metricas)):
        y = 76 + 55 * indice
        tamanho = 340 * item["f1"]
        linhas.append(f'<text x="20" y="{y + 18}">{escape(item["modelo"])}</text>')
        linhas.append(f'<rect x="190" y="{y}" width="340" height="25" rx="4" fill="#e9eff0"/>')
        linhas.append(f'<rect x="190" y="{y}" width="{tamanho:.1f}" height="25" rx="4" fill="{cor}"/>')
        linhas.append(f'<text x="545" y="{y + 18}">{pct(item["f1"])}</text>')
    grafico = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 625 245" role="img" aria-label="F1 de spam por modelo">'
    grafico += '<rect width="625" height="245" rx="12" fill="#ffffff"/>'
    grafico += '<g fill="#173a42" font-family="system-ui, sans-serif" font-size="16">'
    grafico += '<text x="20" y="39" font-size="22" font-weight="bold">F1 para spam no conjunto de teste</text>'
    grafico += "".join(linhas) + "</g></svg>"
    (saida / "comparacao.svg").write_text(grafico, encoding="utf-8")


def gerar_pagina(saida, resumo, metricas):
    desenhar(saida, metricas)
    _, numeros, palavras = metricas
    diferenca = palavras["f1"] - numeros["f1"]
    sentido = "ganhou" if diferenca >= 0 else "perdeu"
    frase = f"O modelo de palavras {sentido} {100 * abs(diferenca):.1f} pontos percentuais de F1 em relação ao numérico."
    linhas = []
    for item in metricas:
        taxas = "".join(f"<td>{pct(item[chave])}</td>" for chave in ("acuracia", "precisao", "recall", "f1"))
        erros = f'<td>{item["fp"]}</td><td>{item["fn"]}</td>'
        linhas.append(f'<tr><th scope="row">{escape(item["modelo"])}</th>{taxas}{erros}</tr>')
    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SMS em números | Projeto integrador</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#f1f5f4;color:#183941;font:16px/1.6 system-ui,sans-serif}}
main{{max-width:920px;margin:auto;padding:48px 20px 64px}} header{{background:#173b42;color:#f1fcf8;border-radius:20px;padding:clamp(22px,6vw,52px)}}
h1{{font-size:clamp(2rem,6vw,3.6rem);line-height:1.1;margin:10px 0}} h2{{margin:0 0 12px}}
section{{background:#fff;border-radius:16px;margin-top:20px;padding:clamp(16px,4vw,32px)}} img{{display:block;width:100%;max-width:650px;margin:auto}}
.table{{overflow-x:auto}} table{{width:100%;border-collapse:collapse;text-align:left;white-space:nowrap}} th,td{{padding:10px;border-bottom:1px solid #dce6e3}}
a{{color:#08765d}} footer{{padding-top:22px}} p:last-child{{margin-bottom:0}}
</style></head>
<body><main>
<header><small>Projeto integrador · Lucas Nunes</small><h1>SMS em números</h1>
<p>As palavras de um SMS ajudam a separar spam de mensagens legítimas melhor que os sinais numéricos?</p></header>
<section><h2>Resultado</h2><p>{frase}</p>
<img src="comparacao.svg" alt="F1 de spam dos três modelos. Os valores também estão na tabela.">
<div class="table"><table><thead><tr><th>Modelo</th><th>Acurácia</th><th>Precisão</th><th>Recall</th><th>F1</th><th>FP</th><th>FN</th></tr></thead>
<tbody>{"".join(linhas)}</tbody></table></div>
<p>O baseline acerta muitos casos porque a maioria é legítima. Seu recall de spam é zero. FP é uma mensagem legítima sinalizada. FN é um spam que passou.</p>
<p>Com palavras, {palavras["fp"]} mensagens legítimas foram sinalizadas e {palavras["fn"]} spams passaram. Com sinais numéricos, foram {numeros["fp"]} e {numeros["fn"]}, respectivamente.</p>
<a href="metricas.csv">Baixar métricas em CSV</a></section>
<section><h2>Como fiz a comparação</h2><p>Usei {resumo["unicas"]} mensagens únicas da SMS Spam Collection. Separei {resumo["treino"]} para treino e {resumo["teste"]} para teste, preservando a proporção de classes. No teste, {resumo["spam_teste"]} mensagens eram spam.</p>
<p>Comparei uma regra que sempre prevê “legítimo”, um Naive Bayes com seis sinais numéricos e um Naive Bayes com contagem de palavras. Os dois modelos usaram o mesmo conjunto de teste.</p></section>
<section><h2>Até onde o resultado vale</h2><p>A coleção reúne SMS antigos em inglês. Fontes diferentes para spam e mensagens legítimas, campanhas parecidas e uma única divisão podem influenciar os resultados. O desempenho em mensagens atuais em português precisa de avaliação própria.</p>
<p>O processamento roda em CPU, sem GPU, APIs pagas ou consumo de tokens. A página publica apenas resultados agregados.</p></section>
<footer>Fonte: <a href="https://doi.org/10.24432/C5CC84">SMS Spam Collection, UCI</a> · CC BY 4.0</footer>
</main></body></html>
"""
    (saida / "index.html").write_text(pagina, encoding="utf-8")
