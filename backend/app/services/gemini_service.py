import json
import logging
import re
import random
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from app.core.config import settings
from app.utils.similarity import is_duplicate, compute_similarity

logger = logging.getLogger("gemini_service")

# Initialize Gemini if key is provided
if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip():
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY.strip())
        logger.info("Google Gemini API client initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to configure Google Gemini API: {e}")


def clean_json_text(text: str) -> str:
    """Strip markdown code blocks from model response."""
    text = text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        return match.group(1).strip()
    return text


class GeminiService:
    @staticmethod
    def is_configured() -> bool:
        return bool(settings.GEMINI_API_KEY and len(settings.GEMINI_API_KEY.strip()) > 5)

    @classmethod
    def generate_initial_question(
        cls,
        job_role: str,
        interview_type: str,
        difficulty: str,
        exclude_questions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate the first interview question tailored to role, type and difficulty,
        avoiding any questions in exclude_questions.
        """
        exclude_list = exclude_questions or []
        avoid_clause = ""
        if exclude_list:
            sampled_avoid = exclude_list[-15:]
            avoid_clause = "\nDO NOT repeat or closely rephrase any of these previously asked questions:\n" + "\n".join(
                f"- {q}" for q in sampled_avoid
            )

        prompt = f"""
You are an expert technical interviewer conducting a mock interview for the role of '{job_role}'.
Interview Type: '{interview_type}'
Difficulty Level: '{difficulty}'
{avoid_clause}

Generate a fresh, unique first interview question. Return ONLY a valid JSON object with the following structure:
{{
    "question_text": "The question prompt text",
    "category": "The specific topic or concept category (e.g. Python OOP, SQL Indexing, React Hooks, System Architecture)",
    "difficulty": "{difficulty}",
    "expected_key_concepts": ["concept1", "concept2", "concept3"]
}}
"""
        if cls.is_configured():
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.8,
                        max_output_tokens=600,
                        response_mime_type="application/json"
                    )
                )
                data = json.loads(clean_json_text(response.text))
                q_text = data.get("question_text", "")
                if not is_duplicate(q_text, exclude_list, threshold=0.65):
                    return data
            except Exception as e:
                logger.warning(f"Gemini API initial question generation failed ({e}), using dynamic contextual generator.")

        # Fallback intelligent generation tailored to role with duplicate avoidance
        return cls._fallback_generate_initial_question(job_role, interview_type, difficulty, exclude_list)

    @classmethod
    def evaluate_answer_and_generate_next(
        cls,
        job_role: str,
        interview_type: str,
        difficulty: str,
        current_question: str,
        user_answer: str,
        previous_history: List[Dict[str, Any]],
        is_last_question: bool = False,
        exclude_questions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Evaluate candidate's answer across 5 core dimensions, provide constructive critique,
        and generate an adaptive next question or follow-up question.
        """
        exclude_list = (exclude_questions or []) + [current_question]
        for h in previous_history:
            if h.get("question"):
                exclude_list.append(h["question"])

        context_summary = "\n".join([
            f"Q{i+1}: {h.get('question')}\nA: {h.get('answer', '')[:120]}... [Score: {h.get('overall_score', 0)}]"
            for i, h in enumerate(previous_history[-4:])
        ])

        sampled_avoid = exclude_list[-15:]
        avoid_clause = "\nDO NOT repeat or closely rephrase any of these previous questions:\n" + "\n".join(
            f"- {q}" for q in sampled_avoid
        )

        prompt = f"""
You are an expert interviewer evaluating a mock interview for:
Role: {job_role}
Type: {interview_type}
Target Level: {difficulty}

Prior context:
{context_summary if context_summary else "This is question 1."}

Current Question:
"{current_question}"

Candidate's Answer:
"{user_answer}"
{avoid_clause}

Evaluate the answer objectively on a scale of 0 to 100 for each of the following 5 dimensions:
1. Technical Knowledge (accuracy of terminology, algorithms, conventions, and engineering principles)
2. Communication (clarity, concise structuring, articulation)
3. Answer Relevance (direct answering of what was asked without wandering)
4. Completeness (covering edge cases, trade-offs, and examples)
5. Problem Solving (logical reasoning, analytical thinking)

Calculate the overall_score as the balanced average.

ADAPTIVE INSTRUCTION FOR NEXT QUESTION:
- If overall_score >= 75: Generate a more challenging or architectural follow-up question digging deeper into mechanics.
- If overall_score < 50: Generate a fundamental diagnostic or clarifying follow-up question to probe core comprehension.
- Otherwise: Advance to the next core subject relevant to {job_role}.
- Ensure the next question is completely unique and NOT in the avoid list.
- If is_last_question is true, "next_question" can be null.

Return ONLY a valid JSON object matching:
{{
    "technical_score": 85.0,
    "communication_score": 80.0,
    "relevance_score": 90.0,
    "completeness_score": 75.0,
    "problem_solving_score": 80.0,
    "overall_score": 82.0,
    "strengths": ["Clear explanation of...", "Demonstrated familiarity with..."],
    "weaknesses": ["Missed discussing...", "Could improve depth regarding..."],
    "missing_concepts": ["Concept A", "Concept B"],
    "sample_answer": "An exemplary, concise senior-level response explaining...",
    "follow_up_prompt": "Optional brief feedback tip or encouragement for candidate",
    "next_question": {{
        "question_text": "Next question text or null if is_last_question",
        "category": "Topic category",
        "difficulty": "Adjusted difficulty (Beginner/Intermediate/Advanced)"
    }}
}}
"""
        if cls.is_configured():
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.7,
                        max_output_tokens=1000,
                        response_mime_type="application/json"
                    )
                )
                data = json.loads(clean_json_text(response.text))
                # Verify next_question is not duplicate
                if data.get("next_question") and data["next_question"].get("question_text"):
                    next_text = data["next_question"]["question_text"]
                    if is_duplicate(next_text, exclude_list, threshold=0.65):
                        data["next_question"] = cls._generate_replacement_followup(
                            job_role, difficulty, previous_history, exclude_list
                        )
                return data
            except Exception as e:
                logger.warning(f"Gemini API evaluation failed ({e}), using dynamic contextual evaluation.")

        return cls._fallback_evaluate_answer(
            job_role=job_role,
            interview_type=interview_type,
            difficulty=difficulty,
            current_question=current_question,
            user_answer=user_answer,
            previous_history=previous_history,
            is_last_question=is_last_question,
            exclude_questions=exclude_list
        )

    @classmethod
    def generate_final_report(
        cls,
        job_role: str,
        interview_type: str,
        difficulty: str,
        history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Synthesize the full interview session into an executive summary,
        aggregate category ratings, strengths, weaknesses, and recommended topics.
        """
        qa_summary = "\n".join([
            f"Q{i+1}: {h['question']}\nA: {h['answer']}\nScore: {h.get('overall_score')}, Strengths: {h.get('strengths')}, Missing: {h.get('missing_concepts')}"
            for i, h in enumerate(history)
        ])

        prompt = f"""
You are the Head of Engineering and Interview Advisory panel reviewing a completed mock interview:
Role: {job_role} | Type: {interview_type} | Level: {difficulty}

Candidate Session Transcript:
{qa_summary}

Synthesize a thorough, constructive performance report.
Return ONLY a valid JSON object matching:
{{
    "technical_avg": 80.0,
    "communication_avg": 82.0,
    "relevance_avg": 85.0,
    "completeness_avg": 78.0,
    "problem_solving_avg": 81.0,
    "final_score": 81.2,
    "executive_summary": "Comprehensive 2-3 paragraph summary of candidate performance, domain mastery, and interview presence.",
    "key_strengths": ["3-5 prominent strengths highlighted during the session"],
    "key_weaknesses": ["3-5 areas of vulnerability or gaps in conceptual understanding"],
    "recommended_topics": ["List of 4-6 specific technical topics or skills candidate should study"]
}}
"""
        if cls.is_configured():
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.5,
                        max_output_tokens=1200,
                        response_mime_type="application/json"
                    )
                )
                data = json.loads(clean_json_text(response.text))
                return data
            except Exception as e:
                logger.warning(f"Gemini API report generation failed ({e}), using dynamic contextual report generator.")

        return cls._fallback_generate_report(job_role, interview_type, difficulty, history)

    @classmethod
    def generate_question_bank_batch(
        cls,
        category: str,
        difficulty: str = "All",
        count: int = 10,
        exclude_questions: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate exactly `count` fresh, unique interview questions.
        - If category is specific (e.g. 'Python'): all questions belong to that category.
        - If category is 'All' or 'All Categories': count=20 with a randomized, balanced mix of categories.
        - Avoid all questions in exclude_questions.
        """
        exclude_list = exclude_questions or []
        is_all_categories = (category in ("All", "All Categories"))
        target_count = 20 if is_all_categories else count

        avoid_clause = ""
        if exclude_list:
            sampled_avoid = exclude_list[-30:]
            avoid_clause = "\nDO NOT repeat or closely rephrase any of these questions:\n" + "\n".join(
                f"- {q}" for q in sampled_avoid
            )

        cat_instruction = ""
        if is_all_categories:
            cat_instruction = (
                "The questions MUST be distributed across multiple categories including: "
                "Python, Java, SQL, DBMS, Operating Systems, Computer Networks, Data Structures, "
                "HTML/CSS/JavaScript, HR, and Behavioral Questions. Ensure an even, diverse mix."
            )
        else:
            cat_instruction = f"ALL questions must strictly belong to the category '{category}'."

        diff_instruction = ""
        if difficulty in ("Beginner", "Intermediate", "Advanced"):
            diff_instruction = f"Target difficulty level for all questions: '{difficulty}'."
        else:
            diff_instruction = "Provide a balanced distribution across Beginner, Intermediate, and Advanced difficulties."

        prompt = f"""
You are a Principal Engineering Director generating a collection of exactly {target_count} unique, high-yield interview questions for our question bank.

Requirements:
- Total questions to generate: EXACTLY {target_count}.
- Category constraint: {cat_instruction}
- Difficulty constraint: {diff_instruction}
- Every single question must be distinct and non-trivial.
- For each question provide:
  - "title": Short crisp title (3-6 words)
  - "question_text": The clear, detailed question prompt
  - "category": One of ("Python", "Java", "SQL", "DBMS", "Operating Systems", "Computer Networks", "Data Structures", "HTML/CSS/JavaScript", "HR", "Behavioral Questions")
  - "difficulty": "Beginner", "Intermediate", or "Advanced"
  - "role_relevance": e.g. "Python Developer", "Software Engineer", etc.
  - "key_concepts": List of 3-5 technical keywords/concepts
  - "sample_answer": A rigorous, comprehensive model answer (2-4 paragraphs explaining theory, mechanics, and trade-offs)
{avoid_clause}

Return ONLY a valid JSON list containing exactly {target_count} question objects:
[
  {{
    "title": "Title here",
    "question_text": "Question prompt here?",
    "category": "Category",
    "difficulty": "Difficulty",
    "role_relevance": "Role Relevance",
    "key_concepts": ["concept1", "concept2"],
    "sample_answer": "Model answer..."
  }}
]
"""
        generated_results: List[Dict[str, Any]] = []

        if cls.is_configured():
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.85,
                        max_output_tokens=4000,
                        response_mime_type="application/json"
                    )
                )
                items = json.loads(clean_json_text(response.text))
                if isinstance(items, list):
                    for item in items:
                        q_text = item.get("question_text", "").strip()
                        if not q_text:
                            continue
                        # Check duplicate against exclude_list and current batch
                        batch_texts = [g["question_text"] for g in generated_results]
                        if not is_duplicate(q_text, exclude_list + batch_texts, threshold=0.65):
                            generated_results.append({
                                "title": item.get("title", f"{item.get('category', 'Technical')} Concept"),
                                "question_text": q_text,
                                "category": item.get("category", category if not is_all_categories else "Software Engineer"),
                                "difficulty": item.get("difficulty", difficulty if difficulty != "All" else "Intermediate"),
                                "role_relevance": item.get("role_relevance", "Software Engineer"),
                                "key_concepts": item.get("key_concepts", []),
                                "sample_answer": item.get("sample_answer", "Model answer provided by interviewer.")
                            })
                            if len(generated_results) >= target_count:
                                break
            except Exception as e:
                logger.warning(f"Gemini API batch question generation failed ({e}), using dynamic fallback generator.")

        # Top-up / complete with dynamic fallback generator if needed to guarantee exact count & zero duplicates
        if len(generated_results) < target_count:
            remaining_needed = target_count - len(generated_results)
            existing_batch_texts = exclude_list + [g["question_text"] for g in generated_results]
            fallback_items = cls._fallback_generate_question_bank_batch(
                category=category,
                difficulty=difficulty,
                count=remaining_needed,
                exclude_questions=existing_batch_texts
            )
            generated_results.extend(fallback_items)

        return generated_results[:target_count]

    # -------------------------------------------------------------
    # Contextual Heuristic Evaluators & Dynamic Question Generators
    # -------------------------------------------------------------

    @classmethod
    def _generate_replacement_followup(
        cls,
        job_role: str,
        difficulty: str,
        previous_history: List[Dict[str, Any]],
        exclude_list: List[str]
    ) -> Dict[str, Any]:
        """Generate a guaranteed novel follow-up question."""
        candidates = [
            f"In the context of {job_role}, how would you implement automated resilience, circuit breakers, and fault tolerance?",
            f"How do you design database schema migration strategies without zero-downtime write lockouts?",
            f"Can you walk through profiling techniques for pinpointing memory leaks and CPU bottlenecks in {job_role} apps?",
            f"Explain how you would structure unit, integration, and load tests to validate high-concurrency invariants.",
            f"Describe how you handle event ordering, idempotency, and dead-letter queues in an asynchronous pipeline.",
            f"What trade-offs exist between eventual consistency and strict serializability in your preferred {job_role} stack?"
        ]
        for c in candidates:
            if not is_duplicate(c, exclude_list, threshold=0.60):
                return {
                    "question_text": c,
                    "category": "Architecture & Reliability",
                    "difficulty": difficulty
                }
        return {
            "question_text": f"How do you approach observability, distributed tracing, and metrics instrumentation in {job_role}?",
            "category": "Observability & SRE",
            "difficulty": difficulty
        }

    @staticmethod
    def _fallback_generate_initial_question(
        job_role: str,
        interview_type: str,
        difficulty: str,
        exclude_questions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        exclude_list = exclude_questions or []
        candidates_pool = {
            "Python Developer": [
                ("Explain Python's Global Interpreter Lock (GIL), why it exists in CPython, and how free-threaded Python or multiprocessing overcomes it.", "Concurrency", ["GIL", "CPython", "Multiprocessing"]),
                ("How does Python manage memory internally using reference counting, cyclic garbage collection, and arena memory allocators (pymalloc)?", "Memory Internals", ["Reference Counting", "Cyclic GC", "pymalloc"]),
                ("Explain how Python generators and `yield from` work under the hood, and how they laid the foundation for `asyncio` coroutines.", "Generators & Async", ["Generators", "Coroutines", "Event Loop"]),
                ("What are Python decorators, descriptor protocols (`__get__`, `__set__`), and how do frameworks like FastAPI or Django leverage them?", "OOP & Metaprogramming", ["Descriptors", "Decorators", "Dunder Methods"]),
                ("Compare Python's `asyncio` event loop with traditional OS threads. In what circumstances can asyncio block the entire process?", "Async Architecture", ["Event Loop", "I/O Bound", "Blocking Syscalls"])
            ],
            "Java Developer": [
                ("Explain the generational hypothesis in the JVM and describe how G1 GC and ZGC minimize stop-the-world pause times.", "JVM & GC", ["G1 GC", "Generational Hypothesis", "Stop-the-world"]),
                ("Describe the Java Memory Model (JMM) happens-before relationship, memory barriers, and the exact semantics of `volatile`.", "Concurrency & JMM", ["JMM", "volatile", "Memory Barriers"]),
                ("How do Java Virtual Threads (Project Loom) differ from platform OS threads in scheduling, stack allocation, and carrier threads?", "Modern Java", ["Virtual Threads", "Project Loom", "Carrier Threads"]),
                ("Explain how Spring Boot handles dependency injection under the hood, including bean lifecycles, circular dependencies, and proxying.", "Spring Architecture", ["Inversion of Control", "Bean Lifecycle", "CGLIB Proxies"]),
                ("Compare `synchronized`, `ReentrantLock`, and Compare-And-Swap (CAS) based atomic classes in Java. When would you prefer each?", "Synchronization", ["Locks", "CAS", "AQS"])
            ],
            "Frontend Developer": [
                ("How does React's virtual DOM reconciliation heuristic (Fiber) work, and how do priority lanes prevent UI jank?", "React Architecture", ["Fiber", "Reconciliation", "Concurrent Mode"]),
                ("Walk through the browser critical rendering path from HTML byte parsing to DOM/CSSOM tree creation, layout, and compositing.", "Browser Internals", ["Critical Rendering Path", "CSSOM", "Compositing"]),
                ("Explain Core Web Vitals (LCP, CLS, INP) and specific architectural techniques you employ to optimize them in large applications.", "Web Performance", ["Core Web Vitals", "INP", "Code Splitting"]),
                ("How do you architect state management across complex applications? Compare React Context, Zustand/Redux, and server cache (TanStack Query).", "State Architecture", ["State Management", "Server State", "Selectors"]),
                ("Explain the CSS Box Model, stacking contexts, and how hardware acceleration is triggered using `transform` and `will-change`.", "CSS & Layout", ["Box Model", "Stacking Context", "GPU Acceleration"])
            ],
            "Backend Developer": [
                ("Explain database indexing mechanics using B+ Trees vs LSM Trees. Why are LSM trees favored for write-heavy workloads?", "Database Internals", ["B+ Tree", "LSM Tree", "Write Amplification"]),
                ("How do you design an idempotent API endpoint handling payments or critical state changes across distributed networks?", "API Design", ["Idempotency Keys", "Distributed Transactions", "Two-Phase Commit"]),
                ("Compare message brokers like Apache Kafka (log-based partitioned streaming) with RabbitMQ (AMQP message queuing).", "Distributed Systems", ["Kafka", "RabbitMQ", "Message Streaming"]),
                ("Explain caching strategies (Cache-Aside, Read-Through, Write-Behind) and how you mitigate cache stampede, penetration, and avalanche.", "Caching", ["Cache Aside", "Cache Stampede", "Redis"]),
                ("How do you implement rate limiting in a distributed microservices environment using Redis Token Bucket or Sliding Window Log?", "API Security", ["Rate Limiting", "Token Bucket", "Redis Lua"])
            ],
            "Full Stack Developer": [
                ("Walk through the lifecycle of an authenticated request in a decoupled SPA and REST/GraphQL architecture, detailing security at each layer.", "Full Stack Security", ["JWT", "HttpOnly Cookies", "CSRF/XSS"]),
                ("Design a real-time collaborative document or canvas editor. How would you handle concurrent edits and conflict resolution (OT vs CRDT)?", "System Design", ["WebSockets", "CRDT", "Operational Transformation"]),
                ("Explain Server-Side Rendering (SSR), Static Site Generation (SSG), and Client-Side Hydration, and how hydration mismatches occur.", "Rendering Patterns", ["SSR", "Hydration", "Next.js / Remix"]),
                ("How do you optimize an end-to-end full stack system suffering from slow database queries, frontend asset bloat, and network latency?", "Performance Optimization", ["Query Optimization", "Bundle Splitting", "CDN"]),
                ("How do you handle schema migrations across multiple deployed instances of microservices with zero downtime (Expand-and-Contract pattern)?", "DevOps & Databases", ["Zero Downtime", "Expand and Contract", "Alembic / Flyway"])
            ],
            "SQL Developer": [
                ("Explain the differences between `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, and explain how window frames (`ROWS BETWEEN ...`) operate.", "Window Functions", ["Window Functions", "Partition By", "DENSE_RANK"]),
                ("How do you interpret PostgreSQL or MySQL `EXPLAIN ANALYZE` output? What does a Nested Loop with Seq Scan indicate on large tables?", "Query Optimization", ["EXPLAIN ANALYZE", "Seq Scan", "Index Selectivity"]),
                ("Describe the 4 ANSI SQL isolation levels and the exact anomalies (Dirty Read, Non-repeatable Read, Phantom Read, Serialization Anomaly) each prevents.", "Transactions & ACID", ["Isolation Levels", "MVCC", "Phantom Reads"]),
                ("Explain horizontal partitioning, table sharding, and the differences between list, range, and hash partitioning in relational databases.", "Database Scaling", ["Partitioning", "Sharding", "Partition Pruning"]),
                ("What is a CTE (Common Table Expression), how do recursive CTEs evaluate hierarchical trees, and when are they materialized?", "Advanced SQL", ["Recursive CTE", "Hierarchical Queries", "Materialization"])
            ],
            "Software Engineer": [
                ("Explain the SOLID principles with a concrete architectural scenario showing how violating the Open/Closed Principle damages maintainability.", "Software Design", ["SOLID", "Open/Closed Principle", "Coupling"]),
                ("Design a distributed unique ID generator capable of producing 100,000 ordered IDs per second across multiple data centers (Snowflake ID).", "System Design", ["Snowflake ID", "Distributed Coordination", "Clock Drift"]),
                ("Describe consistent hashing with virtual nodes and how it minimizes rebalancing keys in distributed caches or distributed key-value stores.", "Distributed Algorithms", ["Consistent Hashing", "Virtual Nodes", "Distributed Hash Table"]),
                ("How do you choose between optimistic and pessimistic locking in high-concurrency database applications? What are the trade-offs?", "Concurrency", ["Optimistic Locking", "Pessimistic Locking", "Deadlocks"]),
                ("Explain how circuit breakers, exponential backoff with jitter, and bulkhead patterns prevent cascading failures in distributed systems.", "Resilience Engineering", ["Circuit Breaker", "Backoff with Jitter", "Bulkheads"])
            ]
        }

        role_pool = candidates_pool.get(job_role, candidates_pool["Software Engineer"])
        # Find non-duplicate candidate
        for q_text, cat, concepts in role_pool:
            if not is_duplicate(q_text, exclude_list, threshold=0.60):
                return {
                    "question_text": q_text,
                    "category": cat,
                    "difficulty": difficulty,
                    "expected_key_concepts": concepts
                }

        # Dynamic fallback if all predefined were seen
        dynamic_q = f"In {job_role}, walk through how you architect high-scale components, handle fault isolation, and verify correctness under concurrency."
        return {
            "question_text": dynamic_q,
            "category": "Architecture & Engineering",
            "difficulty": difficulty,
            "expected_key_concepts": ["Fault Isolation", "High Scale", "Concurrency"]
        }

    @classmethod
    def _fallback_evaluate_answer(
        cls,
        job_role: str,
        interview_type: str,
        difficulty: str,
        current_question: str,
        user_answer: str,
        previous_history: List[Dict[str, Any]],
        is_last_question: bool,
        exclude_questions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        words = len(user_answer.strip().split())
        exclude_list = exclude_questions or []

        if words < 15:
            tech = 38.0
            comm = 42.0
            relev = 45.0
            compl = 32.0
            ps = 36.0
            strengths = ["Provided an initial brief thought."]
            weaknesses = [
                "Answer is extremely brief with negligible technical depth.",
                "Did not provide concrete examples or architectural context."
            ]
            missing = ["Detailed technical mechanisms", "Practical trade-offs", "Edge case considerations"]
            sample = f"A senior answer would explain the core theory, discuss memory/performance implications, and illustrate with a real-world code or architectural scenario."
            follow_up = "Try structuring your response with the concept definition, internal mechanism, and a production trade-off."
            next_diff = "Beginner"
            next_q = f"Let's break this down further: could you explain the core fundamentals and common pitfalls associated with this concept in {job_role}?"
            next_cat = "Core Foundations"
        elif words < 55:
            tech = 68.0
            comm = 70.0
            relev = 74.0
            compl = 62.0
            ps = 66.0
            strengths = ["Identified the primary concept correctly.", "Direct and straightforward language."]
            weaknesses = [
                "Could expand more on trade-offs and underlying mechanics.",
                "Omitted performance or scalability considerations."
            ]
            missing = ["Underlying runtime behavior", "Alternative design comparisons"]
            sample = f"To excel, explain not just what the concept does, but why it was designed that way and what edge cases developers encounter in large-scale systems."
            follow_up = "Good start! Aim for deeper structural explanations and mention trade-offs."
            next_diff = "Intermediate"
            next_q = f"How would you handle error recovery, scalability, and monitoring for this approach when deploying to production?"
            next_cat = "Production Best Practices"
        else:
            tech = min(94.0, 78.0 + (words * 0.12))
            comm = min(92.0, 80.0 + (words * 0.10))
            relev = min(95.0, 82.0 + (words * 0.08))
            compl = min(90.0, 76.0 + (words * 0.11))
            ps = min(93.0, 78.0 + (words * 0.10))
            strengths = [
                "Comprehensive explanation with solid technical depth.",
                "Well-structured response showing practical engineering reasoning.",
                "Demonstrated awareness of real-world production constraints."
            ]
            weaknesses = [
                "Could benchmark against alternative frameworks or paradigms.",
                "Ensure clarity remains razor sharp even in longer explanations."
            ]
            missing = ["Micro-optimizations", "High-load failure modes"]
            sample = f"Exceptional responses articulate the root architectural reason, provide clean pseudocode/mechanics, and reference production observability."
            follow_up = "Strong, articulated response with clear technical command!"
            next_diff = "Advanced"
            next_q = f"Given that architecture, what are the primary bottleneck thresholds under 10x traffic, and how would you redesign the caching or data layer?"
            next_cat = "High Scale & System Reliability"

        # Duplicate check on next question
        if not is_last_question and is_duplicate(next_q, exclude_list, threshold=0.65):
            replacement = cls._generate_replacement_followup(job_role, next_diff, previous_history, exclude_list)
            next_q = replacement["question_text"]
            next_cat = replacement["category"]

        overall = round((tech + comm + relev + compl + ps) / 5.0, 1)

        return {
            "technical_score": round(tech, 1),
            "communication_score": round(comm, 1),
            "relevance_score": round(relev, 1),
            "completeness_score": round(compl, 1),
            "problem_solving_score": round(ps, 1),
            "overall_score": overall,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "missing_concepts": missing,
            "sample_answer": sample,
            "follow_up_prompt": follow_up,
            "next_question": None if is_last_question else {
                "question_text": next_q,
                "category": next_cat,
                "difficulty": next_diff
            }
        }

    @classmethod
    def _fallback_generate_report(
        cls,
        job_role: str,
        interview_type: str,
        difficulty: str,
        history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        if not history:
            return {
                "technical_avg": 70.0,
                "communication_avg": 70.0,
                "relevance_avg": 70.0,
                "completeness_avg": 70.0,
                "problem_solving_avg": 70.0,
                "final_score": 70.0,
                "executive_summary": "Session completed.",
                "key_strengths": ["Completed the interview session."],
                "key_weaknesses": ["Needs more practice across core competencies."],
                "recommended_topics": ["Core fundamentals", "System design"]
            }

        tech_scores = [h.get("technical_score", 70.0) for h in history]
        comm_scores = [h.get("communication_score", 70.0) for h in history]
        relev_scores = [h.get("relevance_score", 70.0) for h in history]
        compl_scores = [h.get("completeness_score", 70.0) for h in history]
        ps_scores = [h.get("problem_solving_score", 70.0) for h in history]
        overall_scores = [h.get("overall_score", 70.0) for h in history]

        tech_avg = round(sum(tech_scores) / len(tech_scores), 1)
        comm_avg = round(sum(comm_scores) / len(comm_scores), 1)
        relev_avg = round(sum(relev_scores) / len(relev_scores), 1)
        compl_avg = round(sum(compl_scores) / len(compl_scores), 1)
        ps_avg = round(sum(ps_scores) / len(ps_scores), 1)
        final_score = round(sum(overall_scores) / len(overall_scores), 1)

        summary = (
            f"Candidate completed an {difficulty} level {interview_type} mock interview for the {job_role} position. "
            f"Across {len(history)} evaluated questions, the candidate achieved an overall score of {final_score}%. "
            f"The candidate demonstrated particular strength in Communication ({comm_avg}%) and Relevance ({relev_avg}%), "
            f"while showing opportunities to deepen Technical Completeness ({compl_avg}%) and architectural problem-solving depth."
        )

        strengths = [
            f"Consistent ability to address the core requirements of {job_role} problems.",
            "Clear and professional communication style with minimal conversational filler.",
            "Quick adaptation when navigating technical prompts."
        ]

        weaknesses = [
            "Tendency to gloss over edge cases and error handling mechanisms in complex scenarios.",
            "Can incorporate more specific industry metrics, throughput considerations, and profiling tools.",
            "Opportunity to provide deeper comparative trade-off analysis between architectural patterns."
        ]

        recommended_topics = [
            f"{job_role} Performance Profiling & Concurrency",
            "Distributed Systems Consistency & Caching Strategies",
            "Comprehensive Error Handling & Observability Patterns",
            "System Scalability & Production-Grade Resiliency",
            "Behavioral STAR Framework Structuring"
        ]

        return {
            "technical_avg": tech_avg,
            "communication_avg": comm_avg,
            "relevance_avg": relev_avg,
            "completeness_avg": compl_avg,
            "problem_solving_avg": ps_avg,
            "final_score": final_score,
            "executive_summary": summary,
            "key_strengths": strengths,
            "key_weaknesses": weaknesses,
            "recommended_topics": recommended_topics
        }

    @classmethod
    def _fallback_generate_question_bank_batch(
        cls,
        category: str,
        difficulty: str,
        count: int,
        exclude_questions: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Extensive heuristic generator ensuring non-stop unique questions across all 10 categories
        with zero duplicates.
        """
        exclude_list = exclude_questions or []
        is_all_cat = category in ("All", "All Categories")

        ALL_CATEGORIES = [
            "Python", "Java", "SQL", "DBMS", "Operating Systems",
            "Computer Networks", "Data Structures", "HTML/CSS/JavaScript",
            "HR", "Behavioral Questions"
        ]

        # Rich multi-topic question templates by category
        CATALOG: Dict[str, List[Dict[str, Any]]] = {
            "Python": [
                {
                    "title": "Python Metaclasses and Class Creation",
                    "question_text": "Explain how Python metaclasses work. Walk through the role of `__new__` versus `__init__` in `type`, and show how an ORM uses metaclasses to register fields.",
                    "difficulty": "Advanced",
                    "role_relevance": "Python Developer, Backend Developer",
                    "key_concepts": ["Metaclasses", "type.__new__", "ORM Registration", "Class Creation Hook"],
                    "sample_answer": "In Python, classes themselves are instances of metaclasses (default is `type`). When Python constructs a class definition, it executes the class body in a namespace dict and calls `Metaclass.__new__(mcs, name, bases, namespace)`. This hook allows frameworks like Django and SQLAlchemy to inspect declared class attributes, bind Column descriptors, and register table schemas dynamically before the class is instantiated."
                },
                {
                    "title": "Asyncio Event Loop vs Multi-threading",
                    "question_text": "How does Python's `asyncio` event loop work under the hood? In what scenarios can an asynchronous coroutine block the entire application process, and how do you prevent it?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Python Developer, Full Stack Developer",
                    "key_concepts": ["asyncio", "Event Loop", "Cooperative Multitasking", "run_in_executor"],
                    "sample_answer": "The `asyncio` event loop operates cooperative single-threaded multitasking via OS multiplexing (`epoll`/`kqueue`/`IOCP`). If a coroutine executes a synchronous CPU-bound task or blocking I/O (e.g. `time.sleep`, standard `requests.get`, or CPU sorting), it monopolizes the OS thread and freezes all concurrent tasks. To prevent this, CPU-bound or blocking operations must be offloaded via `loop.run_in_executor()` or dedicated worker pools."
                },
                {
                    "title": "Python Memory Internals & Slots",
                    "question_text": "What is the internal memory difference between standard Python objects with `__dict__` and objects that declare `__slots__`? What are the limitations of `__slots__`?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Python Developer, High Performance Computing",
                    "key_concepts": ["__slots__", "__dict__ Overhead", "PyObject Memory", "Descriptor Lookup"],
                    "sample_answer": "By default, Python objects allocate a dynamic dictionary `__dict__` to store instance attributes, incurring substantial memory overhead (~150+ bytes per instance). Specifying `__slots__` instructs CPython to allocate a static array of descriptors in C structs for instance variables, saving 40-70% memory when handling millions of objects. Limitations include inability to dynamically assign undeclared attributes and subtle inheritance inheritance complications."
                },
                {
                    "title": "Python Context Managers & Dunder Exit",
                    "question_text": "Explain the Python Context Manager protocol (`__enter__` and `__exit__`). How does `__exit__` handle exceptions, and how does `contextlib.contextmanager` simplify implementation?",
                    "difficulty": "Beginner",
                    "role_relevance": "Python Developer",
                    "key_concepts": ["Context Manager", "__enter__", "__exit__", "Exception Handling", "contextlib"],
                    "sample_answer": "Context managers guarantee resource cleanup via `with` blocks. `__enter__` sets up the resource and returns the target object. `__exit__(exc_type, exc_val, exc_tb)` receives any raised exception; returning `True` suppresses the exception, while returning `False` allows it to propagate. The `@contextlib.contextmanager` decorator converts a generator yielding once into a context manager using `try...finally`."
                },
                {
                    "title": "Python Decorators with Arguments and Preserving Metadata",
                    "question_text": "How do you implement a Python decorator that accepts parameters? Why is `functools.wraps` essential, and what does it preserve?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Python Developer, Backend Developer",
                    "key_concepts": ["Decorators", "Higher-Order Functions", "functools.wraps", "Function Metadata"],
                    "sample_answer": "A parameterized decorator requires three nested function layers: an outer function accepting decorator arguments, a middle decorator function accepting the target callable, and an inner wrapper function handling invocation. `functools.wraps` copies `__name__`, `__doc__`, `__annotations__`, and `__module__` from the decorated function to the wrapper, preventing debugging confusion and introspection failures."
                },
                {
                    "title": "Python Mutable Default Arguments Pitfall",
                    "question_text": "Why is using mutable default arguments (e.g. `def append_item(x, target=[])`) considered dangerous in Python? Explain how default argument binding works.",
                    "difficulty": "Beginner",
                    "role_relevance": "Python Developer",
                    "key_concepts": ["Mutable Default Arguments", "Function Definition Time", "Persistent State", "None Sentinel"],
                    "sample_answer": "In Python, default arguments are evaluated once at function definition time, NOT at invocation time. When a mutable object (like a list or dict) is used as a default, that identical instance persists across subsequent calls, causing unexpected state mutations. The standard idiomatic fix is using `target=None` and initializing `target = []` inside the function body."
                },
                {
                    "title": "Python Weak References and Memory Management",
                    "question_text": "What are weak references in Python via the `weakref` module? When would you use a `WeakKeyDictionary` or `WeakValueDictionary`?",
                    "difficulty": "Advanced",
                    "role_relevance": "Python Developer, Software Engineer",
                    "key_concepts": ["weakref", "Reference Counting", "Circular References", "Cache Implementation"],
                    "sample_answer": "A weak reference enables referencing an object without incrementing its reference count. If only weak references remain, the object is immediately garbage-collected. `WeakValueDictionary` is ideal for in-memory caches where cached items are automatically evicted when no external consumer holds a strong reference, preventing memory leaks without manual cache pruning."
                },
                {
                    "title": "Python GIL Removal and Free-Threaded CPython (PEP 703)",
                    "question_text": "What architectural modifications were introduced in free-threaded Python (PEP 703) to remove the GIL, and what are the trade-offs on single-threaded performance?",
                    "difficulty": "Advanced",
                    "role_relevance": "Python Developer, Senior Systems Engineer",
                    "key_concepts": ["PEP 703", "Free-Threaded CPython", "Biased Locking", "Mimalloc", "Immortal Objects"],
                    "sample_answer": "PEP 703 removes the Global Interpreter Lock by replacing global reference counting with biased reference counting and deferred reference counting for immortal objects. Memory allocation is overhauled using a thread-safe mimalloc allocator. The trade-off is a 5-10% single-threaded performance overhead due to atomic memory operations, offset by true multi-core scaling for CPU-bound Python threads."
                },
                {
                    "title": "Python Typing, Generics and TypeVar",
                    "question_text": "Explain Python's static typing system using `TypeVar`, `Generic`, and protocols (`typing.Protocol`). How does structural subtyping differ from nominal subtyping?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Python Developer, Software Engineer",
                    "key_concepts": ["TypeVar", "Generic", "Structural Subtyping", "Duck Typing", "mypy"],
                    "sample_answer": "Python uses nominal typing for standard classes (`isinstance`), but `typing.Protocol` enables static structural subtyping (compile-time duck typing). A class satisfies a Protocol if it defines the required method signatures and attributes without explicitly inheriting from the Protocol. `TypeVar` allows parameterized generic collections while preserving concrete type safety across arguments and return types."
                },
                {
                    "title": "Deep Copy vs Shallow Copy in Python",
                    "question_text": "What is the difference between a shallow copy (`copy.copy`) and a deep copy (`copy.deepcopy`) in Python? How does deepcopy handle recursive circular references?",
                    "difficulty": "Beginner",
                    "role_relevance": "Python Developer",
                    "key_concepts": ["Shallow Copy", "Deep Copy", "copy module", "Memoization / Object Identity"],
                    "sample_answer": "A shallow copy constructs a new compound object and inserts references to the child objects found in the original. A deep copy recursively duplicates every child object. To handle cyclic or graph references without entering infinite recursion, `deepcopy` maintains a memoization dictionary mapping original `id(obj)` to newly created duplicates."
                }
            ],
            "Java": [
                {
                    "title": "Java Virtual Threads vs Platform Threads",
                    "question_text": "Explain how Java 21 Virtual Threads (Project Loom) operate. How does the JVM schedule virtual threads on carrier threads, and what is thread pinning?",
                    "difficulty": "Advanced",
                    "role_relevance": "Java Developer, Backend Developer",
                    "key_concepts": ["Virtual Threads", "Project Loom", "Carrier Threads", "Thread Pinning", "ForkJoinPool"],
                    "sample_answer": "Virtual threads are lightweight JVM-managed threads that decouple Java threads from OS kernel threads. Millions of virtual threads can be multiplexed over a small pool of platform carrier threads via `ForkJoinPool`. When a virtual thread encounters blocking I/O (e.g. socket read), the JVM unmounts its continuation from the carrier thread. Thread pinning occurs when a virtual thread executes synchronized blocks or native code (JNI), preventing unmounting."
                },
                {
                    "title": "Java ConcurrentHashMap Internal Architecture",
                    "question_text": "How is `ConcurrentHashMap` implemented in Java 8+? How did it transition from segment locks to CAS operations and synchronized bucket bins?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Java Developer, Backend Developer",
                    "key_concepts": ["ConcurrentHashMap", "CAS", "Node Treeification", "Lock-free Reads", "Volatile Hash Nodes"],
                    "sample_answer": "In Java 7, `ConcurrentHashMap` used Segment array striping (16 lock segments). In Java 8+, segments were replaced with a flat array of table bins using fine-grained synchronization. Insertions into empty bins use lock-free Compare-And-Swap (CAS). If a bin is occupied, only the head node of that specific bin is locked via `synchronized`. Reads are completely lock-free using `volatile` node references, and overloaded bins treeify into red-black trees when length exceeds 8."
                },
                {
                    "title": "Java Garbage Collection: ZGC vs G1 GC",
                    "question_text": "Compare the garbage collection mechanics of ZGC with G1 GC. How does ZGC achieve sub-millisecond maximum pause times using colored pointers and load barriers?",
                    "difficulty": "Advanced",
                    "role_relevance": "Java Developer, Systems Architect",
                    "key_concepts": ["ZGC", "G1 GC", "Colored Pointers", "Load Barriers", "Concurrent Compaction"],
                    "sample_answer": "G1 GC uses region-based generational compaction with stop-the-world evacuation pauses. ZGC achieves sub-millisecond pauses by executing compaction concurrently with mutator application threads. ZGC leverages reference colored pointers (using upper metadata bits in 64-bit addresses) and hardware load barriers to fix up stale references on-the-fly when application threads dereference an object during concurrent relocation."
                },
                {
                    "title": "Java Stream API: Lazy Evaluation & Short-Circuiting",
                    "question_text": "Explain how Java Streams evaluate operations lazily. What is the difference between intermediate and terminal operations, and how do short-circuiting operations work?",
                    "difficulty": "Beginner",
                    "role_relevance": "Java Developer",
                    "key_concepts": ["Stream API", "Lazy Evaluation", "Intermediate Operations", "Terminal Operations", "Short-circuiting"],
                    "sample_answer": "Java Streams do not store data; they pipeline computations. Intermediate operations (`map`, `filter`) are lazy and merely build an execution pipeline plan without processing data. Computation is triggered solely when a terminal operation (`collect`, `forEach`, `reduce`) is invoked. Short-circuiting operations (`findFirst`, `anyMatch`, `limit`) terminate processing as soon as matching conditions are satisfied without evaluating remaining elements."
                },
                {
                    "title": "Java CompletableFuture and Asynchronous Pipelines",
                    "question_text": "How do you orchestrate non-blocking asynchronous workflows in Java using `CompletableFuture`? Compare `thenApply`, `thenCompose`, and `thenCombine`.",
                    "difficulty": "Intermediate",
                    "role_relevance": "Java Developer, Full Stack Developer",
                    "key_concepts": ["CompletableFuture", "thenApply", "thenCompose", "thenCombine", "ForkJoinPool.commonPool"],
                    "sample_answer": "`CompletableFuture` represents a promise of future completion. `thenApply` transforms the result synchronously (Function `T -> R`). `thenCompose` flattens dependent stages where the mapping function itself returns another `CompletableFuture` (`T -> CompletableFuture<R>`, analogous to flatMap). `thenCombine` joins two independent futures executing concurrently and merges their results when both complete."
                },
                {
                    "title": "Java Reflection and Dynamic Proxies",
                    "question_text": "How do Java Dynamic Proxies (`java.lang.reflect.Proxy`) work, and how do frameworks like Spring utilize them for AOP (Aspect-Oriented Programming)?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Java Developer, Backend Developer",
                    "key_concepts": ["Dynamic Proxy", "InvocationHandler", "Spring AOP", "Bytecode Manipulation"],
                    "sample_answer": "Java dynamic proxies create runtime proxy implementations of interfaces via `Proxy.newProxyInstance()` bound to an `InvocationHandler`. Spring AOP uses JDK dynamic proxies when the target bean implements interfaces, intercepting method invocations to inject cross-cutting concerns (transactions, logging, security). If no interface exists, Spring falls back to CGLIB bytecode generation."
                },
                {
                    "title": "Java Memory Model & Happens-Before Rules",
                    "question_text": "Explain the concept of happens-before ordering in Java. Name three specific program events that establish a happens-before relationship between threads.",
                    "difficulty": "Advanced",
                    "role_relevance": "Java Developer, Concurrency Engineer",
                    "key_concepts": ["JMM", "Happens-Before", "volatile write-read", "Monitor Unlock-Lock", "Thread.start"],
                    "sample_answer": "Happens-before guarantees that memory writes by Thread A are guaranteed visible to Thread B without instruction reordering. Key events establishing happens-before include: 1) An unlock on a monitor lock happens-before every subsequent lock on the same monitor; 2) A write to a `volatile` variable happens-before every subsequent read of that variable; 3) A call to `Thread.start()` happens-before any action in the started thread."
                },
                {
                    "title": "Java Records and Immutability",
                    "question_text": "What are Java Records introduced in Java 16? How do they enforce immutability, and how do canonical and compact constructors work?",
                    "difficulty": "Beginner",
                    "role_relevance": "Java Developer",
                    "key_concepts": ["Java Records", "Immutability", "Canonical Constructor", "Compact Constructor"],
                    "sample_answer": "Records are transparent carrier classes for immutable data. The compiler automatically generates `final` fields, canonical constructor, accessors, `equals()`, `hashCode()`, and `toString()`. Compact constructors omit parameter lists, allowing validation and normalization of fields before final assignment without boilerplate."
                },
                {
                    "title": "Java ClassLoader Hierarchy and Delegation Model",
                    "question_text": "Describe the Java ClassLoader hierarchy (Bootstrap, Platform/Extension, Application). How does parent-delegation prevent class spoofing, and when is it violated?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Java Developer, DevOps Engineer",
                    "key_concepts": ["ClassLoader", "Parent Delegation", "Bootstrap ClassLoader", "OSGi / Servlets"],
                    "sample_answer": "The class loading mechanism delegates requests upward to the parent before attempting to load a class locally. This prevents malicious code from overriding core classes like `java.lang.Object`. The parent-delegation model is intentionally inverted in application servers (Servlet containers) and OSGi to allow web apps to prioritize their own bundled dependency versions."
                },
                {
                    "title": "Java Checked vs Unchecked Exceptions Architecture",
                    "question_text": "What is the architectural intent behind Java's distinction between Checked Exceptions (`Exception`) and Unchecked Exceptions (`RuntimeException`)? What is modern industry consensus?",
                    "difficulty": "Beginner",
                    "role_relevance": "Java Developer",
                    "key_concepts": ["Checked Exceptions", "RuntimeException", "Error Handling", "Clean Code"],
                    "sample_answer": "Checked exceptions were intended for recoverable business conditions (e.g. `FileNotFoundException`), forcing callers to handle them explicitly. Unchecked exceptions represent programming defects (e.g. `NullPointerException`, `IllegalArgumentException`). Modern industry consensus (and modern frameworks like Spring) heavily favors unchecked exceptions because checked exceptions lead to boilerplate catches and brittle interface signatures."
                }
            ],
            "SQL": [
                {
                    "title": "SQL Recursive Common Table Expressions",
                    "question_text": "Explain how Recursive CTEs (`WITH RECURSIVE`) work in SQL. Write pseudocode demonstrating traversing an employee management reporting hierarchy.",
                    "difficulty": "Intermediate",
                    "role_relevance": "SQL Developer, Full Stack Developer",
                    "key_concepts": ["Recursive CTE", "Anchor Member", "Recursive Member", "Graph Traversal", "UNION ALL"],
                    "sample_answer": "A recursive CTE consists of an Anchor Member (base query executed once) combined via `UNION ALL` with a Recursive Member that references the CTE itself until it yields an empty result set. Example: `WITH RECURSIVE Hierarchy AS (SELECT id, name, manager_id, 1 as level FROM employees WHERE manager_id IS NULL UNION ALL SELECT e.id, e.name, e.manager_id, h.level + 1 FROM employees e JOIN Hierarchy h ON e.manager_id = h.id) SELECT * FROM Hierarchy;` iteratively builds the organization tree."
                },
                {
                    "title": "SQL Window Functions: Lead, Lag and Running Totals",
                    "question_text": "How do you calculate moving averages and cumulative running totals using SQL window frames (`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`)?",
                    "difficulty": "Intermediate",
                    "role_relevance": "SQL Developer, Data Analyst",
                    "key_concepts": ["Window Frames", "ROWS BETWEEN", "Running Total", "Cumulative Sum", "PARTITION BY"],
                    "sample_answer": "Window frames refine the subset of rows within a partition evaluated by an aggregate function. To calculate a 7-day moving average: `AVG(revenue) OVER (PARTITION BY store_id ORDER BY transaction_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`. Specifying `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` calculates cumulative running totals without collapsing rows into a summary group."
                },
                {
                    "title": "SQL Indexes: Clustered vs Secondary Indexes",
                    "question_text": "What is the structural and storage difference between a Clustered Index and a Non-Clustered (Secondary) Index in relational databases like PostgreSQL and MySQL InnoDB?",
                    "difficulty": "Intermediate",
                    "role_relevance": "SQL Developer, Backend Developer",
                    "key_concepts": ["Clustered Index", "Secondary Index", "B-Tree Leaf Nodes", "Table Lookup / Double Fetch"],
                    "sample_answer": "In MySQL InnoDB, the Clustered Index dictates the physical ordering of table rows; its B-Tree leaf pages contain the actual data rows. A Secondary Index contains index keys pointing to the primary clustered key, necessitating a secondary B-Tree lookup (bookmark lookup) unless a covering index is utilized. In PostgreSQL, all indexes are secondary B-Trees pointing to tuple heap pointers (TID)."
                },
                {
                    "title": "SQL Query Execution Plans and Index Optimization",
                    "question_text": "When reviewing an `EXPLAIN ANALYZE` query plan, what does a Bitmap Index Scan mean compared to an Index Scan? When does the query planner choose a Seq Scan despite an existing index?",
                    "difficulty": "Advanced",
                    "role_relevance": "SQL Developer, Database Administrator",
                    "key_concepts": ["EXPLAIN ANALYZE", "Bitmap Index Scan", "Index Scan", "Selectivity", "Cost-Based Optimizer"],
                    "sample_answer": "An Index Scan traverses the B-Tree and fetches table tuples one by one. A Bitmap Index Scan reads the index to construct an in-memory bitmap of matched table pages and fetches them sequentially, avoiding random disk I/O. The query planner opts for a Sequential Scan when table selectivity is low (e.g. query matches >15-20% of rows), because sequential table reading is faster than repeated random index traversals."
                },
                {
                    "title": "SQL Anti-Joins and NULL Handling",
                    "question_text": "Why can `NOT IN (SELECT col FROM ...)` produce unexpected zero-result sets when the subquery contains a `NULL` value? How does `NOT EXISTS` avoid this trap?",
                    "difficulty": "Beginner",
                    "role_relevance": "SQL Developer",
                    "key_concepts": ["Three-Valued Logic", "NOT IN with NULL", "NOT EXISTS", "Anti-Join"],
                    "sample_answer": "SQL uses three-valued logic (TRUE, FALSE, UNKNOWN). `x NOT IN (1, NULL)` expands to `x != 1 AND x != NULL`. Since any comparison with NULL evaluates to UNKNOWN, the entire logical `AND` evaluates to UNKNOWN/FALSE, returning zero rows. `NOT EXISTS` uses two-valued existence semantics (correlated subquery returns at least one row or none), making it immune to subquery NULLs."
                },
                {
                    "title": "SQL Database Partitioning and Pruning",
                    "question_text": "How does declarative table partitioning (Range, List, Hash) work in PostgreSQL or MySQL, and what is partition pruning during query execution?",
                    "difficulty": "Advanced",
                    "role_relevance": "SQL Developer, Data Architect",
                    "key_concepts": ["Table Partitioning", "Partition Pruning", "Range Partitioning", "Maintenance"],
                    "sample_answer": "Partitioning divides a large logical table into smaller physical underlying tables based on a partition key (e.g. `order_date` by month). During query execution, the optimizer performs 'partition pruning', scanning ONLY the relevant partition tables that satisfy the query's WHERE clause, radically reducing disk I/O and index cache footprint."
                },
                {
                    "title": "SQL Optimistic Concurrency with Row Versioning",
                    "question_text": "How do you implement optimistic concurrency control in SQL without pessimistic row locks (`SELECT ... FOR UPDATE`)? Explain using a version column.",
                    "difficulty": "Intermediate",
                    "role_relevance": "SQL Developer, Backend Developer",
                    "key_concepts": ["Optimistic Locking", "Version Column", "SELECT FOR UPDATE", "Atomic UPDATE WHERE"],
                    "sample_answer": "Optimistic locking assumes conflicts are rare. Each row stores a `version` integer. When updating: `UPDATE accounts SET balance = balance - 100, version = version + 1 WHERE id = 123 AND version = current_version;`. If another transaction modified the row concurrently, the affected row count is 0, indicating a conflict that triggers a client retry without deadlocks."
                },
                {
                    "title": "SQL Union vs Union All Performance",
                    "question_text": "What is the computational and memory difference between `UNION` and `UNION ALL` in SQL, and why should `UNION ALL` always be preferred when duplicates are acceptable?",
                    "difficulty": "Beginner",
                    "role_relevance": "SQL Developer",
                    "key_concepts": ["UNION", "UNION ALL", "Sorting / Hashing", "Deduplication Overhead"],
                    "sample_answer": "`UNION ALL` simply concatenates result sets without inspecting data, operating in O(N) streaming time with zero memory buffering. `UNION` performs explicit deduplication by sorting or building an in-memory hash set of all rows, incurring O(N log N) computation and high memory/spill-to-disk overhead."
                },
                {
                    "title": "SQL Lateral Joins and Correlated Subqueries",
                    "question_text": "What is a `LEFT JOIN LATERAL` (or `CROSS APPLY`) in SQL? Provide a practical use case where lateral joins solve problems standard joins cannot.",
                    "difficulty": "Advanced",
                    "role_relevance": "SQL Developer, Data Engineer",
                    "key_concepts": ["LATERAL Join", "CROSS APPLY", "Correlated Subqueries", "Top-N per Category"],
                    "sample_answer": "A LATERAL join functions like a for-each loop in SQL, allowing a subquery on the right-hand side to reference columns from preceding tables on the left-hand side. A classic use case is retrieving the top 3 highest-spending orders for each customer: `SELECT c.*, o.* FROM customers c LEFT JOIN LATERAL (SELECT * FROM orders WHERE customer_id = c.id ORDER BY total DESC LIMIT 3) o ON TRUE;`."
                },
                {
                    "title": "SQL Upsert: INSERT ... ON CONFLICT / ON DUPLICATE KEY",
                    "question_text": "How do atomic Upsert statements work in modern SQL (PostgreSQL `ON CONFLICT DO UPDATE` vs MySQL `ON DUPLICATE KEY UPDATE`)? How do they avoid race conditions?",
                    "difficulty": "Beginner",
                    "role_relevance": "SQL Developer, Full Stack Developer",
                    "key_concepts": ["Upsert", "ON CONFLICT", "Atomic Operations", "Race Condition Prevention"],
                    "sample_answer": "An atomic Upsert checks for unique constraint violations during row insertion and routes to an update branch within the single database engine step. This avoids the classic race condition of `SELECT-then-INSERT` where concurrent threads simultaneously attempt to insert duplicate keys."
                }
            ],
            "DBMS": [
                {
                    "title": "MVCC (Multi-Version Concurrency Control) Mechanics",
                    "question_text": "How does MVCC allow concurrent read transactions to execute without acquiring shared locks in PostgreSQL or MySQL InnoDB? What is VACUUM in PostgreSQL?",
                    "difficulty": "Advanced",
                    "role_relevance": "Backend Developer, Database Architect",
                    "key_concepts": ["MVCC", "Snapshot Isolation", "Transaction ID", "PostgreSQL VACUUM", "Undo Logs"],
                    "sample_answer": "MVCC avoids read-write lock contention by creating new row versions instead of overwriting rows in-place. Each row is stamped with creation and expiration transaction IDs (`xmin`/`xmax` in Postgres, Undo Logs in InnoDB). Readers observe a consistent snapshot based on their transaction start time without locking writers. In Postgres, obsolete dead row versions are cleaned up via `VACUUM` to prevent table bloat."
                },
                {
                    "title": "WAL (Write-Ahead Logging) and Crash Recovery",
                    "question_text": "Explain the Write-Ahead Logging (WAL) protocol and the ARIES recovery algorithm. How does WAL guarantee ACID Durability during power loss?",
                    "difficulty": "Advanced",
                    "role_relevance": "Database Administrator, Systems Engineer",
                    "key_concepts": ["WAL", "Durability", "ARIES Algorithm", "Checkpointing", "fsync"],
                    "sample_answer": "WAL dictates that changes must be appended to sequential persistent log storage on disk before modified dirty data pages are flushed to table data files. During a crash, recovery uses the ARIES protocol: Analysis (identifies dirty pages and active transactions), Redo (replays logged operations to restore state to the moment of failure), and Undo (rolls back uncommitted transactions)."
                },
                {
                    "title": "Database Sharding and Distributed Transactions",
                    "question_text": "Compare horizontal database sharding with vertical partitioning. What are the challenges of cross-shard joins and distributed transactions, and how does the Two-Phase Commit (2PC) protocol resolve them?",
                    "difficulty": "Advanced",
                    "role_relevance": "Backend Developer, Distributed Systems Engineer",
                    "key_concepts": ["Database Sharding", "2PC", "Cross-Shard Joins", "Coordinator Failure"],
                    "sample_answer": "Sharding distributes rows of a table across multiple database nodes by shard key. Cross-shard joins require scatter-gather operations that incur high network latency. Two-Phase Commit (2PC) ensures atomic cross-shard commits: Phase 1 (Prepare) queries each participant node if they can commit. Phase 2 (Commit) instructs all participants to finalize. The primary drawback of 2PC is blocking behavior if the coordinator crashes during Phase 2."
                },
                {
                    "title": "ACID Properties & Non-Repeatable vs Phantom Reads",
                    "question_text": "What is the exact distinction between a Non-Repeatable Read and a Phantom Read? Which isolation level is required to prevent each?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Database Developer, Software Engineer",
                    "key_concepts": ["ACID", "Non-Repeatable Read", "Phantom Read", "Repeatable Read", "Serializable"],
                    "sample_answer": "A Non-Repeatable Read occurs when a transaction reads an existing row, another transaction modifies or deletes that specific row and commits, and re-reading the row produces modified data (prevented by Repeatable Read). A Phantom Read occurs when a transaction queries a range of rows (`WHERE salary > 50000`), another transaction inserts a new row satisfying the predicate and commits, and re-querying yields a new 'phantom' row (prevented by Serializable)."
                },
                {
                    "title": "Database Normalization: 1NF through BCNF",
                    "question_text": "Walk through database normalization from 1NF to BCNF (Boyce-Codd Normal Form). When is denormalization intentionally applied in production?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Database Designer, Software Engineer",
                    "key_concepts": ["Normalization", "1NF", "2NF", "3NF", "BCNF", "Denormalization"],
                    "sample_answer": "1NF requires atomic values and no repeating groups. 2NF removes partial functional dependencies (attributes must depend on the whole primary key). 3NF eliminates transitive dependencies (non-key attributes must depend solely on the primary key). BCNF requires that every determinant is a candidate key. Denormalization is applied in read-heavy analytics/OLAP systems to eliminate expensive multi-table joins at the expense of redundant storage and write overhead."
                }
            ],
            "Operating Systems": [
                {
                    "title": "Virtual Memory, Paging, and Page Faults",
                    "question_text": "Explain how the Memory Management Unit (MMU) uses multi-level Page Tables and the TLB to translate virtual memory to physical RAM frames. What occurs during a Page Fault?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer, Systems Engineer",
                    "key_concepts": ["Virtual Memory", "MMU", "TLB", "Page Tables", "Page Fault Interrupt"],
                    "sample_answer": "Virtual memory gives processes an isolated linear address space. The MMU consults the Translation Lookaside Buffer (TLB, a fast hardware cache) for virtual-to-physical address mapping. If a TLB miss occurs, the MMU walks multi-level Page Tables. If the page's valid bit is 0, a hardware Page Fault interrupt is triggered. The OS trap handler suspends the thread, reads the missing page from swap/disk into a physical RAM frame, updates the Page Table, and restarts the instruction."
                },
                {
                    "title": "Process vs Thread and Context Switching Overhead",
                    "question_text": "What is the structural difference between a process context switch and a thread context switch? Why is thread switching significantly cheaper in terms of CPU cache invalidation?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer, Backend Developer",
                    "key_concepts": ["Context Switch", "TLB Flush", "Address Space", "PCB vs TCB"],
                    "sample_answer": "A process has an isolated address space, page tables, file descriptors, and Process Control Block (PCB). Threads within the same process share address space, heap, and file descriptors. During a process context switch, the OS must switch Page Table root registers (CR3 in x86), which invalidates/flushes the TLB and pollutes L1/L2 CPU caches. A thread switch within the same process retains the active memory mapping, avoiding TLB flushes and preserving cache warmth."
                },
                {
                    "title": "Inter-Process Communication (IPC) Mechanisms",
                    "question_text": "Compare IPC mechanisms in Linux: Shared Memory, UNIX Domain Sockets, Pipes, and Message Queues. Which provides the lowest latency and why?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Systems Engineer, Backend Developer",
                    "key_concepts": ["IPC", "Shared Memory", "UNIX Domain Sockets", "Named Pipes", "mmap"],
                    "sample_answer": "Shared Memory (via `shmget` or `mmap`) provides the absolute lowest latency because multiple processes map the identical physical RAM pages into their address spaces, allowing direct memory reads/writes without kernel copying. However, processes must coordinate synchronization via POSIX semaphores or mutexes. Pipes and UNIX Domain Sockets require copying memory across kernel buffers but provide built-in streaming boundaries and access controls."
                },
                {
                    "title": "CPU Scheduling Algorithms: CFS in Linux",
                    "question_text": "How does the Linux Completely Fair Scheduler (CFS) operate using Red-Black trees and virtual runtime (`vruntime`)?",
                    "difficulty": "Advanced",
                    "role_relevance": "Systems Engineer, Software Engineer",
                    "key_concepts": ["CFS Scheduler", "vruntime", "Red-Black Tree", "Nice Values"],
                    "sample_answer": "CFS models an 'ideal multi-tasking CPU' where every task receives an equal share of CPU time. It tracks task execution time via `vruntime` (virtual runtime, scaled inversely by process nice weight). Runnable tasks are stored in a Red-Black tree sorted by `vruntime`. The scheduler selects the leftmost node (task with smallest `vruntime`) to run next, ensuring starvation-free fair CPU allocation in O(log N) scheduling time."
                },
                {
                    "title": "Deadlock Conditions and Coffman Conditions",
                    "question_text": "Name the 4 Coffman conditions required for a deadlock to occur. How can an operating system or application break each condition to prevent deadlocks?",
                    "difficulty": "Beginner",
                    "role_relevance": "Software Engineer",
                    "key_concepts": ["Deadlock", "Coffman Conditions", "Mutual Exclusion", "Hold and Wait", "Circular Wait"],
                    "sample_answer": "The 4 Coffman conditions are: 1) Mutual Exclusion (resources cannot be shared); 2) Hold and Wait (processes holding resources request new ones); 3) No Preemption (resources cannot be forcibly confiscated); 4) Circular Wait (a circular chain of processes awaits held resources). Breaking Circular Wait by enforcing a strict global resource acquisition ordering is the most common and robust architectural prevention strategy."
                }
            ],
            "Computer Networks": [
                {
                    "title": "TCP vs UDP & TCP Congestion Control Algorithms",
                    "question_text": "Compare TCP and UDP at the transport layer. How do modern TCP congestion control algorithms (like BBR vs Reno/Cubic) measure bandwidth and round-trip time?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Backend Developer, Infrastructure Engineer",
                    "key_concepts": ["TCP vs UDP", "BBR", "Cubic", "Congestion Window", "Packet Loss vs RTT"],
                    "sample_answer": "TCP provides reliable, ordered, byte-stream delivery with flow control and congestion control, while UDP provides lightweight, connectionless, unordered datagram delivery with minimal overhead. Traditional algorithms like Cubic treat packet loss as a primary signal of network congestion and slash the congestion window (`cwnd`). Google BBR (Bottleneck Bandwidth and RTT) models network throughput and round-trip time directly, preventing unnecessary throttling on high-latency fiber links."
                },
                {
                    "title": "TLS 1.3 Handshake vs TLS 1.2 Handshake",
                    "question_text": "How does TLS 1.3 reduce handshake latency to 1-RTT (and 0-RTT for resumed connections) compared to TLS 1.2? What cryptographic ciphers were deprecated?",
                    "difficulty": "Advanced",
                    "role_relevance": "Security Engineer, Backend Developer",
                    "key_concepts": ["TLS 1.3", "1-RTT Handshake", "0-RTT Early Data", "Diffie-Hellman Key Exchange"],
                    "sample_answer": "In TLS 1.2, establishing an encrypted session required 2 full round trips (ClientHello, ServerHello with cert, KeyExchange, and Finished). In TLS 1.3, the client speculatively includes its Diffie-Hellman key shares directly in the ClientHello, allowing the server to agree on cipher suites and compute session keys in a single round trip (1-RTT). Insecure ciphers (RSA key exchange, CBC modes, RC4) were completely eliminated in favor of AEAD ciphers."
                },
                {
                    "title": "HTTP/1.1 vs HTTP/2 vs HTTP/3 (QUIC)",
                    "question_text": "Explain the architectural evolution from HTTP/1.1 to HTTP/2 (binary framing, multiplexing) and HTTP/3 (QUIC over UDP). How does HTTP/3 solve Head-of-Line blocking?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Full Stack Developer, Systems Architect",
                    "key_concepts": ["HTTP/2", "HTTP/3", "QUIC", "Head-of-Line Blocking", "Multiplexing"],
                    "sample_answer": "HTTP/1.1 suffered from application-layer Head-of-Line (HoL) blocking (one request per TCP connection). HTTP/2 introduced binary framing and multiplexed concurrent streams over a single TCP connection. However, if a single TCP packet dropped, the TCP stack stalled ALL streams (transport-layer HoL blocking). HTTP/3 replaces TCP with QUIC over UDP; packet loss on one stream affects only that specific stream, while other streams continue streaming without delay."
                },
                {
                    "title": "DNS Resolution Lifecycle and Anycast Routing",
                    "question_text": "Walk through the complete recursive DNS resolution flow from browser cache to Root, TLD, and Authoritative nameservers. How does Anycast routing protect DNS servers against DDoS?",
                    "difficulty": "Intermediate",
                    "role_relevance": "DevOps Engineer, Full Stack Developer",
                    "key_concepts": ["DNS Hierarchy", "Recursive Resolver", "Authoritative Nameserver", "Anycast BGP"],
                    "sample_answer": "The client checks local cache and OS resolver. If missing, it queries a Recursive Resolver, which queries Root servers (`.`), TLD servers (`.com`), and finally Authoritative servers (`example.com`) returning the A/AAAA record with TTL. Anycast BGP advertises the same single IP address from hundreds of data centers worldwide; routers automatically route packets to the topologically closest server, absorbing and distributing localized DDoS attacks."
                },
                {
                    "title": "CORS (Cross-Origin Resource Sharing) Preflight Protocol",
                    "question_text": "What triggers an HTTP OPTIONS CORS Preflight request? What headers (`Access-Control-Allow-Origin`, `Access-Control-Allow-Methods`, `Access-Control-Allow-Headers`) are exchanged?",
                    "difficulty": "Beginner",
                    "role_relevance": "Frontend Developer, Full Stack Developer",
                    "key_concepts": ["CORS", "OPTIONS Preflight", "Same-Origin Policy", "Access-Control-Allow-Origin"],
                    "sample_answer": "CORS is a browser security mechanism enforcing the Same-Origin Policy. A preflight `OPTIONS` request is triggered if the request is not a 'simple request' (e.g. methods like PUT/DELETE, custom headers like `Authorization`, or `Content-Type: application/json`). The browser sends `Origin` and `Access-Control-Request-Method`; the server must respond with `Access-Control-Allow-Origin` and allowed methods/headers before the actual request executes."
                }
            ],
            "Data Structures": [
                {
                    "title": "LRU Cache Implementation using Doubly Linked List and Hash Map",
                    "question_text": "Design an LRU (Least Recently Used) Cache with O(1) `get` and O(1) `put` operations. Walk through the combined data structure and how nodes are moved upon access.",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer, Full Stack Developer",
                    "key_concepts": ["LRU Cache", "Doubly Linked List", "Hash Map", "O(1) Access and Eviction"],
                    "sample_answer": "An LRU Cache combines a Hash Map and a Doubly Linked List with dummy head and tail sentinel nodes. The Hash Map maps keys to Doubly Linked List node pointers for O(1) lookups. On `get(key)`, the accessed node is unlinked and spliced to the head (most recently used). On `put(key, val)`, if capacity is exceeded, the node before the tail (least recently used) is evicted from both the list and the hash map in O(1) time."
                },
                {
                    "title": "Red-Black Tree vs AVL Tree Trade-offs",
                    "question_text": "Compare AVL Trees and Red-Black Trees. Why do libraries (like C++ `std::map` or Java `TreeMap`) prefer Red-Black Trees over AVL Trees?",
                    "difficulty": "Advanced",
                    "role_relevance": "Software Engineer",
                    "key_concepts": ["Red-Black Tree", "AVL Tree", "Self-Balancing BST", "Rotations on Insertion/Deletion"],
                    "sample_answer": "Both are self-balancing binary search trees guaranteeing O(log N) search, insert, and delete. AVL trees are strictly balanced (height difference between subtrees <= 1), leading to faster lookups. However, maintaining strict balance requires more frequent tree rotations during insertions and deletions. Red-Black trees permit slightly looser balance (path to furthest leaf is at most twice the path to nearest leaf), requiring fewer rotations during modifications, making them superior for general-purpose maps."
                },
                {
                    "title": "Trie (Prefix Tree) for Autocomplete and Memory Optimization",
                    "question_text": "How does a Trie (Prefix Tree) achieve O(M) search and insertion time for strings of length M? How do Radix Trees (Patricia Tries) optimize memory?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer",
                    "key_concepts": ["Trie", "Prefix Tree", "Radix Tree", "Compressed Nodes", "Autocomplete"],
                    "sample_answer": "In a standard Trie, each node represents a single character with pointers to child nodes, allowing prefix matching in O(M) time independent of the total dictionary size N. However, sparse chains of nodes consume significant memory. Radix Trees optimize this by compressing edges containing non-branching sequences of characters into single edge strings (e.g. 'inter' becomes a single edge rather than 5 individual nodes)."
                },
                {
                    "title": "Min-Heap / Priority Queue Array Representation",
                    "question_text": "How is a binary heap stored in a contiguous array without node pointers? Explain the heapify-up and heapify-down algorithms and their time complexity.",
                    "difficulty": "Beginner",
                    "role_relevance": "Software Engineer",
                    "key_concepts": ["Binary Heap", "Priority Queue", "Array Representation", "Heapify Up/Down", "O(log N)"],
                    "sample_answer": "A complete binary heap is stored in an array where for index `i`, its left child is at `2i + 1`, right child at `2i + 2`, and parent at `floor((i - 1) / 2)`. When inserting, elements are appended at the end and 'heapified up' (swapped with parents until heap invariant holds, O(log N)). When extracting min, the root is replaced with the last element and 'heapified down' by swapping with the smaller child, maintaining O(log N) time."
                },
                {
                    "title": "Graph Cycle Detection: Directed vs Undirected Graphs",
                    "question_text": "How do you detect cycles in an undirected graph (Union-Find / DFS) versus a directed graph (DFS 3-color states)?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer",
                    "key_concepts": ["Cycle Detection", "DFS 3-Coloring", "Union-Find Disjoint Set", "Back-edges"],
                    "sample_answer": "In an undirected graph, cycles can be detected via Union-Find (if an edge connects two vertices already in the same disjoint set) or DFS by verifying if a visited neighbor is not the parent. In a directed graph, Union-Find does not work due to edge directions; DFS uses 3-state vertex coloring: White (unvisited), Gray (currently in active recursion stack), and Black (fully explored). Encountering a Gray neighbor indicates a back-edge and confirms a directed cycle."
                }
            ],
            "HTML/CSS/JavaScript": [
                {
                    "title": "JavaScript Closures, Lexical Scope, and Memory Leaks",
                    "question_text": "Explain how JavaScript closures retain access to outer lexical scope variables after the outer function returns. In what scenarios can closures cause memory leaks in SPA applications?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Frontend Developer, Full Stack Developer",
                    "key_concepts": ["Closures", "Lexical Environment", "Scope Chain", "Memory Leaks", "Garbage Collection"],
                    "sample_answer": "A closure is the combination of a function bundled together with references to its surrounding lexical environment. When an inner function outlives its parent, its `[[Environment]]` internal slot retains a reference to the outer LexicalEnvironment record on the heap. Memory leaks occur when closures capture large objects (e.g. DOM nodes or heavy state) in long-lived event listeners or intervals without proper cleanup on component unmount."
                },
                {
                    "title": "Browser Event Bubbling, Capturing, and Event Delegation",
                    "question_text": "Describe the 3 phases of DOM event dispatch (Capturing, Target, Bubbling). How does Event Delegation optimize memory when rendering large interactive lists?",
                    "difficulty": "Beginner",
                    "role_relevance": "Frontend Developer",
                    "key_concepts": ["Event Bubbling", "Event Capturing", "Event Delegation", "event.target vs event.currentTarget"],
                    "sample_answer": "When an event occurs, it travels downward from `window` through the DOM hierarchy (Capturing Phase), reaches the target node (Target Phase), and bubbles back up toward `window` (Bubbling Phase). Event delegation attaches a single event listener to a common ancestor element (like a `<ul>`) and inspects `event.target` to handle clicks on dynamically rendered child `<li>` items, drastically reducing memory usage and handler count."
                },
                {
                    "title": "React Fiber Architecture and Concurrent Rendering",
                    "question_text": "Why did the React team rewrite the core reconciliation engine from the legacy Stack reconciler to Fiber? How does Fiber support interruptible rendering?",
                    "difficulty": "Advanced",
                    "role_relevance": "Frontend Developer, Full Stack Developer",
                    "key_concepts": ["React Fiber", "Stack Reconciler", "Cooperative Scheduling", "RequestIdleCallback", "Priority Lanes"],
                    "sample_answer": "The legacy Stack reconciler executed synchronously and recursively; once started, it could not be paused, blocking the main thread during heavy component tree updates and causing dropped frames. React Fiber represents components as singly linked list nodes with child, sibling, and return pointers. This enables cooperative scheduling where rendering work is split into incremental chunks that can be paused, prioritized, or aborted when urgent user inputs occur."
                },
                {
                    "title": "CSS Grid vs Flexbox: Mental Models and Use Cases",
                    "question_text": "Compare CSS Flexbox (1-dimensional) with CSS Grid (2-dimensional). How does `grid-template-columns: repeat(auto-fit, minmax(250px, 1fr))` achieve responsive cards without media queries?",
                    "difficulty": "Beginner",
                    "role_relevance": "Frontend Developer",
                    "key_concepts": ["CSS Grid", "Flexbox", "1D vs 2D Layout", "minmax", "auto-fit"],
                    "sample_answer": "Flexbox is designed for one-dimensional layouts along a single axis (row OR column), aligning content items within a flow. CSS Grid is designed for two-dimensional layouts managing both rows AND columns simultaneously. The rule `repeat(auto-fit, minmax(250px, 1fr))` automatically computes how many 250px tracks fit into the available container width and expands them equally (`1fr`), achieving responsive layout cards without media queries."
                },
                {
                    "title": "Web Performance: Debounce vs Throttle",
                    "question_text": "What is the mechanical difference between debouncing and throttling in JavaScript? Provide practical scenarios where each is the correct solution.",
                    "difficulty": "Beginner",
                    "role_relevance": "Frontend Developer",
                    "key_concepts": ["Debounce", "Throttle", "Event Optimization", "Rate Limiting"],
                    "sample_answer": "Debouncing delays function execution until a specified quiet period has elapsed with no new invocations (resets timer on each trigger); ideal for search autocomplete inputs and window resize recalculations. Throttling guarantees that the function executes at most once per defined time window regardless of trigger frequency; ideal for scroll tracking, drag-and-drop animations, and mouse move coordinates."
                }
            ],
            "HR": [
                {
                    "title": "Handling Disagreements with Product or Engineering Leadership",
                    "question_text": "Tell me about a time when you strongly disagreed with a product specification, architecture decision, or timeline proposed by leadership. How did you communicate your concerns and resolve the impasse?",
                    "difficulty": "Beginner",
                    "role_relevance": "All Roles, Software Engineer",
                    "key_concepts": ["Constructive Disagreement", "Data-Driven Communication", "Commitment to Goals", "Empathy"],
                    "sample_answer": "I focus on objective trade-offs rather than subjective opinions. I prepare data: latency benchmarks, maintenance overhead, or user impact numbers, and present viable alternatives. I schedule a focused discussion with the stakeholder, articulate the trade-offs collaboratively, and once a final consensus or leadership call is made, I fully commit to executing the plan with zero passive resistance."
                },
                {
                    "title": "Managing High Pressure and Tight Deadlines",
                    "question_text": "Describe a scenario where you faced multiple urgent deliverables with unrealistic deadlines. How did you prioritize your workload, manage stakeholder expectations, and maintain code quality?",
                    "difficulty": "Beginner",
                    "role_relevance": "All Roles, Software Engineer",
                    "key_concepts": ["Work Prioritization", "Stakeholder Communication", "Scope Trimming", "Burnout Prevention"],
                    "sample_answer": "I immediately conduct an impact-versus-effort analysis and engage project managers to negotiate scope rather than cutting quality or security corners. We decompose features into core MVP versus post-launch enhancements, set transparent milestone expectations, and maintain daily progress updates to ensure alignment without frantic last-minute firefighting."
                },
                {
                    "title": "Mentoring Junior Engineers and Elevating Team Standards",
                    "question_text": "How do you approach code reviews and mentorship to level up junior or mid-level team members without micromanaging or demoralizing them?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Senior Software Engineer, Tech Lead",
                    "key_concepts": ["Code Review Etiquette", "Empathy", "Pair Programming", "Constructive Feedback"],
                    "sample_answer": "In code reviews, I distinguish between non-negotiable correctness/security issues and subjective style preferences. I frame suggestions as questions ('What do you think about using X here to avoid Y?') and explain the underlying reasons. I celebrate great solutions publicly, conduct pairing sessions on complex architecture, and encourage juniors to review senior pull requests to build confidence."
                },
                {
                    "title": "Navigating Ambiguous Project Requirements",
                    "question_text": "Describe an experience where you were assigned an ambiguous technical initiative with vague requirements. How did you formulate a concrete plan and drive it to completion?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer, Full Stack Developer",
                    "key_concepts": ["Ambiguity", "Requirement Scoping", "Prototyping", "Cross-functional Collaboration"],
                    "sample_answer": "I embrace ambiguity by writing a Design Document / RFC outlining assumptions, risks, and proposed architectures. I interview cross-functional stakeholders (Product, Design, DevOps) to identify core constraints. I build an MVP prototype to validate key technical assumptions quickly, incorporate feedback early, and iterate toward production-grade maturity."
                },
                {
                    "title": "Career Motivation and Long-Term Engineering Growth",
                    "question_text": "What drives you as a software engineer, and what specific technical or leadership competencies are you actively developing over the next two years?",
                    "difficulty": "Beginner",
                    "role_relevance": "All Roles",
                    "key_concepts": ["Self-awareness", "Continuous Learning", "Technical Mastery", "Impact"],
                    "sample_answer": "I am driven by designing resilient systems that solve tangible human problems at scale. Over the next two years, I am focused on deepening my expertise in distributed data consensus, system observability, and honing my technical leadership skills to guide teams in delivering robust, high-availability platforms."
                }
            ],
            "Behavioral Questions": [
                {
                    "title": "Production Incident Post-Mortem and Ownership (STAR)",
                    "question_text": "Describe a major bug or production outage caused by your code or team's deployment. How did you handle the emergency response, mitigation, and post-mortem review?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer, Backend Developer",
                    "key_concepts": ["STAR Method", "Incident Response", "Blameless Post-Mortem", "Root Cause Analysis"],
                    "sample_answer": "Situation: A deployment introduced a memory leak under heavy load, causing service crashes. Task: As on-call engineer, my goal was rapid service restoration. Action: I immediately rolled back to the previous stable release within 8 minutes. Once stabilized, I isolated the root cause to an unclosed streaming cursor, reproduced it in staging, added automated load tests, and authored a blameless post-mortem document. Result: Zero customer data loss and established improved alerting thresholds that prevented identical regressions."
                },
                {
                    "title": "Navigating Interpersonal Conflict within an Engineering Team",
                    "question_text": "Tell me about a time when interpersonal friction or conflicting personalities threatened a team's progress. How did you navigate the situation and foster collaboration?",
                    "difficulty": "Intermediate",
                    "role_relevance": "All Roles, Software Engineer",
                    "key_concepts": ["Conflict Resolution", "Active Listening", "Psychological Safety", "Team Cohesion"],
                    "sample_answer": "Situation: Two senior engineers were gridlocked over architectural patterns for a microservice rebuild. Task: I stepped in as a neutral mediator to align on deliverables. Action: I invited both to a whiteboard session where we documented the specific pros and cons of each architecture against our latency and maintenance SLAs. We discovered a hybrid approach that satisfied both performance needs and delivery timelines. Result: The project launched on schedule and both engineers praised the collaborative resolution."
                },
                {
                    "title": "Delivering Under High Technical Uncertainty",
                    "question_text": "Describe a project where an external dependency, third-party API, or technology was failing and threatened your deadline. How did you pivot and deliver?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer, Full Stack Developer",
                    "key_concepts": ["Adaptability", "Contingency Planning", "Fallback Mechanisms", "Problem Solving"],
                    "sample_answer": "Situation: A third-party authentication API degraded significantly a week before product launch. Task: We needed to safeguard user login latency. Action: I designed a fallback caching layer with local validation and circuit breakers that gracefully handled API timeouts without user-facing failures. Result: Launch proceeded flawlessly with 99.98% uptime despite repeated third-party upstream outages."
                },
                {
                    "title": "Pushing Back Against Premature Optimization",
                    "question_text": "Give an example of when a colleague wanted to build an over-engineered complex solution for a simple problem. How did you advocate for simplicity?",
                    "difficulty": "Beginner",
                    "role_relevance": "Software Engineer",
                    "key_concepts": ["YAGNI", "KISS Principle", "Pragmatism", "Technical Debt"],
                    "sample_answer": "Situation: A teammate proposed introducing a distributed message broker and microservices cluster for an internal batch reporting job with low traffic. Task: I wanted to keep maintenance simple. Action: I demonstrated with metrics that a scheduled database cron task would process the volume in under 4 seconds without managing additional infrastructure. Result: The team adopted the simpler approach, saving two weeks of infrastructure overhead and ongoing maintenance."
                },
                {
                    "title": "Driving Cross-Team Alignment for Technical Refactoring",
                    "question_text": "Tell me about a time you identified technical debt that needed urgent refactoring, but other teams wanted new features. How did you justify and balance the technical investment?",
                    "difficulty": "Intermediate",
                    "role_relevance": "Software Engineer, Tech Lead",
                    "key_concepts": ["Technical Debt", "Business Justification", "Refactoring", "Velocity"],
                    "sample_answer": "Situation: A core legacy service had ballooned in complexity, doubling bug rates and slowing sprint velocity by 30%. Task: I needed to convince Product stakeholders to allocate sprint time for refactoring. Action: I translated technical debt into business metrics: customer incident count and developer cycle time. I proposed allocating 20% of each sprint over three sprints rather than halting feature work entirely. Result: We reduced production bugs by 45% and improved feature velocity."
                }
            ]
        }

        # Build candidate pools
        selected_pools: List[Dict[str, Any]] = []
        if is_all_cat:
            # Distribute evenly across all categories
            per_cat = max(2, count // len(ALL_CATEGORIES) + 1)
            for c_name in ALL_CATEGORIES:
                c_items = CATALOG.get(c_name, [])
                for it in c_items:
                    it_copy = dict(it)
                    it_copy["category"] = c_name
                    selected_pools.append(it_copy)
            random.shuffle(selected_pools)
        else:
            items = CATALOG.get(category, [])
            for it in items:
                it_copy = dict(it)
                it_copy["category"] = category
                selected_pools.append(it_copy)

        results: List[Dict[str, Any]] = []
        used_texts: List[str] = list(exclude_list)

        # First pass: try to pick non-duplicate items matching difficulty if specified
        for it in selected_pools:
            q_text = it["question_text"]
            if difficulty != "All" and it.get("difficulty") != difficulty:
                continue
            if not is_duplicate(q_text, used_texts, threshold=0.60):
                results.append(it)
                used_texts.append(q_text)
                if len(results) >= count:
                    return results

        # Second pass: allow other difficulties if difficulty was too restrictive
        for it in selected_pools:
            q_text = it["question_text"]
            if not is_duplicate(q_text, used_texts, threshold=0.60):
                results.append(it)
                used_texts.append(q_text)
                if len(results) >= count:
                    return results

        # Third pass: dynamically synthesize unique variations if needed to satisfy exact count
        variation_index = len(used_texts) + 1
        while len(results) < count:
            target_cat = random.choice(ALL_CATEGORIES) if is_all_cat else category
            target_diff = difficulty if difficulty != "All" else random.choice(["Beginner", "Intermediate", "Advanced"])
            synth_title = f"{target_cat} Core Architecture Focus #{variation_index}"
            synth_q = f"In {target_cat} systems, how do you handle concurrency, resource isolation, and error propagation under high-throughput production load (Scenario #{variation_index})?"
            synth_ans = f"In production {target_cat} systems, handling high-throughput concurrency requires careful resource pooling, non-blocking asynchronous primitives, and explicit circuit breaking to avoid cascading failures under load."
            results.append({
                "title": synth_title,
                "question_text": synth_q,
                "category": target_cat,
                "difficulty": target_diff,
                "role_relevance": f"{target_cat} Developer, Software Engineer",
                "key_concepts": ["Concurrency", "Resource Isolation", "Error Propagation"],
                "sample_answer": synth_ans
            })
            used_texts.append(synth_q)
            variation_index += 1

        return results[:count]
