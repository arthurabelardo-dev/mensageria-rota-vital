import json
import os
from datetime import datetime

from fila import sqs, url_fila


def registrar(texto):
    print(f"{datetime.now():%H:%M:%S} PID {os.getpid()} | {texto}", flush=True)


def processar(pedido):
    if not pedido.get("requisicaoId"):
        raise ValueError("sem requisicaoId")
    return f"guia G-{pedido['requisicaoId']} para {pedido['hospital']}"


def consumir():
    url = url_fila()
    registrar("aguardando pedidos")
    while True:
        lote = sqs.receive_message(
            QueueUrl=url, MaxNumberOfMessages=1, WaitTimeSeconds=10,
            MessageSystemAttributeNames=["ApproximateReceiveCount"],
        )
        for mensagem in lote.get("Messages", []):
            try:
                guia = processar(json.loads(mensagem["Body"]))
            except (ValueError, KeyError) as erro:
                contagem = mensagem["Attributes"]["ApproximateReceiveCount"]
                registrar(f"falha: {erro} | ID {mensagem['MessageId']} | recebimento {contagem}")
                continue
            sqs.delete_message(QueueUrl=url, ReceiptHandle=mensagem["ReceiptHandle"])
            registrar(f"{guia} | confirmada")


if __name__ == "__main__":
    try:
        consumir()
    except KeyboardInterrupt:
        pass
