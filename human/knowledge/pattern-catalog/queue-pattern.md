# Pattern: Message Queue

## Overview
Message queues enable asynchronous communication between services, decoupling producers and consumers.

## Benefits
- Asynchronous processing
- Load leveling
- Fault tolerance
- Service decoupling
- Scale independently

## Implementation

### RabbitMQ
```
python
import pika

connection = pika.BlockingConnection(
    pika.ConnectionParameters('localhost')
)
channel = connection.channel()
channel.queue_declare(queue='task_queue', durable=True)

channel.basic_publish(
    exchange='',
    routing_key='task_queue',
    body=message,
    properties=pika.BasicProperties(delivery_mode=2)
)
```

### Kafka
```
python
from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

producer.send('events', {'event': 'user_created', 'id': 123})
```

## Patterns

### Pub/Sub
- One message, multiple consumers
- Topic-based filtering

### Point-to-Point
- One message, one consumer
- Queue-based

## Best Practices
- Idempotent consumers
- Handle failures gracefully
- Monitor queue depth
- Set TTL for messages
- Use dead letter queues
