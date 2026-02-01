# rmq-scs

**rmq-scs** is a minimal, production-oriented backend service for asynchronous task processing.

It exposes a simple HTTP API to submit tasks, persists them in a database, and processes them asynchronously using a message queue and background workers.

The project focuses on **clear architecture**, **explicit data flow**, and **graceful lifecycle management**, rather than framework magic.

---

## Features

- Async HTTP API built with FastAPI
- Reliable task persistence in PostgreSQL
- Message-driven processing via RabbitMQ
- Background worker with graceful shutdown
- Explicit task lifecycle and status management
- Fully containerized with Docker Compose

---

## Architecture Overview

```

Client
↓
FastAPI (API)
↓
PostgreSQL      
↓         ↘
↓            RabbitMQ
↓         ↙
Worker
↓
PostgreSQL

```

### Design principles

- **Database as source of truth**  
  Task state is always persisted before processing.

- **Queue as a trigger, not storage**  
  Messages contain only task identifiers, not payloads.

- **Stateless API**  
  Easy horizontal scaling.

- **Explicit lifecycle**  
  Graceful startup and shutdown for all components.

---

## Task Lifecycle

Each task goes through the following states:

- `pending` — task created and persisted
- `processing` — task picked up by a worker
- `done` — successfully processed
- `failed` — processing error (extensible)

This lifecycle is fully stored and tracked in PostgreSQL.

---

## API

### Create a task

```

POST /tasks

````

**Request body**
```json
{
  "payload": "any arbitrary string"
}
````

**Response**

```json
{
  "task_id": "uuid"
}
```

The request returns immediately after the task is persisted and published to the queue.

---

## Worker Processing

* Workers consume task IDs from RabbitMQ
* Task state is updated to `processing`
* Processing is simulated with a random delay
* Result and final status are persisted
* No payload duplication between queue and database

Workers handle shutdown signals gracefully:

* stop consuming new messages
* finish in-flight tasks
* close RabbitMQ and database connections cleanly

---

## Technology Stack

* **Python 3.11**
* **FastAPI**
* **SQLAlchemy (async)**
* **PostgreSQL**
* **RabbitMQ**
* **aio-pika**
* **Docker & Docker Compose**

---

## Running the Project

### Prerequisites

* Docker
* Docker Compose

### Start services

```bash
docker-compose up --build
```

Services started:

* API: [http://localhost:8000](http://localhost:8000)
* RabbitMQ Management UI: [http://localhost:15672](http://localhost:15672)
  (guest / guest)

---

## Why RabbitMQ

RabbitMQ was chosen for this project because:

* It fits task-based workloads naturally
* Simple consumer semantics
* Low operational overhead
* Excellent visibility and tooling
* Predictable behavior for job queues

Kafka would be excessive here, as this system focuses on discrete tasks rather than event streaming.

---

## Scalability

This architecture scales naturally by:

* Adding more API instances (stateless)
* Adding more worker instances
* Tuning RabbitMQ prefetch limits
* Introducing read replicas for PostgreSQL

The system is designed so that scaling does not require architectural changes.

---

## Failure Considerations

Potential failure points include:

* Message broker unavailability
* Database outages
* Worker crashes during processing

The current design mitigates these by:

* Persisting task state before processing
* Using explicit status transitions
* Keeping the queue lightweight and idempotent

---

## Production Improvements

If evolved into a production system, the following would be added:

* Retry policies and dead-letter queues
* Idempotent task handling
* Observability (metrics, tracing, logs)
* Database migrations (Alembic)
* Authentication and rate limiting
* Backpressure and load shedding
* Health checks and readiness probes

---

## Philosophy

rmq-scs intentionally avoids heavy abstractions and hidden behavior.

The goal is to demonstrate:

* clear responsibility boundaries
* explicit state management
* predictable async behavior
* infrastructure awareness

Small, understandable systems scale better than clever ones.

---

## License

MIT
