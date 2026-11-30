import json

from fila import sqs, url_fila


if __name__ == "__main__":
    url = url_fila()
    for numero in range(1, 21):
        pedido = {"requisicaoId": f"R-{numero:03}", "hospital": "H-Recife"}
        sqs.send_message(QueueUrl=url, MessageBody=json.dumps(pedido))
    resposta = sqs.send_message(QueueUrl=url, MessageBody=json.dumps({"hospital": "H-Recife"}))
    print(f"21 mensagens enviadas: 20 pedidos válidos e 1 inválido (ID {resposta['MessageId']}).")
