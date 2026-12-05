"""Static _section.json payloads. ingest.ts does not write this file.

Known sections keep hand-tuned titles. Display `order` follows the 30-day
study path in Docs/OneMonthPlan.md (language → web → data → frontend →
architecture → quality/ops → practice), not the sectionN folder number.
A new Docs/sectionN.md is enough to run the agent: id/order come from the
section id, title defaults to 'Section N', description is built from parsed
topic headings. CLI --section-title / --section-description / --section-order
still override. Existing content/<id>/_section.json is never overwritten.
"""

from __future__ import annotations

import re

SECTION_META: dict[str, dict] = {
    "section1": {
        "id": "section1",
        "title": "C# & .NET Fundamentals",
        "order": 1,
        "description": "OOP, collections, delegates, SOLID, GC, exceptions, CLR, modern C#, threading, and commonly asked C# questions.",
    },
    "section2": {
        "id": "section2",
        "title": "ASP.NET Core",
        "order": 3,
        "description": ".NET Core, middleware, JWT, auth, Swagger, routing, repository/UoW, CORS, versioning, DI, async, HTTP verbs, hosting, Options, Minimal APIs, HttpClient, caching, and EF Core.",
    },
    "section3": {
        "id": "section3",
        "title": "ASP.NET MVC",
        "order": 5,
        "description": "MVC architecture, life cycle, WebForms comparison, routing, filters, views, validation, Areas, caching, scaffolding, security, model binding, View Components, and Web API.",
    },
    "section4": {
        "id": "section4",
        "title": "LINQ",
        "order": 2,
        "description": "LINQ to Objects, SQL and Entities, operators, joins, deferred execution, IEnumerable vs IQueryable, expression trees, EF translation, PLINQ, and performance.",
    },
    "section5": {
        "id": "section5",
        "title": "SQL Server",
        "order": 6,
        "description": "Identity, SELECT order, constraints, joins, views, procedures, functions, triggers, transactions, indexes, execution plans, locking, window functions, and SQL interview differences.",
    },
    "section6": {
        "id": "section6",
        "title": "Design Patterns",
        "order": 10,
        "description": "GoF creational, structural, and behavioral patterns, .NET BCL mappings, Singleton versus DI, CQRS, and pattern discipline.",
    },
    "section7": {
        "id": "section7",
        "title": "Performance",
        "order": 16,
        "description": "Latency and throughput, profiling, GC and allocations, thread-pool starvation, ASP.NET Core throughput, HybridCache, EF Core and SQL query performance, container GC, resilience, observability, and production incidents.",
    },
    "section8": {
        "id": "section8",
        "title": "Angular",
        "order": 9,
        "description": "Standalone components, signals, zoneless change detection, RxJS, NgRx, routing, forms, HTTP interceptors, SSR and hydration, ControlValueAccessor, NgOptimizedImage, and Module Federation.",
    },
    "section9": {
        "id": "section9",
        "title": "Microservices",
        "order": 13,
        "description": "Service boundaries, database per service, API gateways, sagas, the transactional outbox, Kafka internals and Schema Registry, Debezium, circuit breakers, Kubernetes probes, contract testing, and production failure drills.",
    },
    "section10": {
        "id": "section10",
        "title": "Microservices Design Patterns",
        "order": 14,
        "description": "Named microservices design patterns from Richardson and Azure Architecture Center: decompose by capability, anti-corruption layer, backends for frontends, bulkhead, circuit breaker, strangler fig, claim check, Try-Confirm-Cancel, and pattern-selection interviews.",
    },
    "section11": {
        "id": "section11",
        "title": "Entity Framework",
        "order": 7,
        "description": "EF Core versus EF6, DbContext lifetime, change tracking, loading strategies, LINQ translation, migrations, concurrency, interceptors, testing, and production EF interview scenarios.",
    },
    "section12": {
        "id": "section12",
        "title": "System Design",
        "order": 15,
        "description": "Interview framework, capacity estimates, caching, sharding, unique IDs, URL shortener, news feed, chat, video, ride sharing, search, payments, notifications, GenAI, Glassdoor company prompts, and design-round discipline.",
    },
    "section13": {
        "id": "section13",
        "title": "Clean Architecture",
        "order": 11,
        "description": "Dependency Rule, layers and use cases, ports and adapters, Onion and Hexagonal, MediatR and CQRS inside the core, DDD tactical patterns, vertical slices, .NET templates, architecture tests, Glassdoor company prompts, and when Clean Architecture is overkill.",
    },
    "section14": {
        "id": "section14",
        "title": "Domain-Driven Design",
        "order": 12,
        "description": "Ubiquitous language, bounded contexts, context mapping, aggregates, value objects, domain events, event storming, CQRS and event sourcing inside a context, process managers, Glassdoor company prompts, and when DDD is overkill.",
    },
    "section15": {
        "id": "section15",
        "title": "Docker and Containerization",
        "order": 19,
        "description": "Images versus containers, namespaces and cgroups, Dockerfiles, multi-stage builds, Compose, networking, volumes, security, .NET container images, BuildKit, Glassdoor company prompts, and when Docker is overkill.",
    },
    "section16": {
        "id": "section16",
        "title": "Unit and Integration Testing",
        "order": 17,
        "description": "Unit versus integration tests, the testing pyramid, xUnit, Moq and test doubles, TDD, WebApplicationFactory, Testcontainers, coverage and mutation testing, Glassdoor company prompts, and when unit tests are overkill.",
    },
    "section17": {
        "id": "section17",
        "title": "Scenario-Based Interviews",
        "order": 21,
        "description": "Production incident command, latency and timeouts, memory leaks, thread-pool starvation, HttpClient exhaustion, cache stampedes, EF and SQL failure drills, Glassdoor company prompts, and when scenario theatre is overkill.",
    },
    "section18": {
        "id": "section18",
        "title": "Git",
        "order": 18,
        "description": "Distributed versus centralized VCS, the three trees, merge versus rebase, reflog recovery, Git internals, branching strategies, hooks, submodules, LFS, Glassdoor company prompts, and when Git theatre is overkill.",
    },
    "section20": {
        "id": "section20",
        "title": "React",
        "order": 8,
        "description": "React 19 hooks and rendering, the Compiler, Server Components, Actions, React Router, TanStack Query, testing, accessibility, and React plus ASP.NET Core hosting, CORS, JWT/BFF auth, and SignalR.",
    },
    "section21": {
        "id": "section21",
        "title": "Azure",
        "order": 20,
        "description": "Azure for senior .NET fullstack interviews: App Service, Functions isolated worker, Container Apps, AKS, Entra ID and managed identity, Key Vault, private networking, Service Bus, Cosmos DB, Azure SQL, App Insights, Bicep, YAML pipelines, Well-Architected, Glassdoor prompts, and 2026 retirements.",
    },
    "section22": {
        "id": "section22",
        "title": ".NET Web API",
        "order": 4,
        "description": ".NET Web API for senior fullstack interviews: REST and HTTP, Kestrel, middleware, controllers versus Minimal APIs, OpenAPI, JWT and policies, CORS, rate limiting, IExceptionHandler, HybridCache, HttpClient resilience, testing, Glassdoor prompts, and .NET 10/11 changes.",
    },
}


