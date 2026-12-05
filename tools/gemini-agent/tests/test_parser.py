from pathlib import Path

from gemini_agent.parser import parse_docs, slug
from gemini_agent.paths import repo_root

SECTION2_SLUGS = [
    "net-core-introduction",
    "net-framework-vs-net-core",
    "middleware-in-net-core",
    "jwt-token-in-net-core",
    "token-generation-in-asp-net-core",
    "authentication-and-authorization",
    "swagger-in-asp-net-core",
    "routing-in-asp-net-core",
    "repository-pattern",
    "unit-of-work-pattern",
    "use-run-and-map-in-middleware",
    "cors-in-asp-net-core",
    "api-versioning",
    "dependency-injection",
    "async-and-await",
    "task-and-parallel-programming",
    "http-verbs",
    "hosting-and-kestrel",
    "configuration-and-options",
    "logging-health-and-observability",
    "model-binding-validation-and-errors",
    "minimal-apis",
    "httpclient-and-resilience",
    "caching-in-asp-net-core",
    "ef-core-and-data-access",
    "authorization-tokens-and-data-protection",
    "background-services",
    "filters-files-and-rest",
    "testing-di-traps-and-architecture",
    "realtime-grpc-and-edge-cases",
]

SECTION4_SLUGS = [
    "linq-introduction",
    "linq-types",
    "linq-vs-ado-net",
    "linq-operators",
    "linq-joins",
    "linq-grouping",
    "linq-query-syntax-vs-method-syntax",
    "linq-deferred-execution",
    "linq-real-time-examples",
    "linq-performance",
    "linq-best-practices",
    "linq-common-mistakes",
    "linq-important-differences-concepts",
    "ienumerable-vs-iqueryable",
    "expression-trees",
    "set-element-and-conversion-operators",
    "query-syntax-features",
    "enumeration-and-materialization",
    "linq-with-entity-framework",
    "plinq",
    "linq-internals",
    "modern-linq-in-net",
    "nulls-equality-and-advanced-joins",
]


SECTION5_SLUGS = [
    "sql-identity-functions",
    "sql-select",
    "sql-constraints",
    "sql-joins",
    "sql-views",
    "sql-stored-procedures",
    "sql-functions",
    "sql-triggers",
    "magic-tables",
    "sql-cursor",
    "sql-transactions-acid",
    "sql-subqueries",
    "dbms-vs-rdbms",
    "procedure-vs-function",
    "scope-identity-vs-identity",
    "cte-vs-temp-table-vs-table-variable",
    "row-number-vs-rank-vs-dense-rank",
    "union-vs-union-all",
    "delete-vs-truncate-vs-drop",
    "where-vs-having",
    "varchar-vs-nvarchar",
    "char-vs-varchar",
    "sql-indexes",
    "statistics-and-execution-plans",
    "locks-blocking-and-isolation",
    "nested-transactions-and-error-handling",
    "normalization-and-keys",
    "nulls-predicates-and-case",
    "window-functions-ctes-and-apply",
    "paging-merge-output-and-sequences",
    "sql-data-types-and-collation",
    "dynamic-sql-and-programmability",
    "security-json-and-recovery",
    "production-query-tuning-and-diagnostics",
    "always-on-ha-dr-azure-and-migration",
]


SECTION6_SLUGS = [
    "design-patterns-introduction",
    "singleton-pattern",
    "factory-pattern",
    "abstract-factory-pattern",
    "builder-pattern",
    "prototype-pattern",
    "adapter-pattern",
    "chain-of-responsibility-pattern",
    "factory-method-pattern",
    "decorator-pattern",
    "facade-pattern",
    "proxy-pattern",
    "bridge-pattern",
    "composite-pattern",
    "flyweight-pattern",
    "observer-pattern",
    "strategy-pattern",
    "command-pattern",
    "template-method-pattern",
    "state-pattern",
    "mediator-pattern",
    "iterator-pattern",
    "visitor-pattern",
    "memento-pattern",
    "pattern-comparisons",
    "singleton-internals-and-di",
    "net-bcl-and-framework-patterns",
    "architectural-patterns",
    "anti-patterns-and-pattern-discipline",
]


SECTION7_SLUGS = [
    "performance-fundamentals",
    "diagnosing-slow-apis",
    "profiling-and-measurement",
    "load-testing-and-slos",
    "gc-and-memory-performance",
    "allocations-and-low-allocation-types",
    "jit-pgo-and-aot",
    "thread-pool-and-async-performance",
    "synchronization-and-contention",
    "asp-net-core-throughput",
    "caching-performance",
    "ef-core-query-performance",
    "sql-performance-for-application-developers",
    "http-serialization-and-payloads",
    "observability-for-performance",
    "scaling-and-capacity",
    "production-performance-scenarios",
    "performance-anti-patterns",
    "gc-leaks-and-containers",
    "hot-path-collections-strings-and-simd",
    "hybridcache-http-caching-and-redis",
    "ef-writes-pagination-and-context-lifetime",
    "kestrel-httpclient-internals-and-payloads",
    "asp-net-core-request-pitfalls",
    "background-work-and-backpressure",
    "resilience-timeouts-and-load-shedding",
    "observability-pitfalls-and-capacity",
    "more-performance-anti-patterns",
]


SECTION8_SLUGS = [
    "angular-fundamentals",
    "components-and-templates",
    "standalone-components-and-ngmodules",
    "lifecycle-hooks",
    "data-binding-and-component-communication",
    "directives-and-pipes",
    "control-flow-and-defer",
    "dependency-injection",
    "change-detection",
    "onpush-and-performance",
    "zone-js-and-zoneless",
    "signals",
    "rxjs-in-angular",
    "state-management",
    "routing",
    "forms",
    "http-and-interceptors",
    "authentication-and-security",
    "ssr-hydration-and-rendering",
    "testing",
    "architecture-and-feature-design",
    "angular-performance",
    "pwa-i18n-and-accessibility",
    "production-scenarios",
    "anti-patterns",
    "view-encapsulation-styling-and-dynamic-views",
    "di-resolution-modifiers-and-app-startup",
    "signal-queries-untracked-and-render-hooks",
    "expression-changed-after-checked",
    "rxjs-interview-patterns",
    "control-value-accessor-and-typed-forms",
    "router-edges-and-navigation",
    "http-internals-transfer-cache-and-auth",
    "ssr-safety-images-and-web-vitals",
    "build-cli-elements-and-federation",
    "more-angular-anti-patterns",
]


SECTION9_SLUGS = [
    "microservices-fundamentals",
    "monolith-versus-microservices",
    "service-boundaries-and-ddd",
    "database-per-service",
    "inter-service-communication",
    "rest-grpc-and-messaging",
    "api-gateway-and-bff",
    "service-discovery-and-load-balancing",
    "service-mesh",
    "distributed-transactions-and-consistency",
    "saga-pattern",
    "outbox-idempotency-and-cdc",
    "cqrs-event-sourcing-and-queries",
    "event-driven-architecture-and-brokers",
    "resilience-patterns",
    "observability-and-tracing",
    "deployment-containers-and-kubernetes",
    "testing-microservices",
    "security-in-microservices",
    "api-versioning-and-contracts",
    "configuration-secrets-and-twelve-factor",
    "migration-and-strangler-fig",
    "net-microservices-stack",
    "production-scenarios",
    "anti-patterns",
    "ddd-context-mapping-and-event-storming",
    "kafka-internals-for-microservices",
    "outbox-cdc-and-idempotency-internals",
    "saga-edges-and-workflows",
    "communication-semantics-and-aggregation",
    "data-cache-and-distributed-identity",
    "kubernetes-operations",
    "security-tenancy-and-blast-radius",
    "platform-repos-and-ownership",
    "more-production-scenarios",
    "more-microservices-anti-patterns",
]


SECTION10_SLUGS = [
    "decomposition-patterns",
    "gateway-routing-aggregation-and-offloading",
    "messaging-integration-patterns",
    "query-cache-and-payload-patterns",
    "consistency-and-workflow-patterns",
    "rate-limiting-throttling-and-named-resilience",
    "observability-named-patterns",
    "chassis-discovery-and-deployment-patterns",
    "pattern-selection-interviews",
    "pattern-discipline-and-anti-patterns",
    "migration-and-anti-corruption-patterns",
    "named-data-boundary-patterns",
    "named-query-and-write-side-patterns",
    "named-gateway-bff-and-mesh-patterns",
    "named-resilience-catalog",
    "named-security-and-configuration-patterns",
    "named-testing-and-observability-catalog",
    "named-deployment-and-rollout-catalog",
    "more-named-messaging-and-workflow-patterns",
    "more-pattern-selection-interviews",
    "more-pattern-discipline-and-anti-patterns",
]


SECTION11_SLUGS = [
    "entity-framework-fundamentals",
    "code-first-database-first-and-model-first",
    "dbcontext-and-dbset",
    "entity-lifecycle-and-states",
    "change-tracking",
    "loading-strategies",
    "querying-and-linq-translation",
    "relationships-and-navigation-properties",
    "mapping-configuration",
    "keys-indexes-and-constraints",
    "inheritance-mapping",
    "owned-types-shadow-properties-and-value-objects",
    "global-query-filters-and-soft-delete",
    "migrations-and-schema-evolution",
    "concurrency",
    "transactions-and-saving",
    "raw-sql-stored-procedures-and-views",
    "interceptors-auditing-and-resilience",
    "testing-ef-core",
    "providers-and-platform-features",
    "disconnected-entities-and-web-apis",
    "architecture-around-ef-core",
    "production-scenarios",
    "anti-patterns",
    "modern-ef-core-features",
    "logging-diagnostics-and-query-inspection",
    "change-tracker-apis-and-disconnected-graphs",
    "backing-fields-constructors-and-ddd-mapping",
    "relationship-edge-cases",
    "query-translation-edges",
    "migrations-tooling-and-schema-surgery",
    "dbcontext-pooling-tenancy-and-hosting",
    "testing-with-real-providers",
    "functions-views-triggers-and-advanced-mapping",
    "security-tenancy-models-and-connections",
    "more-2026-features-production-drills-and-anti-patterns",
]


SECTION12_SLUGS = [
    "system-design-interview-fundamentals",
    "capacity-estimation-and-latency-numbers",
    "load-balancing-dns-and-traffic-entry",
    "caching",
    "databases-replication-and-sharding",
    "consistent-hashing-partitioning-and-unique-ids",
    "messaging-queues-and-streaming-building-blocks",
    "rate-limiting-and-api-protection",
    "design-a-url-shortener",
    "design-a-news-feed",
    "design-chat-and-messaging",
    "design-video-streaming",
    "design-ride-sharing-and-geospatial",
    "design-file-storage-and-sync",
    "design-search-crawler-and-typeahead",
    "design-e-commerce-payments-and-booking",
    "design-notifications-and-real-time-delivery",
    "design-collaboration-presence-and-live",
    "design-distributed-primitives",
    "design-observability-flags-and-experiments",
    "design-genai-and-llm-systems",
    "company-flavoured-glassdoor-prompts",
    "failure-modes-consistency-and-trade-offs",
    "production-scenarios-and-follow-ups",
    "anti-patterns-and-interview-discipline",
    "more-canonical-product-designs",
    "design-a-load-balancer-cdn-and-webhook-service",
    "api-design-in-a-system-design-round",
    "stream-processing-ads-and-top-k",
    "time-series-logging-internals-and-data-pipelines",
    "consensus-leases-and-leader-election",
    "storage-engines-and-approximate-structures",
    "multi-region-and-geo-systems",
    "security-auth-and-privacy-as-design",
    "more-glassdoor-and-company-prompts",
    "more-production-drills-and-anti-patterns",
]


