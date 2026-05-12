# StudySync: Resilient Distributed Systems Analysis & Design

## PART 1: PROBLEM ANALYSIS

### Problem 1: Synchronization - Lost Update Anomaly

**Root Cause:**
The naive architecture uses a simple read-modify-write pattern without any coordination mechanism. When two users edit the same document:
1. User A reads document (version X)
2. User B reads document (version X) 
3. User A writes changes and saves
4. User B writes changes and saves (overwrites User A's work)

This is the **Lost Update anomaly** - a classic concurrency control issue in database systems.

**Where It Occurs:**
- In the document update endpoint (`PUT /api/documents/{id}`)
- At the database level: Last write wins, earlier write is silently discarded
- No version tracking or conflict detection

**Impact:**
- Users lose work silently with no notification
- Data inconsistency without audit trail
- ACID Isolation property violated

---

### Problem 2: Coordination - Webhook Reliability

**Root Cause:**
The system relies on Clerk webhooks for event coordination (subscription cancellation). However:
1. Network is unreliable - webhooks can drop
2. No idempotency mechanism - can't safely retry
3. No persistent event queue - dropped event is lost forever
4. Backend and Clerk fall out of sync permanently

**Where It Occurs:**
- Webhook endpoint receives event from Clerk
- Network failure between Clerk and backend
- No dead-letter queue or retry mechanism
- User premium status becomes inconsistent

**Impact:**
- User cancels subscription but stays premium forever
- System state diverges from reality
- No recovery mechanism

---

### Problem 3: Fault Tolerance - Synchronous External Dependency

**Root Cause:**
The LLM API call is synchronous and blocks the FastAPI thread:
1. User requests LLM generation
2. Server makes synchronous HTTP call to external API
3. API times out after 60 seconds
4. FastAPI thread is blocked for entire duration
5. Server accumulates blocked threads until it's unresponsive

**Where It Occurs:**
- In the LLM endpoint (`POST /api/llm/generate`)
- External API dependency (openai.com) with no timeout strategy
- No circuit breaker or fallback mechanism

**Impact:**
- Cascading failure: one slow API brings down entire service
- Thread pool exhaustion
- Denial of service for all users
- No graceful degradation

---

## PART 2: DESIGN SOLUTIONS & ARCHITECTURE

### Solution 1 (Problem 1: Synchronization) - Optimistic Locking with Versioning

**Architecture:**
```
OPTIMISTIC LOCKING SEQUENCE DIAGRAM

User A                    Server                  Database
  |                         |                         |
  |---(1) GET /doc -------->|                         |
  |                         |---(2) SELECT ---------->|
  |                         |<--(3) version=1 --------|
  |<--(4) version=1---------|                         |
  |                                                   |
  |---(5) PUT /doc ------->|                          |
  |   (content, version=1) |---(6) UPDATE WHERE v=1->|
  |                         |<--(7) OK, v=2 ---------|
  |<--(8) OK, version=2----|                         |
  |                                                   |

User B                    Server                  Database
  |                         |                         |
  |---(1) GET /doc -------->|                         |
  |                         |---(2) SELECT ---------->|
  |                         |<--(3) version=1 --------|
  |<--(4) version=1---------|                         |
  |       (stale copy)      |                         |
  |                         |                         |
  |---(5) PUT /doc ------->|                          |
  |   (content, version=1) |---(6) UPDATE WHERE v=1->|
  |                         |<--(7) CONFLICT --------|
  |<--(8) 409 CONFLICT-----|                         |
  |   (refresh and retry)  |                         |
```

**Implementation Details:**
- Each document has a `version` field (integer, starts at 1)
- Client sends version with update: `{"content": "...", "version": 3}`
- Server executes: `UPDATE documents SET content=?, version=version+1 WHERE id=? AND version=?`
- If WHERE clause matches, update succeeds and version increments
- If WHERE clause doesn't match (version mismatch), return 409 Conflict
- Client catches 409, fetches latest version, and retries

**Trade-offs (CAP Theorem):**
- **Consistency:** Strong - no lost updates
- **Availability:** High - no locks blocking reads
- **Latency:** Low - optimistic, no blocking
- **Trade-off:** Client must handle conflict resolution (retry logic)

---

### Solution 2 (Problem 2: Coordination) - Idempotency with Webhook Queue

**Architecture:**
```
1. Client sends webhook with idempotency-key header
2. Server checks: "Have I processed this idempotency-key before?"
   - YES: Return success immediately (idempotent)
   - NO: Process event and store in database
3. If processing fails, store in dead-letter queue
4. Separate service retries dead-letter events
5. Idempotency ensures duplicate calls are harmless
```

**Implementation:**
- `WebhookEvent` table stores: (idempotency_key, event_type, user_id, status)
- Clerk includes idempotency-key in header: `idempotency-key: user_sub_cancel_123`
- Before processing: `SELECT * FROM webhook_events WHERE idempotency_key = ?`
- If found with status='success', return success
- If not found, create new event with status='pending', process, update to 'success'
- If error, update to 'failed' for manual retry

**Dead-Letter Queue Strategy:**
- Failed events stored in same table with status='failed'
- Separate background job queries failed events every 60 seconds
- Retries with exponential backoff
- Alerts on persistent failures

**Trade-offs (CAP Theorem):**
- **Consistency:** Strong - eventual consistency guaranteed
- **Availability:** High - fallback to queue
- **Latency:** Higher - writes to queue first
- **Trade-off:** Events processed with slight delay, but guaranteed delivery

---

### Solution 3 (Problem 3: Fault Tolerance) - Circuit Breaker Pattern

**Architecture:**
```
CIRCUIT BREAKER STATE MACHINE

     CLOSED (normal)
       |     ↑
       | success
       |     ↑
       ↓     |
   [Execute Request]
       ↓ failure
       |
   Track Failure Count
       |
   failure_count >= 3?
       |
      YES
       |
       ↓
    OPEN (reject requests)
   Wait timeout_seconds (30s)
       |
       ↓
    HALF_OPEN (test recovery)
   Allow 1 request
       |
   ├─ SUCCESS → CLOSED
   └─ FAILURE → OPEN (restart timer)
```

**Implementation:**
- Three states: CLOSED (normal), OPEN (fail fast), HALF_OPEN (testing)
- Track failure_count and last_failure_time
- Threshold: 3 failures triggers OPEN
- Timeout: 30 seconds before trying HALF_OPEN
- Success in HALF_OPEN resets to CLOSED

**Fallback Strategy:**
```python
try:
    result = circuit_breaker.call(call_llm_api, prompt)
except CircuitBreakerOpen:
    return fallback_response()  # Cached response, default message
```

**Trade-offs (CAP Theorem):**
- **Consistency:** Eventual - fallback may be stale
- **Availability:** Very High - always returns something
- **Latency:** Very Low - fails fast, no waiting
- **Trade-off:** Accept stale data to maintain availability during outages

---

## CAP THEOREM SYNTHESIS

| Problem | Chosen Trade-off | Reasoning |
|---------|-----------------|-----------|
| **1. Sync** | Consistency > Availability | Financial data demands strong consistency; users can retry |
| **2. Coordination** | Availability + Eventual Consistency | Webhooks eventually delivered; fallback to queue |
| **3. Fault Tolerance** | Availability > Consistency | Prefer fallback responses over hanging; users understand degradation |

---

## CONCLUSION

These three patterns (Optimistic Locking, Idempotency, Circuit Breaker) are production-grade solutions used in systems like Amazon, Google, and Netflix. They address fundamental challenges in distributed systems without requiring complete redesigns.

---
*Report prepared as part of PDC Assignment: Building Resilient Distributed Systems*
