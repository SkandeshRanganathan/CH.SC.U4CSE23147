# Notification System Design

## Introduction

This document describes the design of a backend system for handling notifications at scale. The goal is to reliably deliver different types of notifications (events, placements, results, general updates) while keeping the system fast, fault-tolerant, and easy to debug.

Instead of handling everything synchronously, the system is built using an asynchronous flow so that spikes in traffic don’t affect overall performance.

---

## Requirements

### Functional

* Accept notifications from internal services
* Each notification contains: id, type, message, timestamp
* Allow users to fetch their past notifications
* Deliver notifications in near real-time

### Non-Functional

* Should handle sudden spikes in load
* Should not lose notifications on failure
* High-priority notifications must be delivered quickly
* System should be easy to monitor and debug

---

## High-Level Approach

The system is designed around an event-driven model.

Instead of directly sending notifications when they are created, we push them into a queue and process them asynchronously. This avoids blocking and improves scalability.

Main components:

* API layer (receives and serves requests)
* Queue (Kafka or RabbitMQ)
* Worker services (process and deliver notifications)
* Database (stores notification history)
* Cache (used for quick lookups and active connections)

---

## How It Works (Flow)

1. A service sends a notification request to the API.
2. The API validates the request and stores a basic record.
3. The notification is pushed into a message queue.
4. A worker picks it up and decides how it should be delivered.
5. Another worker actually sends the notification.
6. Final status is updated in the database.

This separation ensures that even if delivery is slow, the system continues accepting new requests.

---

## Storage Design

Notifications are stored per user so that fetching history is efficient.

Each record includes:

* id
* user_id
* type
* message
* status (pending, delivered, failed)
* timestamp

Storing data this way allows quick retrieval of recent notifications without scanning the entire dataset.

---

## API Design

### Create Notification

POST /notifications

Example:

```json
{
  "user_id": "u123",
  "type": "placement",
  "message": "You are shortlisted"
}
```

Response:

```json
{
  "id": "n456",
  "status": "queued"
}
```

---

### Fetch Notifications

GET /notifications?user_id=u123

Response:

```json
{
  "data": [
    {
      "id": "n456",
      "type": "placement",
      "message": "You are shortlisted",
      "timestamp": "2026-05-06T10:15:30Z"
    }
  ]
}
```

---

## Scalability Considerations

* Services are stateless, so we can scale horizontally
* Queue ensures load is distributed across workers
* Partitioning by user ensures ordering of notifications per user
* Cache reduces repeated database access

---

## Failure Handling

* Messages are not removed from the queue until processed
* Failed deliveries are retried
* Repeated failures are moved to a separate queue for debugging
* System continues working even if one component fails

---

## Logging

All parts of the system use a shared logging utility:

```
Log(stack, level, package, message)
```

Examples:

* When a request is received
* When a message is pushed to the queue
* When delivery fails

This makes it easier to trace issues across services.

---

## Design Choice (Custom Idea)

Not all notifications need to be treated the same.

* High-priority notifications (like results) are sent immediately
* Low-priority notifications (like general updates) can be grouped

This reduces unnecessary load and avoids spamming users.

---

## Future Improvements

* Smarter delivery timing based on user activity
* Avoid duplicate notifications using unique request IDs
* Support multiple delivery channels (push, email, SMS)

---

## Conclusion

This system focuses on reliability and scalability by separating ingestion, processing, and delivery. Using a queue-based approach ensures that the system can handle real-world traffic without becoming a bottleneck, while structured logging helps in maintaining and debugging it effectively.