SECTION13_SLUGS = [
    "clean-architecture-fundamentals",
    "the-dependency-rule-and-dip",
    "layers-circles-and-boundaries",
    "entities-and-the-domain-model",
    "use-cases-interactors-and-application-services",
    "interface-adapters-controllers-presenters-and-gateways",
    "ports-adapters-hexagonal-and-onion",
    "data-crossing-boundaries-and-mapping",
    "repositories-unit-of-work-and-persistence",
    "validation-authorization-and-transactions",
    "dependency-injection-and-the-composition-root",
    "mediatr-cqrs-and-the-application-pipeline",
    "ddd-tactical-patterns-in-the-core",
    "vertical-slice-versus-layered-packaging",
    "net-project-layout-and-templates",
    "testing-architecture-tests-and-fitness-functions",
    "logging-metrics-and-cross-cutting-concerns",
    "modular-monoliths-and-bounded-contexts",
    "migrating-legacy-code-to-clean-architecture",
    "glassdoor-company-prompts",
    "production-scenarios-and-follow-ups",
    "when-clean-architecture-is-overkill",
    "solid-applied-to-clean-architecture",
    "templates-licensing-and-tooling-in-2026",
    "anti-patterns-and-interview-discipline",
    "domain-events-in-the-pipeline",
    "result-pattern-domain-errors-and-problem-details",
    "aggregates-identity-and-encapsulation",
    "iapplicationdbcontext-versus-repositories",
    "repr-fastendpoints-and-alternative-adapters",
    "read-models-dapper-and-projections",
    "value-objects-enumerations-and-primitive-obsession",
    "use-case-idempotency-concurrency-and-long-running-flows",
    "more-glassdoor-and-company-prompts",
    "architecture-enforcement-nsdepcop-and-adrs",
    "more-production-drills-and-anti-patterns",
]


SECTION14_SLUGS = [
    "domain-driven-design-fundamentals",
    "ubiquitous-language",
    "bounded-contexts",
    "subdomains-core-supporting-and-generic",
    "context-mapping",
    "entities-and-identity",
    "value-objects",
    "aggregates-and-aggregate-roots",
    "domain-services-factories-and-modules",
    "repositories-and-persistence-ignorance",
    "invariants-validation-and-specifications",
    "domain-events-versus-integration-events",
    "event-storming-and-collaborative-modeling",
    "cqrs-and-event-sourcing-in-ddd",
    "process-managers-sagas-and-policies",
    "ddd-with-microservices-and-modular-monoliths",
    "persistence-mapping-and-the-domain-model",
    "testing-the-domain-model",
    "migrating-legacy-code-to-ddd",
    "glassdoor-company-prompts",
    "production-scenarios-and-follow-ups",
    "when-ddd-is-overkill",
    "strategic-versus-tactical-ddd",
    "tooling-and-ddd-in-2026",
    "anti-patterns-and-interview-discipline",
    "creation-reconstitution-and-factories",
    "local-entities-identity-and-equality",
    "collection-encapsulation-and-tell-do-not-ask",
    "uniqueness-time-and-cross-aggregate-rules",
    "state-machines-enumerations-and-money",
    "authorization-tenancy-and-the-domain",
    "supple-design-and-large-scale-structure",
    "net-event-sourcing-and-process-manager-tooling",
    "whiteboard-domain-designs",
    "more-glassdoor-and-company-prompts",
    "more-production-drills-and-anti-patterns",
]


SECTION15_SLUGS = [
    "docker-and-containerization-fundamentals",
    "images-versus-containers",
    "namespaces-cgroups-and-the-linux-kernel",
    "dockerfile-instructions-and-build-context",
    "layers-caching-and-image-size",
    "multi-stage-builds-and-base-images",
    "cmd-entrypoint-pid-1-and-signals",
    "volumes-bind-mounts-and-storage-drivers",
    "docker-networking",
    "docker-compose",
    "registries-tags-and-image-provenance",
    "container-security-and-least-privilege",
    "resource-limits-healthchecks-and-restart-policies",
    "net-container-images-and-runtime",
    "buildkit-secrets-and-multi-platform-builds",
    "docker-swarm-and-compose-at-scale",
    "docker-versus-kubernetes-and-orchestration-handoff",
    "testing-with-containers",
    "ci-cd-logging-and-observability-of-containers",
    "glassdoor-company-prompts",
    "production-scenarios-and-follow-ups",
    "when-docker-is-overkill",
    "tooling-and-docker-in-2026",
    "anti-patterns-and-interview-discipline",
    "debugging-containers-and-incident-response",
    "dockerfile-instruction-edges",
    "buildkit-bake-ssh-and-attestations",
    "networking-edges-and-the-container-network-model",
    "volume-permissions-selinux-and-mount-syntax",
    "net-sdk-container-publishing-and-globalization",
    "daemon-logging-drivers-and-live-restore",
    "image-lifecycle-save-load-commit-and-exit-codes",
    "gpu-windows-isolation-and-compose-watch",
    "supply-chain-attestations-and-registry-operations",
    "more-glassdoor-and-company-prompts",
    "more-production-drills-and-anti-patterns",
]


SECTION16_SLUGS = [
    "unit-and-integration-testing-fundamentals",
    "the-testing-pyramid-and-test-types",
    "first-principles-aaa-and-test-design",
    "xunit-versus-nunit-versus-mstest",
    "xunit-facts-theories-and-lifecycle",
    "assertions-fluentassertions-and-verify",
    "test-doubles-mocks-stubs-fakes-and-spies",
    "moq-nsubstitute-and-fakeiteasy",
    "tdd-bdd-atdd-and-london-versus-detroit",
    "testing-asp-net-core-controllers-and-minimal-apis",
    "webapplicationfactory-and-the-http-pipeline",
    "testing-authentication-authorization-and-httpcontext",
    "database-integration-tests-testcontainers-and-respawn",
    "testing-async-time-ioptions-and-ilogger",
    "testing-httpclient-background-services-and-messaging",
    "coverage-mutation-testing-and-test-quality",
    "flaky-tests-parallelism-and-ci",
    "testing-legacy-code-characterization-and-seams",
    "architecture-tests-contract-tests-and-snapshot-tests",
    "glassdoor-company-prompts",
    "production-scenarios-and-follow-ups",
    "when-unit-tests-are-overkill",
    "tooling-and-testing-in-2026",
    "anti-patterns-and-interview-discipline",
    "live-coding-katas-and-whiteboard-tests",
    "test-data-builders-autofixture-and-bogus",
    "fakelogger-fluentvalidation-and-testable-adapters",
    "webapplicationfactory-edges",
    "sqlite-in-memory-versus-real-engines",
    "assertion-licenses-and-named-test-smells",
    "testing-validators-handlers-and-mediatr",
    "culture-timezones-cancellation-and-streaming",
    "factory-hosted-services-signalr-and-grpc",
    "more-glassdoor-and-company-prompts",
    "more-production-drills-and-isolation-failures",
    "more-production-drills-and-anti-patterns",
]


SECTION17_SLUGS = [
    "scenario-based-interview-fundamentals",
    "production-incident-command",
    "latency-timeouts-and-slow-apis",
    "memory-leaks-and-growing-heaps",
    "thread-pool-starvation-and-async-deadlocks",
    "httpclient-socket-exhaustion-and-outbound-calls",
    "caching-stampedes-and-stale-reads",
    "database-blocking-deadlocks-and-pools",
    "ef-core-production-traps-as-scenarios",
    "concurrency-races-and-lost-updates",
    "authentication-authorization-and-secrets-incidents",
    "deployments-rollbacks-and-configuration-failures",
    "traffic-spikes-load-shedding-and-backpressure",
    "data-integrity-tenancy-and-payments",
    "security-incidents-and-abuse",
    "messaging-background-work-and-silent-failure",
    "legacy-migration-and-strangler-scenarios",
    "architecture-judgment-under-constraint",
    "code-review-and-live-debugging",
    "glassdoor-company-prompts",
    "production-scenarios-and-follow-ups",
    "when-scenario-theatre-is-overkill",
    "observability-tooling-and-diagnostics-in-2026",
    "anti-patterns-and-interview-discipline",
    "live-whiteboard-scenarios-and-closing",
    "time-clocks-culture-and-certificates",
    "kestrel-proxies-request-limits-and-cancellation",
    "signalr-realtime-and-sticky-sessions",
    "serialization-contracts-and-breaking-clients",
    "ci-cd-artifacts-and-wrong-deploys",
    "cloud-cost-disk-and-resource-exhaustion",
    "native-aot-trimming-linux-versus-windows",
    "scheduler-locks-and-duplicate-work",
    "more-glassdoor-and-company-prompts",
    "more-production-drills-and-isolation-failures",
    "more-production-drills-and-anti-patterns",
]


SECTION18_SLUGS = [
    "git-fundamentals",
    "the-three-trees-and-file-lifecycle",
    "commits-messages-and-history",
    "branching-and-head",
    "merging-fast-forward-and-strategies",
    "rebase-versus-merge",
    "interactive-rebase-and-squash",
    "cherry-pick-and-patching",
    "conflicts-and-rerere",
    "remotes-fetch-pull-and-push",
    "reset-restore-revert-and-undo",
    "reflog-recovery-and-detached-head",
    "stash-worktrees-and-context-switching",
    "git-internals-object-model-and-packfiles",
    "branching-strategies-git-flow-and-trunk",
    "pull-requests-reviews-and-protected-branches",
    "hooks-attributes-ignore-and-lfs",
    "submodules-subtrees-and-monorepo-scale",
    "signing-security-and-history-rewriting-safety",
    "glassdoor-company-prompts",
    "production-scenarios-and-follow-ups",
    "when-git-theatre-is-overkill",
    "tooling-and-git-in-2026",
    "anti-patterns-and-interview-discipline",
    "live-whiteboard-git-and-closing",
    "bisect-and-finding-regressions",
    "history-search-blame-and-first-parent",
    "index-flags-skip-worktree-and-assume-unchanged",
    "refspecs-config-and-credential-helpers",
    "bundles-alternates-and-airgapped-transfer",
    "notes-replace-grafts-and-plumbing",
    "rebase-edges-abort-skip-and-preserve-merges",
    "windows-line-endings-case-and-azure-repos",
    "more-glassdoor-and-company-prompts",
    "more-production-drills-and-isolation-failures",
    "more-production-drills-and-anti-patterns",
]


SECTION20_SLUGS = [
    "react-fundamentals",
    "jsx-elements-and-the-rendering-model",
    "components-and-composition",
    "props-state-and-data-flow",
    "lists-keys-and-reconciliation",
    "events-forms-and-controlled-inputs",
    "hooks-fundamentals",
    "useeffect-in-depth",
    "advanced-hooks",
    "custom-hooks",
    "context-and-sharing-state",
    "refs-dom-and-imperative-handles",
    "class-components-and-legacy-apis",
    "fiber-concurrent-rendering-and-transitions",
    "performance-and-memoization",
    "react-19-actions-and-the-compiler",
    "server-components-and-the-client-boundary",
    "suspense-streaming-and-hydration",
    "routing-with-react-router",
    "state-management",
    "data-fetching-and-caching",
    "forms-at-scale-and-validation",
    "typescript-with-react",
    "testing-react-applications",
    "accessibility",
    "security-in-react-apps",
    "styling-design-systems-and-i18n",
    "error-handling-observability-and-debugging",
    "react-with-asp-net-core",
    "authentication-with-net-apis",
    "signalr-real-time-and-file-uploads",
    "architecture-and-feature-design",
    "next-js-ssr-and-hosting",
    "production-scenarios",
    "live-coding-and-debugging-scenarios",
    "anti-patterns-migration-and-senior-judgment",
]

SECTION21_SLUGS = [
    "azure-fundamentals-and-the-resource-model",
    "compute-choices-for-net-workloads",
    "azure-app-service-in-depth",
    "azure-functions-and-the-isolated-worker",
    "durable-functions-and-serverless-workflows",
    "azure-container-apps",
    "aks-for-net-teams",
    "microsoft-entra-id-and-app-registrations",
    "managed-identity-and-defaultazurecredential",
    "key-vault-and-app-configuration",
    "virtual-networks-private-endpoints-and-dns",
    "load-balancing-front-door-and-api-management",
    "blob-storage-queues-files-and-sas",
    "azure-sql-database-managed-instance-and-hyperscale",
    "cosmos-db-partitioning-consistency-and-rus",
    "redis-caching-and-azure-managed-redis",
    "azure-service-bus",
    "event-grid-event-hubs-and-storage-queues",
    "the-azure-sdk-for-net",
    "application-insights-opentelemetry-and-kql",
    "azure-devops-yaml-pipelines",
    "github-actions-and-workload-identity-federation",
    "bicep-arm-and-terraform",
    "rbac-policy-pim-and-defender",
    "high-availability-disaster-recovery-and-multi-region",
    "cost-finops-and-the-well-architected-framework",
    "signalr-static-web-apps-and-fullstack-hosting",
    "hybrid-connectivity-logic-apps-and-integration",
    "production-incidents-and-troubleshooting",
    "architecture-design-on-azure",
    "glassdoor-company-prompts",
    "reddit-and-senior-tech-screens",
    "live-coding-and-sdk-drills",
    "retirements-2026-changes-and-staying-current",
    "landing-zones-governance-and-platform-engineering",
    "anti-patterns-migration-and-senior-judgment",
]

