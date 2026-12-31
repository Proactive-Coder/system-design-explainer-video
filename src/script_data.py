"""Structured 10-chapter narration script and visual timeline spec for:
'System Design: Scaling a Web Application from 1 to 10 Million Users'
"""

CHAPTERS = [
    {
        "id": 1,
        "code": "01",
        "title": "The Single-Server Starting Point",
        "subtitle": "DNS Resolution, HTTP Lifecycle & Baseline Architecture",
        "users_label": "1 - 100",
        "qps_label": "~2 QPS",
        "latency_label": "25 ms",
        "accent": "cyan",
        "beats": [
            {
                "id": "ch01_b1",
                "cue": "intro_hero",
                "narration": (
                    "Every massive tech platform you use today, from social networks to global payment systems, "
                    "started with a remarkably simple question: how do we take an application built for one user "
                    "and scale it reliably to ten million users? In the next ten minutes, we will evolve a real "
                    "architecture step by step, solving each bottleneck exactly when it appears."
                ),
                "panel_title": "Course Roadmap",
                "panel_items": [
                    ("Goal", "1 -> 10,000,000 Users"),
                    ("Method", "Identify & fix each bottleneck"),
                    ("Focus", "Latency, throughput & resilience"),
                    ("Golden Rule", "Never scale blindly ahead of need"),
                ],
            },
            {
                "id": "ch01_b2",
                "cue": "dns_lookup",
                "narration": (
                    "Let us start at day one with just a handful of users. When someone types your domain name "
                    "into a browser, the browser does not know where your server lives yet. It queries the "
                    "Domain Name System, or DNS, which acts like the internet's phonebook and returns your "
                    "server's public IP address."
                ),
                "panel_title": "Step 1: DNS Resolution",
                "panel_items": [
                    ("Query", "api.example.com -> DNS"),
                    ("A Record", "Returns IPv4 e.g. 203.0.113.42"),
                    ("Caching", "TTL prevents repeated lookups"),
                    ("Cost", "~10 to 30 ms on cold cache"),
                ],
            },
            {
                "id": "ch01_b3",
                "cue": "single_box",
                "narration": (
                    "Armed with that IP address, the client sends an HTTP request directly to a single virtual machine. "
                    "Inside that one box live three things together: your web server, your application logic, and your "
                    "database. For a hundred daily users generating two requests per second, this setup is fast, "
                    "simple to deploy, and cheap."
                ),
                "panel_title": "Single-Box Stack",
                "panel_items": [
                    ("Web Server", "Handles TLS & HTTP parsing"),
                    ("App Runtime", "Executes business logic"),
                    ("Local DB", "Stores users, posts & sessions"),
                    ("Sweet Spot", "MVP & low traffic (<1K users)"),
                ],
            },
            {
                "id": "ch01_b4",
                "cue": "single_box_limits",
                "narration": (
                    "So why not stay here forever? Because this single server is a classic single point of failure. "
                    "If the machine crashes or needs a kernel reboot, your entire product goes offline. Worse, "
                    "your database and web code compete for the exact same CPU cores and memory. As traffic climbs, "
                    "the cracks begin to show."
                ),
                "panel_title": "First Failure Signals",
                "panel_items": [
                    ("SPOF", "One crash = 100% downtime"),
                    ("Contention", "App & DB fight for RAM/CPU"),
                    ("Deploy Risk", "Restart drops active users"),
                    ("Next Step", "Decouple compute from data"),
                ],
            },
        ],
    },
    {
        "id": 2,
        "code": "02",
        "title": "Separating Tiers & Scaling Basics",
        "subtitle": "Web/Data Separation, Vertical vs Horizontal & SQL vs NoSQL",
        "users_label": "1,000",
        "qps_label": "~25 QPS",
        "latency_label": "35 ms",
        "accent": "indigo",
        "beats": [
            {
                "id": "ch02_b1",
                "cue": "split_tiers",
                "narration": (
                    "As we cross a thousand users, our first clean architectural upgrade is separating the "
                    "application tier from the data tier. Your web and application code now run on a dedicated "
                    "compute server, while your database moves onto its own dedicated machine tuned for fast "
                    "disk I-O and generous memory."
                ),
                "panel_title": "Two-Tier Separation",
                "panel_items": [
                    ("App Tier", "CPU & network optimized"),
                    ("Data Tier", "NVMe IOPS & RAM buffer pool"),
                    ("Security", "DB sits inside private VPC"),
                    ("Independence", "Scale each tier separately"),
                ],
            },
            {
                "id": "ch02_b2",
                "cue": "vertical_scaling",
                "narration": (
                    "Now when traffic keeps growing, you have two ways to add capacity. The first is vertical "
                    "scaling, also called scaling up: replacing your machine with a beefier box with more CPU "
                    "cores and RAM. It requires zero code changes, which is great early on, yet hardware hits "
                    "a hard physical and financial ceiling."
                ),
                "panel_title": "Vertical Scaling (Scale Up)",
                "panel_items": [
                    ("Pros", "Zero code or architecture change"),
                    ("Ceiling", "Hardware limits & steep cost"),
                    ("Downtime", "Upgrades often need reboot"),
                    ("SPOF", "Still relies on one machine"),
                ],
            },
            {
                "id": "ch02_b3",
                "cue": "horizontal_scaling",
                "narration": (
                    "The second path is horizontal scaling, or scaling out: adding many smaller, commodity "
                    "servers in parallel. Instead of relying on one giant machine, you spread work across a "
                    "fleet. If one node fails, the others keep running. Virtually every internet-scale system "
                    "relies on horizontal scaling for long-term growth."
                ),
                "panel_title": "Horizontal Scaling (Scale Out)",
                "panel_items": [
                    ("Elasticity", "Add or remove nodes on demand"),
                    ("Resilience", "Survives individual node failures"),
                    ("Economics", "Linear cost with commodity VMs"),
                    ("Requirement", "Needs routing & statelessness"),
                ],
            },
            {
                "id": "ch02_b4",
                "cue": "sql_vs_nosql",
                "narration": (
                    "At this stage, teams also choose the right database paradigm. Relational databases like "
                    "PostgreSQL give you strict schemas, joins, and ACID transactions, ideal for billing or "
                    "user accounts. Non-relational stores like DynamoDB or Cassandra trade complex joins for "
                    "flexible schemas and effortless horizontal write throughput."
                ),
                "panel_title": "SQL vs NoSQL Decision",
                "panel_items": [
                    ("Relational SQL", "ACID, joins, structured data"),
                    ("Document / KV", "Flexible schema, high write QPS"),
                    ("Rule of Thumb", "Start with SQL unless forced"),
                    ("Hybrid Reality", "Most large apps use both"),
                ],
            },
        ],
    },
    {
        "id": 3,
        "code": "03",
        "title": "Load Balancing & Stateless Tiers",
        "subtitle": "L7 Routing, Health Checks, Failover & Shared Sessions",
        "users_label": "10,000",
        "qps_label": "~250 QPS",
        "latency_label": "40 ms",
        "accent": "cyan",
        "beats": [
            {
                "id": "ch03_b1",
                "cue": "lb_intro",
                "narration": (
                    "Once we deploy multiple application servers, clients need a single entry point that knows "
                    "where to send each request. Enter the Load Balancer. Users talk to the load balancer's "
                    "public IP, and it forwards requests over private networking to healthy servers behind it, "
                    "while also terminating TLS encryption."
                ),
                "panel_title": "Load Balancer Role",
                "panel_items": [
                    ("Public VIP", "Single IP exposed in DNS"),
                    ("Private Pool", "Hides internal server IPs"),
                    ("L4 vs L7", "TCP packets vs HTTP path/headers"),
                    ("TLS Offload", "Decrypts HTTPS at the edge"),
                ],
            },
            {
                "id": "ch03_b2",
                "cue": "lb_algorithms",
                "narration": (
                    "How does a load balancer pick which server gets the next request? Round Robin cycles "
                    "sequentially across servers, ideal when requests have similar cost. Least Connections "
                    "routes to whichever server is least busy, preventing slow queries from piling up on one "
                    "machine. Weighted routing lets newer hardware handle a larger share."
                ),
                "panel_title": "Routing Algorithms",
                "panel_items": [
                    ("Round Robin", "Even sequential distribution"),
                    ("Least Conn", "Favors servers with free capacity"),
                    ("IP / Key Hash", "Sticky routing when required"),
                    ("Weighted", "Match traffic to instance size"),
                ],
            },
            {
                "id": "ch03_b3",
                "cue": "lb_failover",
                "narration": (
                    "Watch what happens when Server Two suffers a hardware crash. Every few seconds, the load "
                    "balancer pings each node's health check endpoint. The moment Server Two stops responding, "
                    "it is pulled out of rotation automatically. Traffic shifts seamlessly to Servers One and "
                    "Three with zero user-visible outage."
                ),
                "panel_title": "Automated Failover",
                "panel_items": [
                    ("Health Probe", "GET /health every 5 seconds"),
                    ("Unhealthy", "3 misses -> drain & eject node"),
                    ("Zero Downtime", "Rolling deploys & auto-healing"),
                    ("Redundancy", "Run active-passive LB pairs"),
                ],
            },
            {
                "id": "ch03_b4",
                "cue": "stateless_sessions",
                "narration": (
                    "There is one critical catch: your application servers must be stateless. If Server One stores "
                    "a user's login session in local memory and the next request lands on Server Three, the user "
                    "appears logged out. The solution is moving session state out of app servers into a shared "
                    "store like Redis, or using signed JWT tokens."
                ),
                "panel_title": "Stateless Web Tier",
                "panel_items": [
                    ("Anti-Pattern", "In-memory sessions & local files"),
                    ("Shared Store", "Redis cluster for session state"),
                    ("Object Storage", "Move uploads to S3 / Cloud Blob"),
                    ("Payoff", "Any server can handle any user"),
                ],
            },
        ],
    },
    {
        "id": 4,
        "code": "04",
        "title": "Database Replication",
        "subtitle": "Read/Write Splitting, WAL Sync & Replication Lag Trade-offs",
        "users_label": "50,000",
        "qps_label": "~1,200 QPS",
        "latency_label": "45 ms",
        "accent": "indigo",
        "beats": [
            {
                "id": "ch04_b1",
                "cue": "db_bottleneck",
                "narration": (
                    "Now our web tier scales effortlessly, so the bottleneck moves straight downstream to our "
                    "single database. At fifty thousand users and over a thousand queries per second, disk queues "
                    "grow and database CPU pegs near one hundred percent. Fortunately, most web apps have an "
                    "asymmetric workload: eighty to ninety percent reads."
                ),
                "panel_title": "The DB Bottleneck",
                "panel_items": [
                    ("Typical Mix", "85% Reads / 15% Writes"),
                    ("Symptom", "Connection pool exhaustion"),
                    ("Latency", "p99 spikes from 20ms to 900ms"),
                    ("Insight", "Reads can scale independently"),
                ],
            },
            {
                "id": "ch04_b2",
                "cue": "primary_replica",
                "narration": (
                    "We solve this with Primary-Replica replication. One Primary database handles all write "
                    "operations: inserts, updates, and deletes. Whenever data changes, the Primary streams its "
                    "write-ahead log to one or more Read Replicas. Our application servers then send writes to "
                    "the Primary and distribute reads across the Replicas."
                ),
                "panel_title": "Primary-Replica Pattern",
                "panel_items": [
                    ("Primary Node", "Single source of truth for writes"),
                    ("Read Replicas", "Horizontally scale SELECT load"),
                    ("WAL Stream", "Continuous binary log shipping"),
                    ("Bonus", "Instant warm standby for failover"),
                ],
            },
            {
                "id": "ch04_b3",
                "cue": "replication_lag",
                "narration": (
                    "However, replication introduces a famous distributed systems trade-off: replication lag. "
                    "Because data is usually copied asynchronously to keep writes fast, a replica might trail the "
                    "primary by twenty milliseconds or more. A user could update their profile photo, reload "
                    "immediately from a replica, and still see the old picture."
                ),
                "panel_title": "Replication Lag Pitfall",
                "panel_items": [
                    ("Async Sync", "Fast writes, slight copy delay"),
                    ("Stale Reads", "Replica trails primary by ~20ms"),
                    ("Sync Trade-off", "2-phase commit hurts write speed"),
                    ("Mitigation", "Read-your-own-writes from primary"),
                ],
            },
            {
                "id": "ch04_b4",
                "cue": "replica_failover",
                "narration": (
                    "Replication also protects against disaster. If the Primary database hardware dies, an "
                    "orchestrator promotes the most up-to-date Read Replica to become the new Primary, updating "
                    "connection routing automatically. Combined with automated point-in-time backups, your data "
                    "tier now delivers both throughput and high availability."
                ),
                "panel_title": "High Availability Gains",
                "panel_items": [
                    ("Promotion", "Healthy replica -> new Primary"),
                    ("RTO / RPO", "Seconds recovery, minimal loss"),
                    ("Next Wall", "Repeated identical DB reads"),
                    ("Bridge", "Disk is still 100x slower than RAM"),
                ],
            },
        ],
    },
    {
        "id": 5,
        "code": "05",
        "title": "In-Memory Caching",
        "subtitle": "Redis Cache-Aside, Eviction Policies & Thundering Herd",
        "users_label": "250,000",
        "qps_label": "~6,000 QPS",
        "latency_label": "12 ms",
        "accent": "emerald",
        "beats": [
            {
                "id": "ch05_b1",
                "cue": "ram_vs_disk",
                "narration": (
                    "At two hundred fifty thousand users, notice a huge waste: thousands of users keep asking "
                    "for the exact same homepage feed, user profiles, and trending posts. Every time your database "
                    "runs that query, it parses SQL and reads from disk in tens of milliseconds. Reading the "
                    "pre-computed result from an in-memory cache like Redis takes under one millisecond."
                ),
                "panel_title": "Why Memory Wins",
                "panel_items": [
                    ("Redis RAM", "< 1 ms key-value lookup"),
                    ("Disk / SQL", "10 - 50 ms parse + disk seek"),
                    ("Speedup", "Up to 50x - 100x lower latency"),
                    ("DB Relief", "Cuts database load by 80%+"),
                ],
            },
            {
                "id": "ch05_b2",
                "cue": "cache_aside",
                "narration": (
                    "The most common caching strategy is Cache-Aside, also called lazy loading. When a request "
                    "arrives, the app checks Redis first. On a Cache Hit, it returns the data immediately. On a "
                    "Cache Miss, it queries the database, writes that result into Redis with a Time-To-Live "
                    "expiration, and returns it to the user."
                ),
                "panel_title": "Cache-Aside Flow",
                "panel_items": [
                    ("1. Lookup", "App checks Redis key first"),
                    ("2. Cache Hit", "92% served straight from RAM"),
                    ("3. Cache Miss", "Read DB -> SET key EX 300"),
                    ("Resilience", "If Redis drops, DB still serves"),
                ],
            },
            {
                "id": "ch05_b3",
                "cue": "cache_eviction",
                "narration": (
                    "Since memory is much smaller and costlier than disk, you cannot cache everything forever. "
                    "Every cached item needs a sensible TTL expiration so stale data eventually refreshes. When "
                    "Redis memory fills up, eviction policies like Least Recently Used, or LRU, automatically "
                    "drop cold keys to make room for hot traffic."
                ),
                "panel_title": "Expiration & Eviction",
                "panel_items": [
                    ("TTL Expiry", "Bounds how stale data can get"),
                    ("LRU Policy", "Evicts oldest untouched keys"),
                    ("LFU Policy", "Protects frequently read hot keys"),
                    ("Write-Through", "Update cache & DB together"),
                ],
            },
            {
                "id": "ch05_b4",
                "cue": "cache_pitfalls",
                "narration": (
                    "Watch out for two classic caching disasters. First, Cache Stampede: if a viral celebrity "
                    "key expires, ten thousand concurrent requests miss the cache at once and slam the database "
                    "together. Solve this with request coalescing or staggered TTL jitter. Second, Cache "
                    "Penetration: querying non-existent IDs bypasses cache; block those with Bloom filters."
                ),
                "panel_title": "Production Pitfalls",
                "panel_items": [
                    ("Stampede", "Use mutex lock / TTL jitter"),
                    ("Penetration", "Cache nulls or add Bloom filter"),
                    ("Hot Key", "Replicate hot keys locally"),
                    ("Invalidation", "Delete cache key on writes"),
                ],
            },
        ],
    },
    {
        "id": 6,
        "code": "06",
        "title": "CDN & Global Edge Delivery",
        "subtitle": "Static Offload, Global PoPs & Cache-Control Headers",
        "users_label": "1,000,000",
        "qps_label": "~25,000 QPS",
        "latency_label": "18 ms",
        "accent": "amber",
        "beats": [
            {
                "id": "ch06_b1",
                "cue": "global_latency",
                "narration": (
                    "Congratulations, we have reached one million users! Now our audience is global. Suppose "
                    "your origin servers sit in Virginia, and a user in Tokyo opens your site. Every image, "
                    "stylesheet, JavaScript bundle, and video segment has to cross the Pacific Ocean, hitting "
                    "the speed of light limit at over two hundred milliseconds per round trip."
                ),
                "panel_title": "The Physics Problem",
                "panel_items": [
                    ("Speed of Light", "Fiber RTT US -> Tokyo ~180 ms"),
                    ("Payload Mix", "70%+ bytes are static assets"),
                    ("Origin Waste", "App servers shouldn't serve PNGs"),
                    ("Solution", "Move content closer to users"),
                ],
            },
            {
                "id": "ch06_b2",
                "cue": "cdn_pops",
                "narration": (
                    "A Content Delivery Network, or CDN, solves this by placing hundreds of Edge Points of "
                    "Presence around the globe. Using Anycast DNS, that Tokyo user routes automatically to a "
                    "local Tokyo edge server just fifteen milliseconds away. Static files are served directly "
                    "from edge SSDs without ever waking your origin."
                ),
                "panel_title": "Edge PoPs in Action",
                "panel_items": [
                    ("Anycast Routing", "Auto-connects to nearest PoP"),
                    ("Edge Hit", "15 ms local response globally"),
                    ("Origin Shield", "Absorbs 75%+ of total traffic"),
                    ("DDoS Shield", "Drops volumetric floods at edge"),
                ],
            },
            {
                "id": "ch06_b3",
                "cue": "cdn_headers",
                "narration": (
                    "How do CDNs stay fresh without manual purges? In a Pull CDN, the first visitor in a "
                    "region triggers a cache fill from your origin object storage, and HTTP Cache-Control "
                    "headers tell the edge how long to keep it. Best practice is immutable file hashing: "
                    "deploy bundle-v2 instead of overwriting bundle-v1."
                ),
                "panel_title": "CDN Cache Strategy",
                "panel_items": [
                    ("Pull Model", "Edge fetches once on first miss"),
                    ("Cache-Control", "public, max-age=31536000"),
                    ("Content Hash", "app.9f2c.js -> zero stale bugs"),
                    ("Dynamic API", "Edge proxies or caches short TTL"),
                ],
            },
        ],
    },
    {
        "id": 7,
        "code": "07",
        "title": "Async Queues & Workers",
        "subtitle": "Decoupling, Spike Buffering, Kafka/SQS & Dead Letter Queues",
        "users_label": "2,500,000",
        "qps_label": "~60,000 QPS",
        "latency_label": "15 ms API",
        "accent": "cyan",
        "beats": [
            {
                "id": "ch07_b1",
                "cue": "sync_blocking",
                "narration": (
                    "At two and a half million users, not every user action can finish in twenty milliseconds. "
                    "Imagine a user uploads a high-resolution video, requests a PDF invoice, or triggers welcome "
                    "emails and analytics events. If your web server performs heavy processing synchronously "
                    "inside the HTTP request, worker threads block and timeouts cascade."
                ),
                "panel_title": "Synchronous Trap",
                "panel_items": [
                    ("Heavy Tasks", "Video encode, email, PDF, ML"),
                    ("Thread Lock", "HTTP workers stall 5 - 30 sec"),
                    ("Flash Spikes", "Traffic bursts cause 504 errors"),
                    ("Fix", "Return fast, process asynchronously"),
                ],
            },
            {
                "id": "ch07_b2",
                "cue": "queue_decouple",
                "narration": (
                    "The answer is an asynchronous Message Queue such as Kafka, RabbitMQ, or Amazon SQS. Your "
                    "API server validates the request, publishes a small job message to the queue, and responds "
                    "immediately with HTTP 202 Accepted in under fifteen milliseconds. Independent background "
                    "workers pull jobs at their own steady pace."
                ),
                "panel_title": "Producer-Queue-Worker",
                "panel_items": [
                    ("Producer", "API pushes lightweight event"),
                    ("Queue Buffer", "Durable log holds burst safely"),
                    ("Workers", "Auto-scale by queue depth"),
                    ("Decoupling", "Services fail independently"),
                ],
            },
            {
                "id": "ch07_b3",
                "cue": "queue_reliability",
                "narration": (
                    "Message queues give you two superpowers: load leveling and graceful retries. During a "
                    "huge promotional spike, the queue absorbs the wave while your database stays protected at "
                    "a smooth steady write rate. And if a job crashes three times, it moves cleanly into a "
                    "Dead Letter Queue for inspection without blocking other users."
                ),
                "panel_title": "Reliability Patterns",
                "panel_items": [
                    ("Load Leveling", "Smooths 10x spikes for the DB"),
                    ("Idempotency", "Deduplicate keys on retry"),
                    ("Backoff", "Exponential wait between retries"),
                    ("DLQ", "Isolates poison-pill messages"),
                ],
            },
        ],
    },
    {
        "id": 8,
        "code": "08",
        "title": "Database Sharding & Partitioning",
        "subtitle": "Write Scaling, Hash vs Range, Consistent Hashing & Trade-offs",
        "users_label": "5,000,000",
        "qps_label": "~120,000 QPS",
        "latency_label": "20 ms",
        "accent": "indigo",
        "beats": [
            {
                "id": "ch08_b1",
                "cue": "write_ceiling",
                "narration": (
                    "By five million users, caching and read replicas handle almost all reads, yet a terrifying "
                    "ceiling appears: write throughput and single-disk storage limits. Even the largest single "
                    "Primary database on earth cannot absorb endless concurrent inserts or store petabytes "
                    "of tables efficiently. It is time for horizontal partitioning, known as Sharding."
                ),
                "panel_title": "Single-Primary Wall",
                "panel_items": [
                    ("Write Bottleneck", "1 Primary = finite IOPS & locks"),
                    ("Index Bloat", "B-trees exceed single-node RAM"),
                    ("Solution", "Split rows across N independent DBs"),
                    ("Shard", "Each shard owns a slice of data"),
                ],
            },
            {
                "id": "ch08_b2",
                "cue": "sharding_strategies",
                "narration": (
                    "How do we decide which shard holds which row? Range sharding splits by timestamp or user "
                    "ID ranges, which makes range scans easy, yet today's timestamp shard gets hammered as a "
                    "hot spot. Hash sharding computes a hash of the shard key, like user ID, distributing writes "
                    "uniformly across every database shard."
                ),
                "panel_title": "Choosing a Shard Key",
                "panel_items": [
                    ("Range Shard", "Risk: Celebrity / time hotspots"),
                    ("Hash Shard", "Even load via hash(user_id)"),
                    ("Key Selection", "Pick high-cardinality query key"),
                    ("Co-location", "Keep user's data on same shard"),
                ],
            },
            {
                "id": "ch08_b3",
                "cue": "consistent_hashing",
                "narration": (
                    "Naive modulo hashing has a painful flaw: when you add a fifth shard, nearly eighty percent "
                    "of your keys change location and must migrate! Consistent Hashing solves this by placing "
                    "both shards and data keys onto a virtual hash ring. Adding a new shard only moves "
                    "roughly one-Nth of keys from its immediate neighbor."
                ),
                "panel_title": "Consistent Hashing Ring",
                "panel_items": [
                    ("Naive Modulo", "hash(k) % N -> massive reshuffle"),
                    ("Hash Ring", "0 to 2^32 virtual key circle"),
                    ("Virtual Nodes", "Prevent uneven ring balance"),
                    ("Scale Out", "Only ~1/N keys migrate on add"),
                ],
            },
            {
                "id": "ch08_b4",
                "cue": "sharding_tradeoffs",
                "narration": (
                    "Sharding is powerful, yet senior engineers treat it as a last resort because of steep "
                    "complexity. Cross-shard SQL joins become slow scatter-gather queries in app code. "
                    "Distributed transactions across shards require expensive coordination, and schema "
                    "migrations get harder. Always exhaust indexing, caching, and vertical headroom first."
                ),
                "panel_title": "Sharding Trade-Offs",
                "panel_items": [
                    ("No Easy Joins", "Avoid cross-shard queries"),
                    ("Transactions", "Eventual consistency via Sagas"),
                    ("Rebalancing", "Resharding live data is risky"),
                    ("Rule", "Shard only when writes force you"),
                ],
            },
        ],
    },
    {
        "id": 9,
        "code": "09",
        "title": "Protection, Services & Observability",
        "subtitle": "Rate Limiting, Circuit Breakers, Microservices & Distributed Tracing",
        "users_label": "10,000,000",
        "qps_label": "~250,000 QPS",
        "latency_label": "p99: 45 ms",
        "accent": "emerald",
        "beats": [
            {
                "id": "ch09_b1",
                "cue": "rate_limiting",
                "narration": (
                    "Welcome to ten million users and two hundred fifty thousand requests per second! At this "
                    "scale, a single misbehaving script or credential-stuffing bot can starve real customers. "
                    "An API Gateway enforces Rate Limiting using a Token Bucket algorithm in Redis: valid "
                    "traffic flows smoothly while excess bursts receive HTTP 429 Too Many Requests."
                ),
                "panel_title": "API Gateway & Rate Limit",
                "panel_items": [
                    ("Token Bucket", "Allows short bursts, caps avg"),
                    ("Redis Atomic", "Lua script counts per user/IP"),
                    ("HTTP 429", "Rejects abuse before hitting DB"),
                    ("Auth & Quota", "Centralizes JWT & plan tiers"),
                ],
            },
            {
                "id": "ch09_b2",
                "cue": "microservices_cb",
                "narration": (
                    "As your engineering org grows, hot domains like Auth, Feed, and Payments may split into "
                    "independent microservices so teams deploy safely without stepping on each other. To stop "
                    "one slow service from dragging down the whole site, wrap remote calls in Circuit Breakers "
                    "that trip open fast and serve graceful fallback responses."
                ),
                "panel_title": "Isolation & Circuit Breakers",
                "panel_items": [
                    ("Modular Monolith", "Prefer early over microservices"),
                    ("Microservices", "Split by scale & team boundary"),
                    ("Circuit Breaker", "CLOSED -> OPEN -> HALF-OPEN"),
                    ("Degradation", "Show cached feed if ML fails"),
                ],
            },
            {
                "id": "ch09_b3",
                "cue": "observability",
                "narration": (
                    "Finally, you cannot operate what you cannot see. Production teams rely on the three "
                    "pillars of observability: Metrics tracking tail latency like p99 and error rates, "
                    "Structured Logs for debugging specific failures, and Distributed Tracing, which assigns a "
                    "trace ID so you can pinpoint the exact slow hop across twenty services."
                ),
                "panel_title": "Three Pillars of Observability",
                "panel_items": [
                    ("Metrics", "p50 / p95 / p99 latency & QPS"),
                    ("Logs", "Structured JSON + correlation ID"),
                    ("Traces", "End-to-end waterfall flamegraph"),
                    ("Alerting", "Page on SLO burn, not noise"),
                ],
            },
        ],
    },
    {
        "id": 10,
        "code": "10",
        "title": "Capacity Math & Golden Rules",
        "subtitle": "Back-of-the-Envelope Estimation & Full 10M Blueprint",
        "users_label": "10,000,000+",
        "qps_label": "99.99% SLA",
        "latency_label": "End-to-End",
        "accent": "amber",
        "beats": [
            {
                "id": "ch10_b1",
                "cue": "capacity_math",
                "narration": (
                    "Let us tie everything together with classic back-of-the-envelope capacity math. Suppose "
                    "we serve ten million daily active users averaging twenty API actions per day. That equals "
                    "two hundred million requests daily. Dividing by eighty-six thousand four hundred seconds "
                    "gives roughly two thousand three hundred average QPS, and over ten thousand at peak."
                ),
                "panel_title": "QPS Estimation Math",
                "panel_items": [
                    ("DAU", "10,000,000 daily active users"),
                    ("Daily Reqs", "10M x 20 = 200M requests/day"),
                    ("Average QPS", "200M / 86,400 ~= 2,315 QPS"),
                    ("Peak (4x-5x)", "~10,000 - 12,000 Peak QPS"),
                ],
            },
            {
                "id": "ch10_b2",
                "cue": "storage_bandwidth",
                "narration": (
                    "Now estimate storage and memory. If ten percent of actions write two kilobytes of data, "
                    "that is forty gigabytes of new records daily, or roughly fifteen terabytes per year before "
                    "backups and indexes. Meanwhile, applying the eighty-twenty rule, caching the hottest "
                    "twenty percent of daily data in Redis fits comfortably inside a modest RAM cluster."
                ),
                "panel_title": "Storage & Cache Sizing",
                "panel_items": [
                    ("Daily Writes", "20M writes x 2 KB = 40 GB/day"),
                    ("Annual DB", "40 GB x 365 ~= 14.6 TB/year"),
                    ("3x Replicas", "~45 TB raw storage footprint"),
                    ("Hot Cache", "20% hot read working set in RAM"),
                ],
            },
            {
                "id": "ch10_b3",
                "cue": "full_blueprint",
                "narration": (
                    "Stepping back, look at our complete ten-million-user architecture. Global users hit "
                    "Anycast DNS and our CDN edge. Dynamic traffic clears API Gateway rate limits and Load "
                    "Balancers into stateless services backed by Redis, asynchronous queues, and sharded "
                    "Primary databases with Read Replicas, all monitored by real-time observability."
                ),
                "panel_title": "Complete 10M Blueprint",
                "panel_items": [
                    ("Edge", "Anycast DNS + Global CDN + WAF"),
                    ("Gateway", "TLS + Rate Limit + L7 Routing"),
                    ("Compute", "Stateless Autoscaling + Queues"),
                    ("Data", "Redis + Sharded Primary/Replicas"),
                ],
            },
            {
                "id": "ch10_b4",
                "cue": "golden_rules",
                "narration": (
                    "Remember the five golden rules of system design: keep it simple until metrics prove a "
                    "bottleneck; eliminate single points of failure; push work to edges, caches, and async "
                    "queues; design every dependency to degrade gracefully; and never forget that every "
                    "architecture choice is a trade-off. Thanks for watching, and happy building!"
                ),
                "panel_title": "5 Golden Rules",
                "panel_items": [
                    ("1. Measure First", "Optimize real bottlenecks only"),
                    ("2. No SPOFs", "Redundancy across nodes & zones"),
                    ("3. Push Outward", "CDN -> Cache -> Async -> Shard"),
                    ("4. Trade-Offs", "Latency vs consistency vs cost"),
                ],
            },
        ],
    },
]
