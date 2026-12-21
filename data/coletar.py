"""Baixa a distribuição oficial da SMS Spam Collection."""
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
from io import BytesIO

URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
DESTINO = Path(__file__).with_name("SMSSpamCollection")


def coletar():
    with urlopen(URL, timeout=40) as resposta:
        arquivo = resposta.read()
    with ZipFile(BytesIO(arquivo)) as pacote:
        dados = pacote.read("SMSSpamCollection")
    dados.decode("utf-8")
    DESTINO.write_bytes(dados)
    print(f"Dados obtidos em {DESTINO.name}: {len(dados):,} bytes.")


if __name__ == "__main__":
    coletar()