SECTION22_SLUGS = [
    "rest-http-and-resource-design",
    "asp-net-core-hosting-and-kestrel",
    "middleware-pipeline-and-order",
    "controllers-versus-minimal-apis",
    "routing-constraints-and-endpoint-metadata",
    "model-binding-validation-and-problem-details",
    "http-verbs-status-codes-and-content-negotiation",
    "pagination-filtering-sorting-and-search",
    "api-versioning-and-contract-evolution",
    "openapi-documentation-and-client-generation",
    "filters-endpoint-filters-and-cross-cutting-concerns",
    "dependency-injection-lifetimes-and-captive-dependencies",
    "configuration-options-and-secrets",
    "authentication-jwt-cookies-and-identity",
    "authorization-roles-policies-and-resource-based-access",
    "cors-csrf-and-browser-security",
    "https-headers-rate-limiting-and-request-limits",
    "error-handling-iexceptionhandler-and-diagnostics",
    "logging-health-checks-and-opentelemetry",
    "caching-memory-distributed-output-and-hybridcache",
    "httpclient-resilience-and-downstream-calls",
    "background-work-channels-and-hosted-services",
    "ef-core-in-web-apis",
    "file-uploads-streaming-and-large-payloads",
    "grpc-signalr-and-server-sent-events",
    "testing-web-apis",
    "performance-thread-pool-and-native-aot",
    "api-gateways-yarp-bff-and-multi-tenant-apis",
    "architecture-dtos-vertical-slices-and-boundaries",
    "security-hardening-and-owasp-for-apis",
    "glassdoor-company-prompts",
    "reddit-and-senior-tech-screens",
    "live-coding-and-debugging-drills",
    "net-10-and-11-changes-and-staying-current",
    "production-deployment-zero-downtime-and-whiteboards",
    "anti-patterns-migration-and-senior-judgment",
]


SECTION3_SLUGS = [
    "mvc-introduction",
    "mvc-life-cycle",
    "mvc-vs-webforms",
    "authentication-and-authorization",
    "mvc-routing",
    "filters-in-mvc",
    "partial-views",
    "action-method-return-types",
    "validation",
    "areas-in-mvc",
    "viewdata-vs-viewbag-vs-tempdata",
    "output-caching",
    "bundling-and-minification",
    "scaffolding",
    "passing-data-between-controllers",
    "mvc-security",
    "razor-views-and-layouts",
    "child-actions-and-view-components",
    "model-binding-in-mvc",
    "action-selection-and-prg",
    "state-session-and-tempdata-internals",
    "validation-ajax-and-results",
    "html-helpers-and-view-engines",
    "controllers-factories-and-the-pipeline",
    "mvc-vs-web-api",
    "caching-testing-and-anti-forgery-details",
]


def _docs(name: str) -> Path:
    return repo_root() / "Docs" / name


def test_slug_csharp_and_aspnet():
    assert slug("OOPS and Classes in C#") == "oops-and-classes-in-csharp"
    assert slug("C# Collections") == "csharp-collections"
    assert slug("Abstract Class & Interface") == "abstract-class-interface"
    assert slug("Important / Mixed Questions") == "important-mixed-questions"
    assert slug(".NET Core Introduction") == "net-core-introduction"
    assert slug("Token Generation in ASP.NET Core") == "token-generation-in-asp-net-core"


def test_section1_q1_and_q45_wrap():
    parsed = parse_docs(_docs("section1.md"), "section1")
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].title == "What is Object-Oriented Programming (OOP) in C#?"
    assert by_n[1].topic_id == "oops-and-classes-in-csharp"
    assert by_n[1].id == "s1-q001"
    gold = (
        repo_root()
        / "content"
        / "section1"
        / "abstraction-in-csharp"
        / "q045.md"
    )
    gold_title = None
    for line in gold.read_text(encoding="utf-8").splitlines():
        if line.startswith("title:"):
            gold_title = line.split(":", 1)[1].strip()
            break
    assert by_n[45].title == gold_title
    assert (
        by_n[45].title
        == "What is the real-life difference between Abstract Class and Interface (Car example)?"
    )
    assert len(parsed.topics) == 25
    assert len(parsed.questions) == 357
    assert by_n[305].topic_id == "clr-and-net-runtime"
    assert by_n[305].title == "What is the CLR (Common Language Runtime) in .NET?"
    assert by_n[321].topic_id == "modern-csharp-language-features"
    assert by_n[346].topic_id == "threading-and-synchronization"
    assert by_n[367].topic_id == "serialization-and-reflection"
    assert by_n[367].title == "What is the difference between IDisposable and IAsyncDisposable?"


def test_section2_counts_wraps_and_slugs():
    parsed = parse_docs(_docs("section2.md"), "section2")
    assert len(parsed.topics) == 30
    assert len(parsed.questions) == 140
    assert [t[0] for t in parsed.topics] == SECTION2_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert (
        by_n[8].title
        == "How does the deployment model differ between .NET Framework and .NET Core?"
    )
    assert (
        by_n[69].title
        == "What is the difference between AddTransient, AddScoped, and AddSingleton?"
    )
    assert by_n[36].title == "What is routing in ASP.NET Core?"
    assert by_n[1].id == "s2-q001"
    assert by_n[1].topic_id == "net-core-introduction"
    assert by_n[1].order == 1
    assert by_n[85].topic_id == "hosting-and-kestrel"
    assert by_n[85].title == "What is Kestrel, and how does it differ from IIS and HTTP.sys?"
    assert by_n[104].topic_id == "minimal-apis"
    assert by_n[140].topic_id == "realtime-grpc-and-edge-cases"


def test_section3_counts_wraps_and_slugs():
    parsed = parse_docs(_docs("section3.md"), "section3")
    assert len(parsed.topics) == 26
    assert len(parsed.questions) == 140
    assert [t[0] for t in parsed.topics] == SECTION3_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert (
        by_n[12].title
        == "How do separation of concerns and testability differ in MVC vs WebForms?"
    )
    assert (
        by_n[16].title
        == "What is the difference between authentication and authorization in MVC?"
    )
    assert by_n[1].id == "s3-q001"
    assert by_n[1].topic_id == "mvc-introduction"
    assert by_n[1].title == "What is MVC (Model-View-Controller), and why is it used in ASP.NET?"
    assert by_n[80].topic_id == "bundling-and-minification"
    assert by_n[41].topic_id == "filters-in-mvc"
    assert (
        by_n[92].title
        == "What is the difference between IActionResult and ActionResult?"
    )
    assert by_n[93].topic_id == "razor-views-and-layouts"
    assert by_n[100].topic_id == "child-actions-and-view-components"
    assert by_n[131].topic_id == "mvc-vs-web-api"
    assert by_n[140].topic_id == "caching-testing-and-anti-forgery-details"


def test_section4_counts_q22_split_and_new_topics():
    parsed = parse_docs(_docs("section4.md"), "section4")
    assert len(parsed.topics) == 23
    assert len(parsed.questions) == 136
    assert [t[0] for t in parsed.topics] == SECTION4_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[22].title == "What is the difference between Select and SelectMany?"
    assert by_n[23].title == "What does the OrderBy operator do in LINQ?"
    assert by_n[32].title == "What does the Aggregate operator do in LINQ?"
    assert by_n[1].id == "s4-q001"
    assert by_n[1].topic_id == "linq-introduction"
    assert by_n[85].topic_id == "ienumerable-vs-iqueryable"
    assert by_n[85].title == "What is the difference between IEnumerable and IQueryable in LINQ?"
    assert by_n[90].topic_id == "expression-trees"
    assert by_n[112].topic_id == "linq-with-entity-framework"
    assert by_n[118].topic_id == "plinq"
    assert by_n[136].topic_id == "nulls-equality-and-advanced-joins"


def test_section5_counts_identity_heading_and_new_topics():
    parsed = parse_docs(_docs("section5.md"), "section5")
    assert len(parsed.topics) == 35
    assert len(parsed.questions) == 195
    assert [t[0] for t in parsed.topics] == SECTION5_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s5-q001"
    assert by_n[1].topic_id == "sql-identity-functions"
    assert (
        by_n[1].title
        == "What are the differences between @@IDENTITY, SCOPE_IDENTITY(), and IDENT_CURRENT() in SQL Server? Explain with examples."
    )
    assert by_n[32].topic_id == "sql-stored-procedures"
    assert by_n[102].topic_id == "char-vs-varchar"
    assert by_n[103].topic_id == "sql-indexes"
    assert by_n[103].title == "What is an index in SQL Server, and how does it improve query performance?"
    assert by_n[120].topic_id == "locks-blocking-and-isolation"
    assert by_n[145].topic_id == "window-functions-ctes-and-apply"
    assert by_n[178].topic_id == "security-json-and-recovery"
    assert by_n[178].title == "What is connection pooling, and what connection-string settings affect it?"
    assert by_n[179].topic_id == "production-query-tuning-and-diagnostics"
    assert by_n[179].title == (
        "How would you start analyzing and fixing a slow-running query or stored procedure in production?"
    )
    assert by_n[184].title == (
        "What tools and DMVs do you use daily for SQL Server monitoring and diagnostics?"
    )
    assert by_n[187].topic_id == "always-on-ha-dr-azure-and-migration"
    assert by_n[187].title == (
        "Explain Always On Availability Groups. How have you implemented or troubleshot them in your projects?"
    )
    assert by_n[193].title == (
        "What are the key differences and considerations between Azure SQL Database, Managed Instance, and SQL Server on a VM?"
    )
    assert by_n[195].title == (
        "Tell me about a time you significantly improved database or query performance in production. What was the impact?"
    )


def test_section6_counts_headings_and_new_topics():
    parsed = parse_docs(_docs("section6.md"), "section6")
    assert len(parsed.topics) == 29
    assert len(parsed.questions) == 172
    assert [t[0] for t in parsed.topics] == SECTION6_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s6-q001"
    assert by_n[1].topic_id == "design-patterns-introduction"
    assert by_n[1].title == "What are design patterns in software design?"
    assert by_n[9].topic_id == "singleton-pattern"
    assert by_n[18].topic_id == "factory-pattern"
    assert by_n[58].topic_id == "chain-of-responsibility-pattern"
    assert by_n[64].title == (
        "How does Chain of Responsibility improve flexibility in assigning responsibilities?"
    )
    assert by_n[65].topic_id == "factory-method-pattern"
    assert by_n[65].title == (
        "What is the Factory Method Pattern, and how does it differ from a simple factory class?"
    )
    assert by_n[95].topic_id == "observer-pattern"
    assert by_n[134].topic_id == "pattern-comparisons"
    assert by_n[145].topic_id == "singleton-internals-and-di"
    assert by_n[151].topic_id == "net-bcl-and-framework-patterns"
    assert by_n[172].topic_id == "anti-patterns-and-pattern-discipline"
    assert by_n[172].title == "What is the Rule of Three when deciding to introduce a pattern?"


