import json
from sqlalchemy.orm import Session
from app.models.question_bank import QuestionBankItem
from app.database.session import SessionLocal, Base, engine

INITIAL_QUESTIONS = [
    # 1. Python
    {
        "title": "Python GIL & Concurrency Model",
        "question_text": "Explain Python's Global Interpreter Lock (GIL). Why does it exist, how does it impact CPU-bound vs I/O-bound multithreaded applications, and what alternatives exist?",
        "category": "Python",
        "difficulty": "Intermediate",
        "role_relevance": "Python Developer, Backend Developer",
        "key_concepts": ["GIL", "CPython Memory Management", "Reference Counting", "Multiprocessing", "asyncio"],
        "sample_answer": "The Global Interpreter Lock (GIL) is a mutex used by CPython to ensure only one thread executes Python bytecode at any moment. This simplifies CPython's reference counting memory management, preventing race conditions. For I/O-bound operations, threads release the GIL during syscalls, making threading effective. For CPU-bound workloads, the GIL causes contention; engineers resolve this using the `multiprocessing` module (distinct memory spaces) or asynchronous runtimes (`asyncio`), or using free-threaded Python (PEP 703)."
    },
    {
        "title": "Python Generators and Memory Efficiency",
        "question_text": "How do Python generators work under the hood using the `yield` statement, and how do they differ in memory footprint compared to list comprehensions when processing gigabyte-scale datasets?",
        "category": "Python",
        "difficulty": "Beginner",
        "role_relevance": "Python Developer, Data Engineer",
        "key_concepts": ["Generators", "yield keyword", "Iterator Protocol", "Lazy Evaluation", "Memory Footprint"],
        "sample_answer": "Generators implement the Python iterator protocol using the `yield` statement. When called, a generator function suspends state (stack frame, local variables) and yields control back to the caller instead of computing all elements upfront. Unlike list comprehensions that allocate memory for the entire sequence in RAM (O(N)), generators yield elements lazily on demand (O(1) memory), making them crucial for streaming large files or continuous data pipelines."
    },
    {
        "title": "Metaclasses and Descriptors in Python",
        "question_text": "What are Python descriptors and metaclasses? Provide a real-world scenario where you would implement `__get__`, `__set__`, or `__new__` on a custom metaclass.",
        "category": "Python",
        "difficulty": "Advanced",
        "role_relevance": "Python Developer, Software Engineer",
        "key_concepts": ["Descriptors", "Metaclasses", "type.__new__", "ORM Field Binding", "Attribute Lookup Order"],
        "sample_answer": "Descriptors are objects that define `__get__`, `__set__`, or `__delete__` methods, customizing attribute access behavior (how `@property`, `@classmethod`, and ORM fields work). Metaclasses are the classes of classes (subclasses of `type`) that intercept class creation via `__new__` or `__init__`. A classic use case is building an ORM like SQLAlchemy/Django, where a metaclass inspects class attributes to register database columns, relationships, and table metadata dynamically."
    },

    # 2. Java
    {
        "title": "Java Garbage Collection & Heap Generations",
        "question_text": "Explain the generational garbage collection hypothesis in the JVM. How are the Eden, Survivor, and Tenured spaces managed by modern collectors like G1 GC?",
        "category": "Java",
        "difficulty": "Intermediate",
        "role_relevance": "Java Developer, Backend Developer",
        "key_concepts": ["JVM Heap", "Generational Hypothesis", "Eden & Survivor", "Tenured Space", "G1 GC", "Stop-The-World"],
        "sample_answer": "The generational hypothesis posits that most Java objects die shortly after creation. JVM heap is divided into Young Generation (Eden and two Survivor spaces: S0, S1) and Old (Tenured) Generation. New objects are allocated in Eden; survivors of Minor GCs are copied between Survivor spaces with aging thresholds until promoted to Tenured. G1 GC partitions the heap into equal-sized regions and targets regions with the most garbage first within user-configured pause time goals."
    },
    {
        "title": "Java Memory Model & Volatile vs Synchronized",
        "question_text": "Describe the Java Memory Model (JMM) happens-before relationship. What is the precise guarantee provided by the `volatile` keyword compared to `synchronized` blocks?",
        "category": "Java",
        "difficulty": "Advanced",
        "role_relevance": "Java Developer, Software Engineer",
        "key_concepts": ["Java Memory Model", "volatile", "happens-before", "Memory Barriers", "Atomic Operations", "CAS"],
        "sample_answer": "The JMM defines how threads interact through memory and when updates by one thread are visible to others. `volatile` guarantees visibility and ordering (preventing instruction reordering via memory fences/barriers), ensuring reads/writes go directly to main memory rather than CPU caches. However, `volatile` does not provide mutual exclusion or atomicity for compound operations (e.g., `count++`). `synchronized` guarantees visibility, ordering, AND mutual exclusion via monitor locks."
    },

    # 3. SQL
    {
        "title": "SQL Window Functions vs Group By",
        "question_text": "What is the key difference between `GROUP BY` and SQL Window Functions (`OVER(...)`)? Provide an example demonstrating `DENSE_RANK()` and `LEAD()`.",
        "category": "SQL",
        "difficulty": "Intermediate",
        "role_relevance": "SQL Developer, Full Stack Developer, Data Engineer",
        "key_concepts": ["Window Functions", "OVER clause", "PARTITION BY", "DENSE_RANK", "LEAD/LAG", "Row Preservation"],
        "sample_answer": "`GROUP BY` collapses multiple rows into a single summary row, losing individual row identities. Window functions perform calculations across a partition of rows while preserving each individual row in the result set. Example: `SELECT emp_id, dept, salary, DENSE_RANK() OVER(PARTITION BY dept ORDER BY salary DESC) as rank, LEAD(salary, 1) OVER(PARTITION BY dept ORDER BY salary DESC) as next_salary FROM employees;` retains all employee records while exposing ranking and adjacent row values."
    },
    {
        "title": "SQL Index Internals & Execution Plans",
        "question_text": "How do B-Tree indexes work in relational databases? When can adding an index hurt performance, and what signals in an `EXPLAIN ANALYZE` output indicate a missing index?",
        "category": "SQL",
        "difficulty": "Advanced",
        "role_relevance": "SQL Developer, Backend Developer",
        "key_concepts": ["B-Tree Indexes", "Clustered vs Secondary Index", "Seq Scan vs Index Scan", "Write Amplification", "EXPLAIN ANALYZE"],
        "sample_answer": "B-Tree indexes maintain a balanced tree of ordered keys and tuple identifiers, allowing O(log N) searches, range scans, and sorting. They degrade write performance (INSERT/UPDATE/DELETE) due to index maintenance and page splits (write amplification), and consume storage. In `EXPLAIN ANALYZE`, high execution time associated with `Seq Scan` on a large table with low selectivity filters, or high disk I/O cost indicates a missing or unutilized index."
    },

    # 4. DBMS
    {
        "title": "ACID Properties & Transaction Isolation Levels",
        "question_text": "Detail the 4 ACID properties. Then explain the 4 ANSI SQL isolation levels (Read Uncommitted, Read Committed, Repeatable Read, Serializable) and the phenomena each prevents.",
        "category": "DBMS",
        "difficulty": "Intermediate",
        "role_relevance": "Backend Developer, Software Engineer",
        "key_concepts": ["ACID", "Dirty Reads", "Non-Repeatable Reads", "Phantom Reads", "MVCC", "Serializable"],
        "sample_answer": "ACID stands for Atomicity (all-or-nothing), Consistency (state transitions respect constraints), Isolation (concurrent transactions execute independently), and Durability (committed changes persist). Isolation levels prevent anomalies: Read Uncommitted permits Dirty Reads. Read Committed prevents Dirty Reads. Repeatable Read prevents Dirty & Non-Repeatable Reads. Serializable prevents all anomalies including Phantom Reads and Write Skew using two-phase locking (2PL) or Serializable Snapshot Isolation (SSI)."
    },

    # 5. Operating Systems
    {
        "title": "Process vs Thread & Virtual Memory Paging",
        "question_text": "What is the structural difference between a process and a thread? Explain how the MMU and Page Tables translate virtual addresses to physical frames and what triggers a Page Fault.",
        "category": "Operating Systems",
        "difficulty": "Intermediate",
        "role_relevance": "Software Engineer, Backend Developer",
        "key_concepts": ["Virtual Memory", "MMU", "Page Tables", "TLB", "Page Fault", "Context Switching"],
        "sample_answer": "A process is an isolated execution context with its own private address space, file descriptors, and heap. A thread is a lightweight execution unit inside a process sharing the same address space and heap, with its own stack and registers. The Memory Management Unit (MMU) uses multi-level Page Tables (cached via TLB) to translate virtual addresses into physical RAM frames. When an address is accessed whose valid bit is 0 (swapped to disk or not allocated), a Page Fault interrupt occurs, prompting the OS kernel to load the page from disk into RAM."
    },

    # 6. Computer Networks
    {
        "title": "TCP 3-Way Handshake, 4-Way Teardown & TIME_WAIT",
        "question_text": "Walk through the TCP 3-way handshake and 4-way teardown. Why is the `TIME_WAIT` state necessary on the client side, and what happens if sockets linger too long?",
        "category": "Computer Networks",
        "difficulty": "Intermediate",
        "role_relevance": "Backend Developer, Software Engineer",
        "key_concepts": ["SYN/ACK Handshake", "FIN/ACK Teardown", "TIME_WAIT (2MSL)", "Delayed Packets", "Ephemeral Port Exhaustion"],
        "sample_answer": "Handshake: Client sends SYN(seq=x); Server sends SYN-ACK(seq=y, ack=x+1); Client sends ACK(ack=y+1). Teardown: Sender sends FIN; Receiver sends ACK; Receiver sends FIN; Sender sends ACK. The sender enters `TIME_WAIT` for 2MSL (Maximum Segment Lifetime) to ensure the final ACK reached the receiver (retransmitting if lost) and to prevent lingering duplicate packets from a previous connection corrupting a newly opened socket with the same 4-tuple. High connection turnover can lead to ephemeral port exhaustion."
    },

    # 7. Data Structures
    {
        "title": "Hash Map Collision Resolution & Rehashing",
        "question_text": "How do Hash Tables handle hash collisions? Compare Separate Chaining with Open Addressing (Linear Probing), and explain the time complexity amortized analysis during rehashing.",
        "category": "Data Structures",
        "difficulty": "Intermediate",
        "role_relevance": "Software Engineer, Full Stack Developer",
        "key_concepts": ["Hash Table", "Collision Resolution", "Separate Chaining", "Open Addressing", "Load Factor", "Amortized O(1)"],
        "sample_answer": "Hash collisions occur when distinct keys produce identical bucket indices. In Separate Chaining, each bucket points to a linked list or red-black tree (e.g., Java 8 HashMap uses trees when chain exceeds 8). In Open Addressing, collisions are placed in alternate open slots via linear probing, quadratic probing, or double hashing. When the load factor exceeds a threshold (e.g., 0.75), rehashing doubles the table and re-indexes all keys in O(N) time; however, across N insertions, average cost per operation remains amortized O(1)."
    },

    # 8. HTML/CSS/JavaScript
    {
        "title": "JavaScript Event Loop & Microtasks vs Macrotasks",
        "question_text": "Explain the JavaScript Event Loop, Call Stack, Microtask Queue (Promises, queueMicrotask), and Macrotask Queue (setTimeout, I/O). In what order will code execute?",
        "category": "HTML/CSS/JavaScript",
        "difficulty": "Intermediate",
        "role_relevance": "Frontend Developer, Full Stack Developer",
        "key_concepts": ["Event Loop", "Call Stack", "Microtasks (Promises)", "Macrotasks (Timers)", "Render Pipeline"],
        "sample_answer": "JavaScript runs single-threaded with an event loop. Synchronous code executes on the Call Stack. Asynchronous callbacks are queued: Microtasks (resolved Promises, `queueMicrotask`, MutationObserver) have higher priority than Macrotasks (`setTimeout`, `setInterval`, I/O). After every Call Stack completion, the event loop drains the ENTIRE Microtask queue before rendering or picking the next Macrotask. Thus, a resolved Promise callback runs before a `setTimeout(..., 0)`."
    },

    # 9. HR
    {
        "title": "Managing Conflicting Deadlines & Priorities",
        "question_text": "How do you handle situations where two high-priority stakeholders demand conflicting deliverables with the same deadline? Walk me through your communication and prioritization process.",
        "category": "HR",
        "difficulty": "Beginner",
        "role_relevance": "Software Engineer, Full Stack Developer, All Roles",
        "key_concepts": ["Stakeholder Communication", "Impact vs Effort", "Transparency", "Expectation Management"],
        "sample_answer": "First, I refrain from making unilateral commitments. I assess the scope, business value, technical dependencies, and risk for both requests. Next, I bring both stakeholders together (or loop in my engineering manager) with a transparent breakdown of timeline estimates and trade-offs. I present constructive alternatives: phased delivery, delivering MVP features first, or reallocating auxiliary tasks. Transparent, proactive communication ensures alignment without burning out the team or dropping critical quality gates."
    },

    # 10. Behavioral Questions
    {
        "title": "Navigating a Technical Failure or Outage (STAR Method)",
        "question_text": "Describe a time when a system you deployed broke in production or caused an unexpected outage. How did you react, what was the recovery process, and what blameless post-mortem actions followed?",
        "category": "Behavioral Questions",
        "difficulty": "Intermediate",
        "role_relevance": "All Roles, Software Engineer, Backend Developer",
        "key_concepts": ["STAR Method", "Incident Management", "Blameless Post-Mortem", "Root Cause Analysis", "Observability"],
        "sample_answer": "Using the STAR method: Situation - A caching misconfiguration caused high database lock contention following a major feature release. Task - As lead on-call, my responsibility was mitigating user downtime immediately. Action - I initiated the rollback pipeline within 6 minutes, drained connection pools, and notified stakeholders via status page. Once stable, I traced the regression to an unindexed foreign key in a heavy join. Result - We recovered within 12 minutes with zero data loss. I conducted a blameless post-mortem, integrated automated index verification into our CI test suite, and added Prometheus alerts for connection saturation."
    }
]

def seed_question_bank(db: Session = None):
    should_close = False
    if db is None:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        should_close = True

    try:
        existing_count = db.query(QuestionBankItem).count()
        if existing_count == 0:
            for item in INITIAL_QUESTIONS:
                q_item = QuestionBankItem(
                    title=item["title"],
                    question_text=item["question_text"],
                    category=item["category"],
                    difficulty=item["difficulty"],
                    role_relevance=item["role_relevance"],
                    key_concepts=json.dumps(item["key_concepts"]),
                    sample_answer=item["sample_answer"]
                )
                db.add(q_item)
            db.commit()
            print(f"Successfully seeded {len(INITIAL_QUESTIONS)} questions into the Question Bank.")
        else:
            print(f"Question Bank already contains {existing_count} items. Skipping seeding.")
    finally:
        if should_close:
            db.close()

if __name__ == "__main__":
    seed_question_bank()