def order_from_id(section_id: str) -> int | None:
    m = re.search(r"(\d+)$", section_id or "")
    return int(m.group(1)) if m else None


def title_from_id(section_id: str) -> str:
    n = order_from_id(section_id)
    if n is not None:
        return f"Section {n}"
    cleaned = re.sub(r"[-_]+", " ", section_id or "").strip()
    return cleaned.title() if cleaned else "Section"


def description_from_topics(topics: list | None) -> str:
    """One-sentence description from topic titles, same density as Section 1."""
    titles = [str(t[1]).strip() for t in (topics or []) if t and t[1]]
    if not titles:
        return ""
    if len(titles) == 1:
        return titles[0] + "."
    if len(titles) == 2:
        return f"{titles[0]} and {titles[1]}."
    if len(titles) <= 10:
        return ", ".join(titles[:-1]) + ", and " + titles[-1] + "."
    return ", ".join(titles[:8]) + ", and more."


def resolve_meta(
    section_id: str,
    *,
    title: str | None = None,
    description: str | None = None,
    order: int | None = None,
    topics: list | None = None,
) -> dict:
    base = dict(SECTION_META.get(section_id) or {"id": section_id})
    base["id"] = section_id
    if title:
        base["title"] = title
    if description:
        base["description"] = description
    if order is not None:
        base["order"] = order
    if not base.get("title"):
        base["title"] = title_from_id(section_id)
    if base.get("order") is None:
        inferred = order_from_id(section_id)
        base["order"] = inferred if inferred is not None else 0
    if not base.get("description"):
        derived = description_from_topics(topics)
        if derived:
            base["description"] = derived
    return base


def can_write_section_json(meta: dict) -> bool:
    return bool(meta.get("title"))