def test_section7_counts_headings_and_topics():
    parsed = parse_docs(_docs("section7.md"), "section7")
    assert len(parsed.topics) == 28
    assert len(parsed.questions) == 248
    assert [t[0] for t in parsed.topics] == SECTION7_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s7-q001"
    assert by_n[1].topic_id == "performance-fundamentals"
    assert by_n[1].title == (
        "What is application performance, and how do you distinguish latency from throughput?"
    )
    assert by_n[9].topic_id == "diagnosing-slow-apis"
    assert by_n[17].topic_id == "profiling-and-measurement"
    assert by_n[31].topic_id == "gc-and-memory-performance"
    assert by_n[57].topic_id == "thread-pool-and-async-performance"
    assert by_n[73].topic_id == "asp-net-core-throughput"
    assert by_n[94].topic_id == "ef-core-query-performance"
    assert by_n[107].topic_id == "sql-performance-for-application-developers"
    assert by_n[141].topic_id == "production-performance-scenarios"
    assert by_n[160].topic_id == "performance-anti-patterns"
    assert by_n[160].title == (
        "What is cargo-cult performance tuning, and how do you avoid it?"
    )
    assert by_n[161].topic_id == "gc-leaks-and-containers"
    assert by_n[181].topic_id == "hybridcache-http-caching-and-redis"
    assert by_n[181].title == (
        "What is HybridCache, and when would you pick it over IMemoryCache or IDistributedCache?"
    )
    assert by_n[208].topic_id == "asp-net-core-request-pitfalls"
    assert by_n[224].topic_id == "resilience-timeouts-and-load-shedding"
    assert by_n[248].topic_id == "more-performance-anti-patterns"
    assert by_n[248].title == (
        "Why is Stopwatch in a single request a poor substitute for a percentile SLO?"
    )


def test_section8_counts_headings_and_topics():
    parsed = parse_docs(_docs("section8.md"), "section8")
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 310
    assert [t[0] for t in parsed.topics] == SECTION8_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s8-q001"
    assert by_n[1].topic_id == "angular-fundamentals"
    assert by_n[1].title == (
        "What is Angular, and how does it differ from AngularJS?"
    )
    assert by_n[17].topic_id == "standalone-components-and-ngmodules"
    assert by_n[57].topic_id == "dependency-injection"
    assert by_n[67].topic_id == "change-detection"
    assert by_n[83].topic_id == "zone-js-and-zoneless"
    assert by_n[91].topic_id == "signals"
    assert by_n[91].title == (
        "What is a signal, and how does it differ from an RxJS Observable?"
    )
    assert by_n[103].topic_id == "rxjs-in-angular"
    assert by_n[115].topic_id == "state-management"
    assert by_n[138].topic_id == "forms"
    assert by_n[157].topic_id == "ssr-hydration-and-rendering"
    assert by_n[195].topic_id == "production-scenarios"
    assert by_n[214].topic_id == "anti-patterns"
    assert by_n[214].title == (
        "Why is ignoring zoneless notifications and expecting Zone.js forever an anti-pattern?"
    )
    assert by_n[215].topic_id == "view-encapsulation-styling-and-dynamic-views"
    assert by_n[224].topic_id == "di-resolution-modifiers-and-app-startup"
    assert by_n[242].topic_id == "expression-changed-after-checked"
    assert by_n[242].title == "What causes ExpressionChangedAfterItHasBeenCheckedError?"
    assert by_n[251].topic_id == "rxjs-interview-patterns"
    assert by_n[259].topic_id == "control-value-accessor-and-typed-forms"
    assert by_n[288].topic_id == "ssr-safety-images-and-web-vitals"
    assert by_n[300].topic_id == "build-cli-elements-and-federation"
    assert by_n[310].topic_id == "more-angular-anti-patterns"
    assert by_n[310].title == (
        "Why is leaving a HostListener on document without DestroyRef an anti-pattern?"
    )


def test_section9_counts_headings_and_topics():
    parsed = parse_docs(_docs("section9.md"), "section9")
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 316
    assert [t[0] for t in parsed.topics] == SECTION9_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s9-q001"
    assert by_n[1].topic_id == "microservices-fundamentals"
    assert by_n[1].title == (
        "What are microservices, and how do they differ from a monolith?"
    )
    assert by_n[9].topic_id == "monolith-versus-microservices"
    assert by_n[17].topic_id == "service-boundaries-and-ddd"
    assert by_n[25].topic_id == "database-per-service"
    assert by_n[49].topic_id == "api-gateway-and-bff"
    assert by_n[65].topic_id == "service-mesh"
    assert by_n[79].topic_id == "saga-pattern"
    assert by_n[79].title == (
        "What is the saga pattern, and what problem does it solve?"
    )
    assert by_n[87].topic_id == "outbox-idempotency-and-cdc"
    assert by_n[103].topic_id == "event-driven-architecture-and-brokers"
    assert by_n[113].topic_id == "resilience-patterns"
    assert by_n[135].topic_id == "deployment-containers-and-kubernetes"
    assert by_n[187].topic_id == "net-microservices-stack"
    assert by_n[187].title == (
        "What is the typical .NET stack for microservices in 2026?"
    )
    assert by_n[195].topic_id == "production-scenarios"
    assert by_n[220].topic_id == "anti-patterns"
    assert by_n[220].title == (
        "What is the biggest mistake teams make when adopting microservices?"
    )
    assert by_n[221].topic_id == "ddd-context-mapping-and-event-storming"
    assert by_n[229].topic_id == "kafka-internals-for-microservices"
    assert by_n[239].topic_id == "outbox-cdc-and-idempotency-internals"
    assert by_n[239].title == (
        "The outbox publisher sent an event and crashed before marking it published. What happens next?"
    )
    assert by_n[248].topic_id == "saga-edges-and-workflows"
    assert by_n[257].topic_id == "communication-semantics-and-aggregation"
    assert by_n[266].topic_id == "data-cache-and-distributed-identity"
    assert by_n[275].topic_id == "kubernetes-operations"
    assert by_n[284].topic_id == "security-tenancy-and-blast-radius"
    assert by_n[292].topic_id == "platform-repos-and-ownership"
    assert by_n[300].topic_id == "more-production-scenarios"
    assert by_n[309].topic_id == "more-microservices-anti-patterns"
    assert by_n[316].topic_id == "more-microservices-anti-patterns"
    assert by_n[316].title == (
        "Why is treating service count as an architecture-maturity metric an anti-pattern?"
    )


def test_section10_counts_headings_and_topics():
    parsed = parse_docs(_docs("section10.md"), "section10")
    assert len(parsed.topics) == 21
    assert len(parsed.questions) == 172
    assert [t[0] for t in parsed.topics] == SECTION10_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s10-q001"
    assert by_n[1].topic_id == "decomposition-patterns"
    assert by_n[1].title == (
        "What is the Decompose by Business Capability pattern, and how do you identify capabilities?"
    )
    assert by_n[9].topic_id == "gateway-routing-aggregation-and-offloading"
    assert by_n[17].topic_id == "messaging-integration-patterns"
    assert by_n[23].title == (
        "What is the Claim Check pattern, and when would you keep a large payload out of the broker?"
    )
    assert by_n[27].topic_id == "query-cache-and-payload-patterns"
    assert by_n[35].topic_id == "consistency-and-workflow-patterns"
    assert by_n[43].topic_id == "rate-limiting-throttling-and-named-resilience"
    assert by_n[51].topic_id == "observability-named-patterns"
    assert by_n[57].topic_id == "chassis-discovery-and-deployment-patterns"
    assert by_n[67].topic_id == "pattern-selection-interviews"
    assert by_n[67].title == (
        "A payment and an inventory update must both happen or both undo. Which pattern do you name first, and why?"
    )
    assert by_n[74].title == (
        "A video upload is too large for the message bus. Which pattern, and where does the payload live?"
    )
    assert by_n[77].topic_id == "pattern-discipline-and-anti-patterns"
    assert by_n[84].topic_id == "pattern-discipline-and-anti-patterns"
    assert by_n[84].title == (
        "How do you decide that a pattern is not worth its extra moving parts?"
    )
    assert by_n[85].topic_id == "migration-and-anti-corruption-patterns"
    assert by_n[85].title == (
        "What is the Strangler Fig pattern, and what sits in front of the old system during migration?"
    )
    assert by_n[86].title == (
        "What is the Anti-Corruption Layer, and how does it keep a legacy model out of a new service?"
    )
    assert by_n[93].topic_id == "named-data-boundary-patterns"
    assert by_n[101].topic_id == "named-query-and-write-side-patterns"
    assert by_n[109].topic_id == "named-gateway-bff-and-mesh-patterns"
    assert by_n[117].topic_id == "named-resilience-catalog"
    assert by_n[117].title == (
        "What is the Circuit Breaker pattern, and what are its three states?"
    )
    assert by_n[125].topic_id == "named-security-and-configuration-patterns"
    assert by_n[133].topic_id == "named-testing-and-observability-catalog"
    assert by_n[141].topic_id == "named-deployment-and-rollout-catalog"
    assert by_n[149].topic_id == "more-named-messaging-and-workflow-patterns"
    assert by_n[157].topic_id == "more-pattern-selection-interviews"
    assert by_n[165].topic_id == "more-pattern-discipline-and-anti-patterns"
    assert by_n[172].topic_id == "more-pattern-discipline-and-anti-patterns"
    assert by_n[172].title == (
        "How do you decide among API Composition, CQRS, and Event-Carried State Transfer for a cross-service read?"
    )


def test_section11_counts_headings_and_topics():
    parsed = parse_docs(_docs("section11.md"), "section11")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION11_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s11-q001"
    assert by_n[1].topic_id == "entity-framework-fundamentals"
    assert by_n[1].title == (
        "What is Entity Framework, and why do .NET teams use an ORM instead of writing every SQL statement by hand?"
    )
    assert by_n[9].topic_id == "code-first-database-first-and-model-first"
    assert by_n[16].title == (
        "Deloitte asked which EF Core approach scales best. How would you answer, and what follow-up would you expect?"
    )
    assert by_n[17].topic_id == "dbcontext-and-dbset"
    assert by_n[23].title == (
        "You inject DbContext into a singleton BackgroundService and get random errors. What is wrong, and how do you fix it?"
    )
    assert by_n[25].topic_id == "entity-lifecycle-and-states"
    assert by_n[33].topic_id == "change-tracking"
    assert by_n[41].topic_id == "loading-strategies"
    assert by_n[49].topic_id == "querying-and-linq-translation"
    assert by_n[57].topic_id == "relationships-and-navigation-properties"
    assert by_n[65].topic_id == "mapping-configuration"
    assert by_n[73].topic_id == "keys-indexes-and-constraints"
    assert by_n[81].topic_id == "inheritance-mapping"
    assert by_n[89].topic_id == "owned-types-shadow-properties-and-value-objects"
    assert by_n[97].topic_id == "global-query-filters-and-soft-delete"
    assert by_n[105].topic_id == "migrations-and-schema-evolution"
    assert by_n[108].title == (
        "Why is calling Database.Migrate at application startup unsafe once you have more than one instance?"
    )
    assert by_n[115].topic_id == "concurrency"
    assert by_n[121].title == (
        "Koalafi asked how you debug unacceptable page locks in a .NET Core app using Entity Framework. What is your process?"
    )
    assert by_n[123].topic_id == "transactions-and-saving"
    assert by_n[131].topic_id == "raw-sql-stored-procedures-and-views"
    assert by_n[139].topic_id == "interceptors-auditing-and-resilience"
    assert by_n[147].topic_id == "testing-ef-core"
    assert by_n[155].topic_id == "providers-and-platform-features"
    assert by_n[163].topic_id == "disconnected-entities-and-web-apis"
    assert by_n[171].topic_id == "architecture-around-ef-core"
    assert by_n[179].topic_id == "production-scenarios"
    assert by_n[190].title == (
        "Innova Solutions asked about the N-plus-one problem in Entity Framework. How do you explain it and prove a fix?"
    )
    assert by_n[195].topic_id == "anti-patterns"
    assert by_n[209].topic_id == "modern-ef-core-features"
    assert by_n[216].topic_id == "modern-ef-core-features"
    assert by_n[216].title == (
        "What EF Core features matter for Native AOT, and which LINQ patterns still need a fallback?"
    )
    assert by_n[217].topic_id == "logging-diagnostics-and-query-inspection"
    assert by_n[222].title == (
        "BlackLine asked how you debug SQL queries using SSMS and Entity Framework together. What is your process?"
    )
    assert by_n[225].topic_id == "change-tracker-apis-and-disconnected-graphs"
    assert by_n[233].topic_id == "backing-fields-constructors-and-ddd-mapping"
    assert by_n[241].topic_id == "relationship-edge-cases"
    assert by_n[247].title == (
        "Cognizant asked you to configure a one-to-many between Customer and Order using the Fluent API. What does the mapping look like?"
    )
    assert by_n[249].topic_id == "query-translation-edges"
    assert by_n[251].title == (
        "Your Contains list hits SQL Server's 2,100-parameter wall. What happens in EF Core 8 versus EF Core 10, and how do you fix it?"
    )
    assert by_n[257].topic_id == "migrations-tooling-and-schema-surgery"
    assert by_n[261].title == (
        "What is HasTrigger, and why can a SQL Server trigger break SaveChanges until you declare it?"
    )
    assert by_n[265].topic_id == "dbcontext-pooling-tenancy-and-hosting"
    assert by_n[273].topic_id == "testing-with-real-providers"
    assert by_n[281].topic_id == "functions-views-triggers-and-advanced-mapping"
    assert by_n[289].topic_id == "security-tenancy-models-and-connections"
    assert by_n[296].title == (
        "EPAM asked how you would optimize an Entity Framework query. What is your one-minute process?"
    )
    assert by_n[297].topic_id == "more-2026-features-production-drills-and-anti-patterns"
    assert by_n[302].title == (
        "Infosys asked you to write a join query using Entity Framework. How do you answer with both navigation properties and a join clause?"
    )
    assert by_n[304].topic_id == "more-2026-features-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "What is the difference between Database.BeginTransaction and TransactionScope, and when does ambient enlistment bite you?"
    )


