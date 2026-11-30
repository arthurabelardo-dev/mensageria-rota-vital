import os

import boto3


# Cliente exclusivo do emulador local, com credenciais fictícias.
sqs = boto3.client(
    "sqs", endpoint_url="http://127.0.0.1:9324", region_name="us-east-1",
    aws_access_key_id="local", aws_secret_access_key="local",
)
nome = os.getenv("FILA", "guias")


def url_fila():
    return sqs.get_queue_url(QueueName=nome)["QueueUrl"]


if __name__ == "__main__":
    url = sqs.create_queue(
        QueueName=nome, Attributes={"VisibilityTimeout": "15"}
    )["QueueUrl"]
    atributos = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["VisibilityTimeout"])
    print(f"Fila {nome} ativa | {url} | visibility timeout: {atributos['Attributes']['VisibilityTimeout']} s")
