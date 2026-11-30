# Rota Vital • Mensageria

Uma fila recebe pedidos de transporte de um hospital fictício. O produtor publica 20 pedidos com identificador e um sem identificador. Cada consumidor retira uma mensagem por vez, gera a guia no console e confirma o processamento com `DeleteMessage`. O pedido inválido fica disponível para nova tentativa após 15 segundos.

[Vídeo da execução (40 s)](evidencias/demonstracao.mp4) · [Captura com um consumidor](evidencias/teste-1.png) · [Captura com dois consumidores](evidencias/teste-2.png)

## Como executar

O caminho utilizado foi o ElasticMQ local com Docker Compose, Python e boto3. A porta 9324 fica acessível apenas no computador. As credenciais fictícias em `fila.py` servem para o emulador. Os comandos abaixo usam PowerShell na pasta deste repositório, com o Docker em execução.

```powershell
docker compose up -d
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python fila.py
.\.venv\Scripts\python consumidor.py
```

Quando o consumidor mostrar “aguardando pedidos”, abra outro terminal na mesma pasta e rode o produtor.

```powershell
.\.venv\Scripts\python produtor.py
```

Aguarde a segunda ocorrência do mesmo ID inválido. Pare o consumidor com Ctrl+C. Para testar com dois consumidores, use uma fila nova. Execute o bloco abaixo em um terminal.

```powershell
$env:FILA = "guias-dupla"
.\.venv\Scripts\python fila.py
.\.venv\Scripts\python consumidor.py
```

Em outro terminal, defina a mesma variável e inicie a segunda instância.

```powershell
$env:FILA = "guias-dupla"
.\.venv\Scripts\python consumidor.py
```

Em um terceiro terminal, publique os pedidos quando os dois consumidores estiverem aguardando.

```powershell
$env:FILA = "guias-dupla"
.\.venv\Scripts\python produtor.py
```

Para repetir com filas limpas, escolha um novo valor de `FILA` em todos os terminais. Ao terminar, interrompa os consumidores com Ctrl+C e execute `docker compose down`. O serviço usa armazenamento em memória.

## Resultados

| Execução | Guias confirmadas | Reentrega do pedido inválido |
| --- | --- | --- |
| [Um consumidor](evidencias/teste-1.txt) | 20 pelo PID 4968 | 13:04:52 e 13:05:07 |
| [Dois consumidores](evidencias/teste-2.txt) | 10 pelo PID 21160 e 10 pelo PID 22512 | 13:05:11 e 13:05:26 |

## Respostas

**1. Por que apagar a mensagem depois de processar?** A exclusão confirma que a guia foi gerada. Se o processo apagar o pedido primeiro e falhar antes de gerar a guia, nenhum outro consumidor poderá recuperar esse pedido da fila. Se falhar antes de confirmar, outro consumidor poderá tentar novamente.

**2. Como o trabalho foi dividido? A ordem foi mantida?** Nesta execução, o PID 22512 confirmou os pedidos ímpares e o PID 21160 confirmou os pares. O registro conjunto mostrou R-001 até R-020 em sequência. A divisão pode mudar em outra execução. A fila Standard do SQS oferece ordenação por melhor esforço, portanto o consumidor precisa aceitar pedidos fora de ordem. [Documentação do Amazon SQS](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html)

**3. Como lidar com entregas duplicadas?** Uma falha entre emitir a guia e confirmar a mensagem pode causar uma segunda entrega do mesmo pedido. Para tornar a emissão idempotente em produção, usaria `requisicaoId` como chave única na tabela de guias. Em uma transação, o consumidor tentaria inserir a guia. Se a chave já existisse, recuperaria a guia anterior. Só confirmaria a mensagem após a transação. Nesta demonstração, a emissão é registrada no console.

**4. O que o visibility timeout mostrou? Para que serve uma DLQ?** Ao receber um pedido, o consumidor tem 15 segundos de exclusividade temporária no emulador. O pedido sem identificador falhou na validação e ficou sem confirmação. No teste com dois consumidores, o mesmo ID reapareceu 15 segundos depois, com o contador de recebimentos passando de 1 para 2. Uma fila de mensagens mortas (DLQ) permite separar pedidos que ultrapassaram um limite de tentativas para investigar o erro e reprocessá-los depois. Aqui a mensagem continua na fila de origem para demonstrar a reentrega.

**5. O que muda para o hospital?** Na chamada síncrona, o hospital espera a emissão e recebe o resultado ou o erro na própria chamada. Uma indisponibilidade no emissor impede a conclusão imediata. Com a fila, o hospital pode receber um protocolo assim que o pedido é aceito. Os consumidores podem absorver picos e retomar o processamento após uma falha. Em troca, a guia pode ficar pendente, e o sistema precisa acompanhar seu estado, tratar duplicatas e informar o resultado ao hospital.

## Uso de IA

O Codex foi usado para implementar os scripts, executar os cenários, capturar a demonstração e redigir o README. A validação incluiu a consulta do timeout na fila, a contagem das 20 confirmações em cada execução, a identificação dos dois processos pelo PID e a comparação do ID, dos horários e do contador nas duas entregas do pedido inválido. Os registros completos estão em `evidencias/`.