def test_section12_counts_headings_and_topics():
    parsed = parse_docs(_docs("section12.md"), "section12")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION12_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s12-q001"
    assert by_n[1].topic_id == "system-design-interview-fundamentals"
    assert by_n[1].title == (
        "What does a system design interview actually test, and how is it different from a coding round?"
    )
    assert by_n[9].topic_id == "capacity-estimation-and-latency-numbers"
    assert by_n[17].topic_id == "load-balancing-dns-and-traffic-entry"
    assert by_n[25].topic_id == "caching"
    assert by_n[33].topic_id == "databases-replication-and-sharding"
    assert by_n[41].topic_id == "consistent-hashing-partitioning-and-unique-ids"
    assert by_n[49].topic_id == "messaging-queues-and-streaming-building-blocks"
    assert by_n[57].topic_id == "rate-limiting-and-api-protection"
    assert by_n[64].title == (
        "Amazon asked candidates to design a rate limiter. What follow-up would you expect after the token-bucket sketch?"
    )
    assert by_n[65].topic_id == "design-a-url-shortener"
    assert by_n[65].title == (
        "How would you design a URL shortener such as TinyURL or bit.ly?"
    )
    assert by_n[71].title == (
        "Uber Freight asked you to design a distributed URL shortener for very high redirect traffic. What changes from the toy design?"
    )
    assert by_n[73].topic_id == "design-a-news-feed"
    assert by_n[79].title == (
        "Meta's news-feed question is their most reported system design prompt. What deep dive would you pick in the first ten minutes?"
    )
    assert by_n[81].topic_id == "design-chat-and-messaging"
    assert by_n[87].title == (
        "JFrog asked how you would design a scalable real-time chat application that supports millions of users. How do you start?"
    )
    assert by_n[89].topic_id == "design-video-streaming"
    assert by_n[97].topic_id == "design-ride-sharing-and-geospatial"
    assert by_n[105].topic_id == "design-file-storage-and-sync"
    assert by_n[113].topic_id == "design-search-crawler-and-typeahead"
    assert by_n[121].topic_id == "design-e-commerce-payments-and-booking"
    assert by_n[127].title == (
        "Capital One asked you to design a payment system. What ledger, reconciliation, and webhook pieces do you put on the board?"
    )
    assert by_n[129].topic_id == "design-notifications-and-real-time-delivery"
    assert by_n[134].title == (
        "Coreweave asked candidates to design a notification system for bursty writes of about 1 million per second. What store and queue do you pick?"
    )
    assert by_n[137].topic_id == "design-collaboration-presence-and-live"
    assert by_n[145].topic_id == "design-distributed-primitives"
    assert by_n[152].title == (
        "Datadog asked you to design a highly available distributed stats collection system with fast recent reads and persisted history. How would you split hot and cold paths?"
    )
    assert by_n[153].topic_id == "design-observability-flags-and-experiments"
    assert by_n[161].topic_id == "design-genai-and-llm-systems"
    assert by_n[169].topic_id == "company-flavoured-glassdoor-prompts"
    assert by_n[169].title == (
        "Bloomberg asked you to design a real-time scalable service and discuss growth, reliability, and edge cases. How do you run the 60 minutes?"
    )
    assert by_n[170].title == (
        "College Board asked you to design a system where users search for testing locations and schedule tests. What is the hard part?"
    )
    assert by_n[185].topic_id == "failure-modes-consistency-and-trade-offs"
    assert by_n[193].topic_id == "production-scenarios-and-follow-ups"
    assert by_n[209].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[216].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[216].title == (
        "How do you close a system design interview in the last two minutes?"
    )
    assert by_n[217].topic_id == "more-canonical-product-designs"
    assert by_n[217].title == (
        "How would you design Pastebin, and why does the paste body live in object storage rather than in the row?"
    )
    assert by_n[218].title == (
        "How would you design Instagram, and how is the media pipeline different from a Twitter-style text feed?"
    )
    assert by_n[225].topic_id == "design-a-load-balancer-cdn-and-webhook-service"
    assert by_n[230].title == (
        "Shopify asked you to design a webhook delivery system covering backoff, ordering, dead-letter queues, and a consumer offline for hours. How do you answer?"
    )
    assert by_n[233].topic_id == "api-design-in-a-system-design-round"
    assert by_n[241].topic_id == "stream-processing-ads-and-top-k"
    assert by_n[246].title == (
        "Google asked candidates to design ad-click aggregation. What is the hard part after you put a log in front?"
    )
    assert by_n[249].topic_id == "time-series-logging-internals-and-data-pipelines"
    assert by_n[257].topic_id == "consensus-leases-and-leader-election"
    assert by_n[259].title == (
        "Why can a Raft cluster have a leader whose reads are still not linearizable?"
    )
    assert by_n[265].topic_id == "storage-engines-and-approximate-structures"
    assert by_n[269].title == (
        "What is PACELC, and how does it fix a CAP answer that only talks about partitions?"
    )
    assert by_n[273].topic_id == "multi-region-and-geo-systems"
    assert by_n[275].title == (
        "Two customers in different regions buy the last item at the same time. How do you not double-sell?"
    )
    assert by_n[281].topic_id == "security-auth-and-privacy-as-design"
    assert by_n[289].topic_id == "more-glassdoor-and-company-prompts"
    assert by_n[289].title == (
        "Align Technology asked you to design a system for an app like Instagram. What do you scope in the first five minutes?"
    )
    assert by_n[296].title == (
        "A staff interviewer asks you to design a strongly consistent multi-region metadata service. Where do you start?"
    )
    assert by_n[297].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "How do you evolve a single-region design into two regions without pretending the first drawing was globally correct?"
    )


def test_section13_counts_headings_and_topics():
    parsed = parse_docs(_docs("section13.md"), "section13")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION13_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s13-q001"
    assert by_n[1].topic_id == "clean-architecture-fundamentals"
    assert by_n[1].title == (
        "What is Clean Architecture, and what problem does it claim to solve?"
    )
    assert by_n[6].title == (
        "IBM asked you to explain Clean Architecture and how you implemented it. How do you answer without reciting a diagram?"
    )
    assert by_n[9].topic_id == "the-dependency-rule-and-dip"
    assert by_n[17].topic_id == "layers-circles-and-boundaries"
    assert by_n[25].topic_id == "entities-and-the-domain-model"
    assert by_n[33].topic_id == "use-cases-interactors-and-application-services"
    assert by_n[41].topic_id == "interface-adapters-controllers-presenters-and-gateways"
    assert by_n[49].topic_id == "ports-adapters-hexagonal-and-onion"
    assert by_n[57].topic_id == "data-crossing-boundaries-and-mapping"
    assert by_n[60].title == (
        "AutoMapper 15 now needs a commercial license for larger companies. How would you map between layers in 2026?"
    )
    assert by_n[65].topic_id == "repositories-unit-of-work-and-persistence"
    assert by_n[73].topic_id == "validation-authorization-and-transactions"
    assert by_n[81].topic_id == "dependency-injection-and-the-composition-root"
    assert by_n[86].title == (
        "Grab asked about Clean Architecture and SOLID. How does constructor injection at the composition root demonstrate DIP?"
    )
    assert by_n[89].topic_id == "mediatr-cqrs-and-the-application-pipeline"
    assert by_n[92].title == (
        "MediatR 13 moved to a dual commercial license in July 2025. What do you use instead, and what stays the same?"
    )
    assert by_n[97].topic_id == "ddd-tactical-patterns-in-the-core"
    assert by_n[105].topic_id == "vertical-slice-versus-layered-packaging"
    assert by_n[113].topic_id == "net-project-layout-and-templates"
    assert by_n[121].topic_id == "testing-architecture-tests-and-fitness-functions"
    assert by_n[129].topic_id == "logging-metrics-and-cross-cutting-concerns"
    assert by_n[137].topic_id == "modular-monoliths-and-bounded-contexts"
    assert by_n[145].topic_id == "migrating-legacy-code-to-clean-architecture"
    assert by_n[153].topic_id == "glassdoor-company-prompts"
    assert by_n[153].title == (
        "IBM asked you to explain Clean Architecture and how you implemented it. Which project, port, and test do you walk through first?"
    )
    assert by_n[155].title == (
        "Monks rejected candidates whose take-home lacked a clean separation between business logic and data layers. What does that separation look like in a two-hour assessment?"
    )
    assert by_n[169].topic_id == "production-scenarios-and-follow-ups"
    assert by_n[185].topic_id == "when-clean-architecture-is-overkill"
    assert by_n[193].topic_id == "solid-applied-to-clean-architecture"
    assert by_n[201].topic_id == "templates-licensing-and-tooling-in-2026"
    assert by_n[209].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[216].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[216].title == (
        "What is the one rule you would keep if you deleted the four-project template tomorrow?"
    )
    assert by_n[217].topic_id == "domain-events-in-the-pipeline"
    assert by_n[217].title == (
        "How do you collect domain events on an aggregate and dispatch them without the domain knowing MediatR?"
    )
    assert by_n[218].title == (
        "Why dispatch domain events after SaveChanges succeeds rather than before?"
    )
    assert by_n[225].topic_id == "result-pattern-domain-errors-and-problem-details"
    assert by_n[226].title == (
        "How does the Result pattern at the use-case boundary map onto RFC 7807 Problem Details in the adapter?"
    )
    assert by_n[233].topic_id == "aggregates-identity-and-encapsulation"
    assert by_n[239].title == (
        "Billie asked about value-object immutability and persisting value objects. How do you persist them without turning them into entities?"
    )
    assert by_n[241].topic_id == "iapplicationdbcontext-versus-repositories"
    assert by_n[241].title == (
        "Jason Taylor's template exposes IApplicationDbContext with DbSet properties to Application. Does that break the Dependency Rule?"
    )
    assert by_n[249].topic_id == "repr-fastendpoints-and-alternative-adapters"
    assert by_n[249].title == (
        "What is the REPR pattern, and how is it a driving-adapter shape rather than a replacement for use cases?"
    )
    assert by_n[257].topic_id == "read-models-dapper-and-projections"
    assert by_n[265].topic_id == "value-objects-enumerations-and-primitive-obsession"
    assert by_n[273].topic_id == "use-case-idempotency-concurrency-and-long-running-flows"
    assert by_n[275].title == (
        "A use case already charged the card and then the database save failed. How does the domain distinguish retry-safe from unsafe?"
    )
    assert by_n[281].topic_id == "more-glassdoor-and-company-prompts"
    assert by_n[281].title == (
        "Billie spent an hour on Hexagonal architecture, aggregates, factories, repositories, and value objects, and explicitly not on microservices. How do you run that interview?"
    )
    assert by_n[282].title == (
        "Trendyol asked how you apply DDD and TDD in a real production system. Which test and which aggregate do you walk through?"
    )
    assert by_n[289].topic_id == "architecture-enforcement-nsdepcop-and-adrs"
    assert by_n[290].title == (
        "What did the ardalis min-clean template change, and when is one project plus NsDepCop enough?"
    )
    assert by_n[297].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "If you could add only one missing piece to a four-project template that is still anemic, what would it be and why?"
    )


