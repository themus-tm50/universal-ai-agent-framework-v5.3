# Pattern: Lambda Architecture

## Overview
Lambda Architecture combines batch and stream processing to handle massive data volumes with low latency.

## Components

### Batch Layer
- Computes batch views
- Complete dataset processing
- Runs periodically

### Speed Layer (Stream)
- Real-time processing
- Low latency updates
- Recent data only

### Serving Layer
- Merges batch and stream views
- Answers queries
- Scalable read

## Implementation

### Batch Processing
```
python
# Spark batch job
rdd = sc.textFile("hdfs://data")
counts = rdd.flatMap(lambda x: x.split()).map(lambda x: (x, 1)).reduceByKey(lambda a, b: a + b)
counts.saveAsTextFile("hdfs://output")
```

### Stream Processing
```
python
# Kafka Streams
stream = builder.stream('input')
counts = stream.flatMap(lambda x: x.split()).map(lambda x: (x, 1)).groupByKey().count()
counts.to('output')
```

## Benefits
- Fault tolerance
- Scalability
- Low latency
- Approximate results

## Use Cases
- Analytics dashboards
- Real-time alerts
- Recommendation engines
