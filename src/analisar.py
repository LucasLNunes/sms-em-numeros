"""Compara texto e variáveis numéricas na detecção de spam."""
import csv
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, pvariance
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
SEMENTE = 42
CLASSES = ("ham", "spam")
DIGEST = "7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d"
PALAVRA = re.compile(r"[^\W\d_]{2,}", re.UNICODE)


def ler_dados():
    bruto = (ROOT / "data" / "SMSSpamCollection").read_bytes()
    if hashlib.sha256(bruto).hexdigest() != DIGEST:
        raise ValueError("O arquivo mudou desde a coleta documentada.")
    grupos = defaultdict(set)
    total = 0
    for linha in bruto.decode("utf-8").splitlines():
        classe, texto = linha.split("\t", 1)
        if classe not in CLASSES or not texto.strip():
            raise ValueError("Linha inesperada na base.")
        chave = " ".join(texto.casefold().split())
        grupos[chave].add(classe)
        total += 1
    dados = [(texto, next(iter(rotulos))) for texto, rotulos in grupos.items() if len(rotulos) == 1]
    return dados, total, sum(len(rotulos) > 1 for rotulos in grupos.values())


def dividir(dados):
    rng = random.Random(SEMENTE)
    treino, teste = [], []
    for classe in CLASSES:
        linhas = [(texto, rotulo) for texto, rotulo in dados if rotulo == classe]
        rng.shuffle(linhas)
        corte = round(len(linhas) * 0.25)
        teste.extend(linhas[:corte])
        treino.extend(linhas[corte:])
    return treino, teste


def sinais(texto):
    """Uma linha tabular com seis medidas calculadas por mensagem."""
    tamanho = len(texto)
    return (
        tamanho,
        len(texto.split()),
        sum(c.isdigit() for c in texto) / tamanho,
        texto.count("!"),
        texto.count("?"),
        sum(c in "£$€" for c in texto),
    )


def gaussian_nb(treino):
    estatisticas = {}
    for classe in CLASSES:
        linhas = [sinais(texto) for texto, rotulo in treino if rotulo == classe]
        estatisticas[classe] = (
            math.log(len(linhas) / len(treino)),
            [(mean(coluna), pvariance(coluna) + 1e-6) for coluna in zip(*linhas)],
        )

    def prever(texto):
        valores = sinais(texto)
        escores = {}
        for classe, (prior, medidas) in estatisticas.items():
            escores[classe] = prior - 0.5 * sum(
                math.log(2 * math.pi * variancia) + (valor - media) ** 2 / variancia
                for valor, (media, variancia) in zip(valores, medidas)
            )
        return max(escores, key=escores.get)

    return prever


def texto_nb(treino):
    """Bag of Words e Naive Bayes multinomial com suavização de Laplace."""
    ocorrencias = {classe: Counter() for classe in CLASSES}
    frequencia_docs = Counter()
    classes = Counter(rotulo for _, rotulo in treino)
    for texto, rotulo in treino:
        tokens = PALAVRA.findall(texto)
        ocorrencias[rotulo].update(tokens)
        frequencia_docs.update(set(tokens))
    vocabulario = {termo for termo, freq in frequencia_docs.items() if freq >= 2}
    totais = {
        classe: sum(ocorrencias[classe][termo] for termo in vocabulario) + len(vocabulario)
        for classe in CLASSES
    }

    def prever(texto):
        termos = Counter(termo for termo in PALAVRA.findall(texto) if termo in vocabulario)
        escores = {
            classe: math.log(classes[classe] / len(treino)) + sum(
                quantidade * math.log((ocorrencias[classe][termo] + 1) / totais[classe])
                for termo, quantidade in termos.items()
            )
            for classe in CLASSES
        }
        return max(escores, key=escores.get)

    return prever, len(vocabulario)


def medir(nome, teste, prever):
    pares = Counter((rotulo, prever(texto)) for texto, rotulo in teste)
    vp, fp = pares["spam", "spam"], pares["ham", "spam"]
    vn, fn = pares["ham", "ham"], pares["spam", "ham"]
    return {
        "modelo": nome,
        "acuracia": (vp + vn) / len(teste),
        "precisao": vp / (vp + fp) if vp + fp else 0,
        "recall": vp / (vp + fn),
        "f1": 2 * vp / (2 * vp + fn + fp),
        "vp": vp, "fp": fp, "vn": vn, "fn": fn,
    }


def analisar():
    inicio = perf_counter()
    dados, bruto, conflitos = ler_dados()
    treino, teste = dividir(dados)
    if {texto for texto, _ in treino} & {texto for texto, _ in teste}:
        raise ValueError("Há mensagens compartilhadas entre treino e teste.")
    prever_texto, vocabulario = texto_nb(treino)
    modelos = [
        ("Sempre legítimo", lambda texto: "ham"),
        ("Sinais numéricos", gaussian_nb(treino)),
        ("Palavras (BoW)", prever_texto),
    ]
    metricas = [medir(nome, teste, prever) for nome, prever in modelos]
    duracao = perf_counter() - inicio
    resumo = {
        "bruto": bruto, "unicas": len(dados), "conflitos": conflitos,
        "treino": len(treino), "teste": len(teste),
        "spam_teste": sum(rotulo == "spam" for _, rotulo in teste),
        "vocabulario": vocabulario, "semente": SEMENTE,
    }
    return resumo, metricas, duracao


def main():
    from publicar import gerar_pagina

    resumo, metricas, duracao = analisar()
    saida = ROOT / "docs"
    with (saida / "metricas.csv").open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=metricas[0])
        escritor.writeheader()
        escritor.writerows(metricas)
    (saida / "resumo.json").write_text(json.dumps(resumo, indent=2) + "\n", encoding="utf-8")
    gerar_pagina(saida, resumo, metricas)
    print(json.dumps(resumo, ensure_ascii=False))
    print(f"Tempo de leitura, treinamento e avaliação: {duracao:.2f} s")


if __name__ == "__main__":
    main()