def test_section14_counts_headings_and_topics():
    parsed = parse_docs(_docs("section14.md"), "section14")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION14_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s14-q001"
    assert by_n[1].topic_id == "domain-driven-design-fundamentals"
    assert by_n[1].title == (
        "What is Domain-Driven Design, and what problem does it claim to solve?"
    )
    assert by_n[6].title == (
        'Euroclear asked "What is Domain Driven Design?" How do you answer without reciting a glossary?'
    )
    assert by_n[9].topic_id == "ubiquitous-language"
    assert by_n[17].topic_id == "bounded-contexts"
    assert by_n[21].title == (
        "Is a bounded context the same as a microservice, and what goes wrong when you treat them as identical?"
    )
    assert by_n[25].topic_id == "subdomains-core-supporting-and-generic"
    assert by_n[33].topic_id == "context-mapping"
    assert by_n[36].title == (
        "What is an anti-corruption layer in Evans's mapping, and when do you need one?"
    )
    assert by_n[41].topic_id == "entities-and-identity"
    assert by_n[49].topic_id == "value-objects"
    assert by_n[54].title == (
        "Billie asked about value-object immutability, side-effect-free behavior, and persisting value objects. How do you answer in C#?"
    )
    assert by_n[57].topic_id == "aggregates-and-aggregate-roots"
    assert by_n[59].title == (
        "What are Vaughn Vernon's rules for designing aggregates?"
    )
    assert by_n[65].topic_id == "domain-services-factories-and-modules"
    assert by_n[73].topic_id == "repositories-and-persistence-ignorance"
    assert by_n[81].topic_id == "invariants-validation-and-specifications"
    assert by_n[89].topic_id == "domain-events-versus-integration-events"
    assert by_n[97].topic_id == "event-storming-and-collaborative-modeling"
    assert by_n[105].topic_id == "cqrs-and-event-sourcing-in-ddd"
    assert by_n[111].title == (
        "Gun.io asked Domain-Driven Design, CQRS, design patterns, and system design together. How do you keep CQRS inside the DDD answer?"
    )
    assert by_n[113].topic_id == "process-managers-sagas-and-policies"
    assert by_n[121].topic_id == "ddd-with-microservices-and-modular-monoliths"
    assert by_n[129].topic_id == "persistence-mapping-and-the-domain-model"
    assert by_n[137].topic_id == "testing-the-domain-model"
    assert by_n[139].title == (
        "How does TDD work with DDD, and what does Trendyol mean when they ask how you apply both in production?"
    )
    assert by_n[145].topic_id == "migrating-legacy-code-to-ddd"
    assert by_n[153].topic_id == "glassdoor-company-prompts"
    assert by_n[153].title == (
        "Euroclear asked you to explain Domain-Driven Design. Which bounded context, ubiquitous-language example, and aggregate do you walk through first?"
    )
    assert by_n[154].title == (
        "Billie spent more than an hour on Hexagonal architecture, aggregates, factories, repositories, and value objects, and they said it was not a microservices round. How do you keep the answer inside one process?"
    )
    assert by_n[157].title == (
        'Revolut jumped to "What is DDD, CQRS, ACID, SOLID?" How do you answer DDD in one minute without mixing in the rest?'
    )
    assert by_n[169].topic_id == "production-scenarios-and-follow-ups"
    assert by_n[169].title == (
        "Two orders try to reserve the last item in inventory. Which aggregate owns the invariant, and how do you stop a negative stock?"
    )
    assert by_n[185].topic_id == "when-ddd-is-overkill"
    assert by_n[193].topic_id == "strategic-versus-tactical-ddd"
    assert by_n[201].topic_id == "tooling-and-ddd-in-2026"
    assert by_n[201].title == (
        "What are Dynamic Consistency Boundaries, and how do they question whether the aggregate must be the only consistency boundary?"
    )
    assert by_n[209].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[216].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[216].title == (
        "If you could add only one missing piece to a CRUD codebase that is about to get complex, what would it be and why?"
    )
    assert by_n[217].topic_id == "creation-reconstitution-and-factories"
    assert by_n[217].title == (
        "How does a creation factory differ from a reconstitution factory when loading an aggregate?"
    )
    assert by_n[218].title == (
        "Why must reconstitution skip invariant checks and domain events that PlaceOrder would raise?"
    )
    assert by_n[225].topic_id == "local-entities-identity-and-equality"
    assert by_n[225].title == (
        "What is a local entity, and why is an OrderLine an entity inside Order rather than an aggregate root?"
    )
    assert by_n[233].topic_id == "collection-encapsulation-and-tell-do-not-ask"
    assert by_n[234].title == (
        "What is Tell Don't Ask, and how does order.AddLine(...) beat reading lines, computing, and writing back?"
    )
    assert by_n[241].topic_id == "uniqueness-time-and-cross-aggregate-rules"
    assert by_n[247].title == (
        "How do you model a bank transfer between two Account aggregates without a distributed transaction?"
    )
    assert by_n[249].topic_id == "state-machines-enumerations-and-money"
    assert by_n[257].topic_id == "authorization-tenancy-and-the-domain"
    assert by_n[261].title == (
        "How do you honour a right-to-be-forgotten request on an event-sourced Person without rewriting history as if it never happened?"
    )
    assert by_n[265].topic_id == "supple-design-and-large-scale-structure"
    assert by_n[273].topic_id == "net-event-sourcing-and-process-manager-tooling"
    assert by_n[273].title == (
        "How does Marten store and reconstitute a .NET aggregate from an event stream?"
    )
    assert by_n[281].topic_id == "whiteboard-domain-designs"
    assert by_n[281].title == (
        "On a whiteboard, when does a ShoppingCart become an Order, and why are they usually different aggregates or even different contexts?"
    )
    assert by_n[289].topic_id == "more-glassdoor-and-company-prompts"
    assert by_n[289].title == (
        "Bold.co asked DDD together with design patterns and integration tests. Which aggregate test and which adapter test do you show?"
    )
    assert by_n[290].title == (
        "Revolut's live-coding round grades speed, maintainability, and unit tests. How do you grow a small kata into a tiny always-valid aggregate without drowning in ceremony?"
    )
    assert by_n[297].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "If you could delete one cargo-cult DDD artifact from a codebase that still has an anemic core, what would you delete first and why?"
    )


def test_section15_counts_headings_and_topics():
    parsed = parse_docs(_docs("section15.md"), "section15")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION15_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s15-q001"
    assert by_n[1].topic_id == "docker-and-containerization-fundamentals"
    assert by_n[1].title == (
        "What is Docker, and what problem does containerization claim to solve?"
    )
    assert by_n[6].title == (
        'Amazon asked "How does a Docker container work?" How do you answer without reciting a glossary?'
    )
    assert by_n[9].topic_id == "images-versus-containers"
    assert by_n[17].topic_id == "namespaces-cgroups-and-the-linux-kernel"
    assert by_n[25].topic_id == "dockerfile-instructions-and-build-context"
    assert by_n[32].title == (
        "Infosys asked what a Dockerfile is and what FROM does. How do you answer in two sentences then walk a real file?"
    )
    assert by_n[33].topic_id == "layers-caching-and-image-size"
    assert by_n[41].topic_id == "multi-stage-builds-and-base-images"
    assert by_n[48].title == (
        "CarGurus asked about Dockerfile best practices for security, scalability, and reliability. How do you answer in five minutes?"
    )
    assert by_n[49].topic_id == "cmd-entrypoint-pid-1-and-signals"
    assert by_n[57].topic_id == "volumes-bind-mounts-and-storage-drivers"
    assert by_n[65].topic_id == "docker-networking"
    assert by_n[73].topic_id == "docker-compose"
    assert by_n[81].topic_id == "registries-tags-and-image-provenance"
    assert by_n[89].topic_id == "container-security-and-least-privilege"
    assert by_n[97].topic_id == "resource-limits-healthchecks-and-restart-policies"
    assert by_n[105].topic_id == "net-container-images-and-runtime"
    assert by_n[113].topic_id == "buildkit-secrets-and-multi-platform-builds"
    assert by_n[121].topic_id == "docker-swarm-and-compose-at-scale"
    assert by_n[129].topic_id == "docker-versus-kubernetes-and-orchestration-handoff"
    assert by_n[134].title == (
        "Sprinklr asked Kubernetes, Docker, and operating systems together. How do you keep the Docker answer inside the kernel and the image?"
    )
    assert by_n[137].topic_id == "testing-with-containers"
    assert by_n[145].topic_id == "ci-cd-logging-and-observability-of-containers"
    assert by_n[153].topic_id == "glassdoor-company-prompts"
    assert by_n[153].title == (
        "Amazon asked how a Docker container works. Which namespaces, which cgroup, and which writable layer do you walk through first?"
    )
    assert by_n[154].title == (
        "CarGurus asked Dockerfile best practices for security, scalability, and reliability. Which five practices do you name, and which one do you refuse to skip?"
    )
    assert by_n[169].topic_id == "production-scenarios-and-follow-ups"
    assert by_n[169].title == (
        "A container exits immediately after start. What do you inspect, in order?"
    )
    assert by_n[185].topic_id == "when-docker-is-overkill"
    assert by_n[193].topic_id == "tooling-and-docker-in-2026"
    assert by_n[193].title == (
        "What did Docker Engine 29 change: containerd image store default, cgroup v1 deprecation, and Content Trust leaving the CLI?"
    )
    assert by_n[201].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[209].topic_id == "debugging-containers-and-incident-response"
    assert by_n[216].topic_id == "debugging-containers-and-incident-response"
    assert by_n[216].title == (
        "If you could add only one missing piece to a Dockerfile that still runs as root on latest, what would it be and why?"
    )
    assert by_n[217].topic_id == "dockerfile-instruction-edges"
    assert by_n[217].title == (
        "Why does an ARG declared before FROM not survive into later stages unless you re-declare it?"
    )
    assert by_n[218].title == (
        "Why is COPY --chown cheaper than a later RUN chown of the same files?"
    )
    assert by_n[225].topic_id == "buildkit-bake-ssh-and-attestations"
    assert by_n[226].title == (
        "How do you clone a private Git repo during a build with an SSH mount without baking the key into a layer?"
    )
    assert by_n[233].topic_id == "networking-edges-and-the-container-network-model"
    assert by_n[234].title == (
        "When do you set network_mode to share another container's namespace so a sidecar sees 127.0.0.1 as the API?"
    )
    assert by_n[241].topic_id == "volume-permissions-selinux-and-mount-syntax"
    assert by_n[242].title == (
        "What do the SELinux bind-mount options z and Z do, and when does relabeling the host break login?"
    )
    assert by_n[249].topic_id == "net-sdk-container-publishing-and-globalization"
    assert by_n[249].title == (
        "What does dotnet publish with the PublishContainer target do that a handwritten Dockerfile used to do?"
    )
    assert by_n[257].topic_id == "daemon-logging-drivers-and-live-restore"
    assert by_n[259].title == (
        "What is live restore, and which containers survive a dockerd upgrade?"
    )
    assert by_n[265].topic_id == "image-lifecycle-save-load-commit-and-exit-codes"
    assert by_n[267].title == (
        "What do exit codes 1, 125, 126, 127, 137, and 143 each tell you?"
    )
    assert by_n[273].topic_id == "gpu-windows-isolation-and-compose-watch"
    assert by_n[273].title == (
        "How do GPU containers work with Docker, and why is the NVIDIA driver on the host not in the image?"
    )
    assert by_n[281].topic_id == "supply-chain-attestations-and-registry-operations"
    assert by_n[283].title == (
        "How do you promote an image from a dev repository to prod without rebuilding it?"
    )
    assert by_n[289].topic_id == "more-glassdoor-and-company-prompts"
    assert by_n[289].title == (
        "Capgemini asked you to write a Dockerfile from memory for a small web API. Which six instructions do you put on the board first?"
    )
    assert by_n[290].title == (
        "IBM asked how you would containerize a legacy .NET Framework app that still needs IIS. What is the Windows-container answer?"
    )
    assert by_n[297].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "If you could delete one cargo-cult Docker artifact from a repo that still runs as root on latest, what would you delete first and why?"
    )


def test_section16_counts_headings_and_topics():
    parsed = parse_docs(_docs("section16.md"), "section16")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION16_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s16-q001"
    assert by_n[1].topic_id == "unit-and-integration-testing-fundamentals"
    assert by_n[1].title == (
        "What is a unit test, and what problem does it claim to solve?"
    )
    assert by_n[6].title == (
        'Unosquare asked "What is unit testing?" and "How do unit tests work in C#?" How do you answer without reciting a glossary?'
    )
    assert by_n[9].topic_id == "the-testing-pyramid-and-test-types"
    assert by_n[14].title == (
        'EPAM asked "What is the testing pyramid?" How do you answer in two minutes then name what you would not put at the base?'
    )
    assert by_n[17].topic_id == "first-principles-aaa-and-test-design"
    assert by_n[25].topic_id == "xunit-versus-nunit-versus-mstest"
    assert by_n[30].title == (
        "Infosys asked you to compare xUnit and NUnit. What three differences do you name first?"
    )
    assert by_n[33].topic_id == "xunit-facts-theories-and-lifecycle"
    assert by_n[41].topic_id == "assertions-fluentassertions-and-verify"
    assert by_n[49].topic_id == "test-doubles-mocks-stubs-fakes-and-spies"
    assert by_n[54].title == (
        "Cognizant asked the difference between a mock and a stub. How do you answer in two sentences then give a C# example?"
    )
    assert by_n[57].topic_id == "moq-nsubstitute-and-fakeiteasy"
    assert by_n[64].title == (
        "Capgemini asked you to mock a repository with Moq. What Setup, ReturnsAsync, and Verify do you write for GetById then Save?"
    )
    assert by_n[65].topic_id == "tdd-bdd-atdd-and-london-versus-detroit"
    assert by_n[69].title == (
        "Thoughtworks asked how you practice TDD. How do you describe a cycle that designs the API rather than a cycle that inflates mocks?"
    )
    assert by_n[73].topic_id == "testing-asp-net-core-controllers-and-minimal-apis"
    assert by_n[79].title == (
        "Microsoft asked you to write a website menu while writing unit tests on the same work. How do you grow the tests with the feature?"
    )
    assert by_n[81].topic_id == "webapplicationfactory-and-the-http-pipeline"
    assert by_n[89].topic_id == "testing-authentication-authorization-and-httpcontext"
    assert by_n[97].topic_id == "database-integration-tests-testcontainers-and-respawn"
    assert by_n[105].topic_id == "testing-async-time-ioptions-and-ilogger"
    assert by_n[113].topic_id == "testing-httpclient-background-services-and-messaging"
    assert by_n[121].topic_id == "coverage-mutation-testing-and-test-quality"
    assert by_n[125].title == (
        "IBM asked whether code coverage means quality. How do you answer without dismissing coverage entirely?"
    )
    assert by_n[129].topic_id == "flaky-tests-parallelism-and-ci"
    assert by_n[132].title == (
        "ABB asked you to inherit a slow, unstable E2E pipeline that fails locally and in the cloud. How do you investigate, decide what to keep, and stop the next flake?"
    )
    assert by_n[137].topic_id == "testing-legacy-code-characterization-and-seams"
    assert by_n[144].title == (
        "UST asked you to write a sample test case because you listed MSTest on your resume. What Arrange, Act, and Assert do you write on the whiteboard?"
    )
    assert by_n[145].topic_id == "architecture-tests-contract-tests-and-snapshot-tests"
    assert by_n[153].topic_id == "glassdoor-company-prompts"
    assert by_n[153].title == (
        "EPAM asked the testing pyramid and how to build a good unit or integration test. Which example do you walk through first?"
    )
    assert by_n[157].title == (
        "Veterans United Home Loans live-coded a ShoppingCart with xUnit in red-green-refactor. Which tests do you write in which order?"
    )
    assert by_n[169].topic_id == "production-scenarios-and-follow-ups"
    assert by_n[169].title == (
        "A test passes locally and fails in CI. What do you inspect, in order?"
    )
    assert by_n[185].topic_id == "when-unit-tests-are-overkill"
    assert by_n[193].topic_id == "tooling-and-testing-in-2026"
    assert by_n[193].title == (
        "What did xUnit v3 change for test projects, assembly fixtures, and Microsoft.Testing.Platform?"
    )
    assert by_n[201].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[209].topic_id == "live-coding-katas-and-whiteboard-tests"
    assert by_n[216].topic_id == "live-coding-katas-and-whiteboard-tests"
    assert by_n[216].title == (
        "If you could add only one missing test to an API that still mocks the database and asserts a mock was called, what would you add and why?"
    )
    assert by_n[217].topic_id == "test-data-builders-autofixture-and-bogus"
    assert by_n[217].title == (
        "What is a Test Data Builder, and how does it differ from an Object Mother?"
    )
    assert by_n[219].title == (
        "Why did many 2026 teams move from AutoFixture to Bogus for test data?"
    )
    assert by_n[225].topic_id == "fakelogger-fluentvalidation-and-testable-adapters"
    assert by_n[225].title == (
        "What is FakeLogger in Microsoft.Extensions.Diagnostics.Testing, and why does it beat mocking ILogger.Log?"
    )
    assert by_n[233].topic_id == "webapplicationfactory-edges"
    assert by_n[235].title == (
        "How do you remove IHostedService registrations so WebApplicationFactory tests do not hang on a background consumer?"
    )
    assert by_n[241].topic_id == "sqlite-in-memory-versus-real-engines"
    assert by_n[242].title == (
        "Why are SQLite foreign keys off by default, and how does that hide a bug that SQL Server would catch?"
    )
    assert by_n[249].topic_id == "assertion-licenses-and-named-test-smells"
    assert by_n[249].title == (
        "What did FluentAssertions v8 change about licensing, and what is AwesomeAssertions?"
    )
    assert by_n[257].topic_id == "testing-validators-handlers-and-mediatr"
    assert by_n[257].title == (
        "How do you unit-test a FluentValidation validator with TestValidate and assert a property error?"
    )
    assert by_n[265].topic_id == "culture-timezones-cancellation-and-streaming"
    assert by_n[273].topic_id == "factory-hosted-services-signalr-and-grpc"
    assert by_n[273].title == (
        "A WebApplicationFactory test hangs because a hosted Kafka consumer starts. How do you disable hosted services for the test host?"
    )
    assert by_n[281].topic_id == "more-glassdoor-and-company-prompts"
    assert by_n[281].title == (
        "GlobalLogic asked senior .NET engineers to champion TDD, shift-left quality, and Pact. Which test do you write first on a new service?"
    )
    assert by_n[282].title == (
        "Wipro asked about testing methodologies and to write a test case. Which Arrange, Act, and Assert do you put on the board for a discount rule?"
    )
    assert by_n[289].topic_id == "more-production-drills-and-isolation-failures"
    assert by_n[289].title == (
        "SQLite tests are green and SQL Server rejects a 40-character varchar. What did the suite fail to prove?"
    )
    assert by_n[297].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "If you could delete one cargo-cult testing artifact from a suite that still mocks the database and asserts the mock was called, what would you delete first and why?"
    )


def test_section17_counts_headings_and_topics():
    parsed = parse_docs(_docs("section17.md"), "section17")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION17_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s17-q001"
    assert by_n[1].topic_id == "scenario-based-interview-fundamentals"
    assert by_n[1].title == (
        "What is a scenario-based interview question, and what does it test that a definition question does not?"
    )
    assert by_n[6].title == (
        'Amazon asked "Tell me about a production incident." How do you structure the answer so it is a diagnosis, not a war story?'
    )
    assert by_n[9].topic_id == "production-incident-command"
    assert by_n[14].title == (
        "Flipkart asked: staging works, production crashes under real traffic, you have thirty minutes. What do you rule out in order?"
    )
    assert by_n[17].topic_id == "latency-timeouts-and-slow-apis"
    assert by_n[23].title == (
        "Accenture asked how you would diagnose and optimize slow API response times. What is the first graph you open, and what is the first change you refuse to make without evidence?"
    )
    assert by_n[25].topic_id == "memory-leaks-and-growing-heaps"
    assert by_n[33].topic_id == "thread-pool-starvation-and-async-deadlocks"
    assert by_n[39].title == (
        "Infosys asked a real-time scenario: the API works for one user and collapses at 200 concurrent users. What do you measure first?"
    )
    assert by_n[41].topic_id == "httpclient-socket-exhaustion-and-outbound-calls"
    assert by_n[49].topic_id == "caching-stampedes-and-stale-reads"
    assert by_n[57].topic_id == "database-blocking-deadlocks-and-pools"
    assert by_n[65].topic_id == "ef-core-production-traps-as-scenarios"
    assert by_n[65].title == (
        "Your API returns 200 products but SQL Profiler shows 201 queries. What happened, and what do you change first: Include, a projection, or turning lazy loading off?"
    )
    assert by_n[73].topic_id == "concurrency-races-and-lost-updates"
    assert by_n[81].topic_id == "authentication-authorization-and-secrets-incidents"
    assert by_n[89].topic_id == "deployments-rollbacks-and-configuration-failures"
    assert by_n[97].topic_id == "traffic-spikes-load-shedding-and-backpressure"
    assert by_n[105].topic_id == "data-integrity-tenancy-and-payments"
    assert by_n[113].topic_id == "security-incidents-and-abuse"
    assert by_n[121].topic_id == "messaging-background-work-and-silent-failure"
    assert by_n[129].topic_id == "legacy-migration-and-strangler-scenarios"
    assert by_n[137].topic_id == "architecture-judgment-under-constraint"
    assert by_n[145].topic_id == "code-review-and-live-debugging"
    assert by_n[153].topic_id == "glassdoor-company-prompts"
    assert by_n[153].title == (
        "Amazon L6 asked for a recent production incident: how you ran it, and what number changed afterwards. Which incident do you pick and which three action items do you name?"
    )
    assert by_n[166].title == (
        "Flipkart asked: the backend works in staging and crashes in production under traffic. You have thirty minutes. Go. What is your first hypothesis and your first read-only check?"
    )
    assert by_n[169].topic_id == "production-scenarios-and-follow-ups"
    assert by_n[185].topic_id == "when-scenario-theatre-is-overkill"
    assert by_n[193].topic_id == "observability-tooling-and-diagnostics-in-2026"
    assert by_n[201].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[209].topic_id == "live-whiteboard-scenarios-and-closing"
    assert by_n[216].topic_id == "live-whiteboard-scenarios-and-closing"
    assert by_n[216].title == (
        "If you could delete one cargo-cult incident habit from a team that still restarts pods before reading the dashboard, what would you delete first and why?"
    )
    assert by_n[217].topic_id == "time-clocks-culture-and-certificates"
    assert by_n[217].title == (
        "Overnight bookings vanish for one hour every March. DateTime.Now was stored without a kind. What do you check first, and how do you stop DST from deleting rows again?"
    )
    assert by_n[219].title == (
        "The TLS certificate expired at midnight and every browser shows a warning. What do you bind, rotate, and monitor so the next expiry pages you thirty days out?"
    )
    assert by_n[225].topic_id == "kestrel-proxies-request-limits-and-cancellation"
    assert by_n[227].title == (
        "The client hung up, the API kept a report running for three minutes, and the thread pool suffered. How should CancellationToken flow from RequestAborted, and what work must you still not cancel?"
    )
    assert by_n[233].topic_id == "signalr-realtime-and-sticky-sessions"
    assert by_n[233].title == (
        "You scaled SignalR to three pods and broadcasts vanish for half the users. What backplane did you skip, and why are sticky sessions not enough?"
    )
    assert by_n[241].topic_id == "serialization-contracts-and-breaking-clients"
    assert by_n[249].topic_id == "ci-cd-artifacts-and-wrong-deploys"
    assert by_n[249].title == (
        "The pipeline is green and production is running last week's build. How do you prove which artifact shipped, and what git SHA do you require on the running process?"
    )
    assert by_n[257].topic_id == "cloud-cost-disk-and-resource-exhaustion"
    assert by_n[257].title == (
        "The Azure bill jumped from ten thousand to fifty thousand in a month. How do you find the spike by resource and date before you talk architecture?"
    )
    assert by_n[265].topic_id == "native-aot-trimming-linux-versus-windows"
    assert by_n[273].topic_id == "scheduler-locks-and-duplicate-work"
    assert by_n[273].title == (
        "Two replicas ran the 9 a.m. invoice job and customers got two emails. What lock, what leader, and what idempotent send do you add?"
    )
    assert by_n[281].topic_id == "more-glassdoor-and-company-prompts"
    assert by_n[281].title == (
        "Google-style: CPU is low, the database is fine, and latency spikes at random. What is your first suspect, and which counter do you open?"
    )
    assert by_n[284].title == (
        "Shopify webhook retries are 10x after you returned 500. How do you make the handler idempotent this afternoon, and what 2xx do you return for a duplicate?"
    )
    assert by_n[289].topic_id == "more-production-drills-and-isolation-failures"
    assert by_n[289].title == (
        "The search index is twelve minutes behind SQL and customers cannot find orders they just placed. What lag SLO, what rebuild, and what you tell support?"
    )
    assert by_n[297].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "If you could delete one cargo-cult scenario answer from a candidate who still says \"we would add Kubernetes\" to a slow query, what would you delete first and why?"
    )


def test_section18_counts_headings_and_topics():
    parsed = parse_docs(_docs("section18.md"), "section18")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION18_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s18-q001"
    assert by_n[1].topic_id == "git-fundamentals"
    assert by_n[1].title == (
        "What is Git, and how does a distributed version control system differ from a centralized one such as SVN?"
    )
    assert by_n[6].title == (
        "Infosys and TCS asked: what is Git, why is it used, and how is it different from GitHub?"
    )
    assert by_n[9].topic_id == "the-three-trees-and-file-lifecycle"
    assert by_n[17].topic_id == "commits-messages-and-history"
    assert by_n[25].topic_id == "branching-and-head"
    assert by_n[32].title == (
        "Grid Dynamics asked for your Git branching strategy. Which model do you name, and which long-lived branch do you refuse?"
    )
    assert by_n[33].topic_id == "merging-fast-forward-and-strategies"
    assert by_n[41].topic_id == "rebase-versus-merge"
    assert by_n[44].title == (
        "Whalar and Fullstack Labs asked you to describe git merge versus git rebase. What two sentences do you lead with?"
    )
    assert by_n[49].topic_id == "interactive-rebase-and-squash"
    assert by_n[57].topic_id == "cherry-pick-and-patching"
    assert by_n[65].topic_id == "conflicts-and-rerere"
    assert by_n[67].title == (
        "Worldline asked you to resolve Git conflicts. What do you open first: status, the file, or the merge tool?"
    )
    assert by_n[73].topic_id == "remotes-fetch-pull-and-push"
    assert by_n[81].topic_id == "reset-restore-revert-and-undo"
    assert by_n[89].topic_id == "reflog-recovery-and-detached-head"
    assert by_n[97].topic_id == "stash-worktrees-and-context-switching"
    assert by_n[105].topic_id == "git-internals-object-model-and-packfiles"
    assert by_n[113].topic_id == "branching-strategies-git-flow-and-trunk"
    assert by_n[121].topic_id == "pull-requests-reviews-and-protected-branches"
    assert by_n[129].topic_id == "hooks-attributes-ignore-and-lfs"
    assert by_n[137].topic_id == "submodules-subtrees-and-monorepo-scale"
    assert by_n[145].topic_id == "signing-security-and-history-rewriting-safety"
    assert by_n[153].topic_id == "glassdoor-company-prompts"
    assert by_n[153].title == (
        "Whalar asked you to describe the differences between git merge and git rebase. Which history do you draw first?"
    )
    assert by_n[157].title == (
        "GitLab asked you to review a merge request of about 200 lines. What comments do you write besides style?"
    )
    assert by_n[169].topic_id == "production-scenarios-and-follow-ups"
    assert by_n[169].title == (
        "You pulled and the merge conflicted on ten files. What do you do before you start editing markers?"
    )
    assert by_n[185].topic_id == "when-git-theatre-is-overkill"
    assert by_n[193].topic_id == "tooling-and-git-in-2026"
    assert by_n[193].title == (
        "What did git switch and git restore change, and why do 2026 interviews still accept checkout?"
    )
    assert by_n[201].topic_id == "anti-patterns-and-interview-discipline"
    assert by_n[209].topic_id == "live-whiteboard-git-and-closing"
    assert by_n[216].topic_id == "live-whiteboard-git-and-closing"
    assert by_n[216].title == (
        "If you could delete one cargo-cult Git habit from a team that still force-pushes main and commits node_modules, what would you delete first and why?"
    )
    assert by_n[217].topic_id == "bisect-and-finding-regressions"
    assert by_n[217].title == (
        "What is git bisect, and how does a binary search over history find the first bad commit in log n steps?"
    )
    assert by_n[219].title == (
        "How does git bisect run automate the search, and what do exit codes 0, 125, and 1 to 127 mean?"
    )
    assert by_n[221].title == (
        "What does git bisect start --first-parent do, and when do merge-heavy histories need it?"
    )
    assert by_n[225].topic_id == "history-search-blame-and-first-parent"
    assert by_n[225].title == (
        "What does git log --first-parent show on main after GitHub merge commits, and when is it the log you actually want?"
    )
    assert by_n[233].topic_id == "index-flags-skip-worktree-and-assume-unchanged"
    assert by_n[233].title == (
        "What is skip-worktree versus assume-unchanged, and which one is the right flag for a tracked local settings file you must edit?"
    )
    assert by_n[236].title == (
        "What is a case-only rename on Windows or macOS, and why does Linux CI then see a new file plus the old one?"
    )
    assert by_n[241].topic_id == "refspecs-config-and-credential-helpers"
    assert by_n[249].topic_id == "bundles-alternates-and-airgapped-transfer"
    assert by_n[249].title == (
        "What is git bundle, and when is a bundle file the right way to move commits across an air gap?"
    )
    assert by_n[257].topic_id == "notes-replace-grafts-and-plumbing"
    assert by_n[265].topic_id == "rebase-edges-abort-skip-and-preserve-merges"
    assert by_n[265].title == (
        "What is the difference between git rebase --abort, --quit, and --skip?"
    )
    assert by_n[273].topic_id == "windows-line-endings-case-and-azure-repos"
    assert by_n[273].title == (
        "A case-only rename of a C# file works on your laptop and duplicates the file in Linux CI. How do you fix the index?"
    )
    assert by_n[281].topic_id == "more-glassdoor-and-company-prompts"
    assert by_n[281].title == (
        "HCLTech asked you to find which commit broke production. Bisect, blame, or log -S, and which one do you start with?"
    )
    assert by_n[284].title == (
        "Flipkart-style: a hotfix must reach a live release branch in twenty minutes. Cherry-pick, merge main, or a new branch from the tag?"
    )
    assert by_n[289].topic_id == "more-production-drills-and-isolation-failures"
    assert by_n[289].title == (
        "CI on Ubuntu fails because untracked working tree files would be overwritten after a case-only rename. What do you fix in Git, not in the job YAML?"
    )
    assert by_n[297].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].topic_id == "more-production-drills-and-anti-patterns"
    assert by_n[304].title == (
        "If you could delete one cargo-cult Git habit from a team that still uses assume-unchanged for secrets and never bisects a regression, what would you delete first and why?"
    )


def test_section20_counts_headings_and_topics():
    parsed = parse_docs(_docs("section20.md"), "section20")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION20_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s20-q001"
    assert by_n[1].topic_id == "react-fundamentals"
    assert by_n[1].title == (
        "What is React, and what problem does it solve compared with direct DOM manipulation?"
    )
    assert by_n[8].title == (
        "What did React 18's createRoot and concurrent rendering change, and what did React 19 add on top?"
    )
    assert by_n[9].topic_id == "jsx-elements-and-the-rendering-model"
    assert by_n[49].topic_id == "hooks-fundamentals"
    assert by_n[121].topic_id == "react-19-actions-and-the-compiler"
    assert by_n[129].topic_id == "server-components-and-the-client-boundary"
    assert by_n[225].topic_id == "react-with-asp-net-core"
    assert by_n[225].title == (
        "How do you host a React SPA with an ASP.NET Core API, and when do you use MapFallbackToFile?"
    )
    assert by_n[235].topic_id == "authentication-with-net-apis"
    assert by_n[245].topic_id == "signalr-real-time-and-file-uploads"
    assert by_n[285].topic_id == "live-coding-and-debugging-scenarios"
    assert by_n[304].topic_id == "anti-patterns-migration-and-senior-judgment"
    assert by_n[304].title == (
        "What questions would you ask as the candidate in a senior React plus .NET fullstack interview?"
    )


def test_section21_counts_headings_and_topics():
    parsed = parse_docs(_docs("section21.md"), "section21")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION21_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s21-q001"
    assert by_n[1].topic_id == "azure-fundamentals-and-the-resource-model"
    assert by_n[1].title == (
        "What is Microsoft Azure, and what problem does it solve for a .NET team that used to run IIS and SQL Server on-premises?"
    )
    assert by_n[9].topic_id == "compute-choices-for-net-workloads"
    assert by_n[17].topic_id == "azure-app-service-in-depth"
    assert by_n[25].topic_id == "azure-functions-and-the-isolated-worker"
    assert by_n[28].title == (
        "What is the isolated worker model, and what happens to .NET in-process function apps on November 10, 2026?"
    )
    assert by_n[65].topic_id == "managed-identity-and-defaultazurecredential"
    assert by_n[129].topic_id == "azure-service-bus"
    assert by_n[241].topic_id == "glassdoor-company-prompts"
    assert by_n[241].title == (
        "Capgemini Senior .NET plus Azure: what is whitelisting, and what can be whitelisted in Azure?"
    )
    assert by_n[257].topic_id == "live-coding-and-sdk-drills"
    assert by_n[277].title == (
        "What is .NET Aspire, and how does it help a team run Redis, Service Bus, and App Insights locally and provision the Azure equivalents?"
    )
    assert by_n[304].topic_id == "anti-patterns-migration-and-senior-judgment"
    assert by_n[304].title == (
        "What questions would you ask as the candidate in a senior Azure plus .NET fullstack interview?"
    )


def test_section22_counts_headings_and_topics():
    parsed = parse_docs(_docs("section22.md"), "section22")
    assert parsed.warnings == []
    assert len(parsed.topics) == 36
    assert len(parsed.questions) == 304
    assert [t[0] for t in parsed.topics] == SECTION22_SLUGS
    by_n = {q.number: q for q in parsed.questions}
    assert by_n[1].id == "s22-q001"
    assert by_n[1].topic_id == "rest-http-and-resource-design"
    assert by_n[1].title == (
        "What is REST, and how is a REST API different from any HTTP Web API you can generate from an ASP.NET Core template?"
    )
    assert by_n[9].topic_id == "asp-net-core-hosting-and-kestrel"
    assert by_n[17].topic_id == "middleware-pipeline-and-order"
    assert by_n[25].topic_id == "controllers-versus-minimal-apis"
    assert by_n[30].title == (
        "What did .NET 10 add for Minimal API validation, and how does AddValidation change the old custom-filter answer?"
    )
    assert by_n[89].topic_id == "dependency-injection-lifetimes-and-captive-dependencies"
    assert by_n[137].topic_id == "error-handling-iexceptionhandler-and-diagnostics"
    assert by_n[241].topic_id == "glassdoor-company-prompts"
    assert by_n[241].title == (
        "Capgemini Senior .NET: what is dependency injection, and how does it show up in a Web API Program.cs?"
    )
    assert by_n[257].topic_id == "live-coding-and-debugging-drills"
    assert by_n[269].topic_id == "net-10-and-11-changes-and-staying-current"
    assert by_n[273].title == (
        "Why is Microsoft.AspNetCore.OpenApi the built-in document generator from .NET 9, and why is Swashbuckle a stale default in a 2026 interview?"
    )
    assert by_n[304].topic_id == "anti-patterns-migration-and-senior-judgment"
    assert by_n[304].title == (
        "What questions would you ask as the candidate in a senior .NET Web API plus fullstack interview?"
    )
