# System Architecture

## Overview

The Enterprise Forensic System is built with a modular, scalable architecture designed for autonomous operation and production deployment.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    External Data Sources                    │
├─────────────┬──────────────┬──────────────┬────────────────┤
│   USPTO     │ Chainalysis  │ OpenCorporates│ SEC EDGAR    │
│   Patents   │  Blockchain  │   Corporate   │  Filings     │
└──────┬──────┴──────┬───────┴──────┬────────┴───────┬───────┘
       │             │              │                │
       │             │              │                │
       ▼             ▼              ▼                ▼
┌─────────────────────────────────────────────────────────────┐
│              API Client Layer (with Retry Logic)            │
├─────────────────────────────────────────────────────────────┤
│  • BaseAPIClient (common functionality)                     │
│  • USPTOClient, ChainalysisClient, etc.                    │
│  • Automatic retries, rate limiting, error handling        │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Task Management Layer                       │
├─────────────────────────────────────────────────────────────┤
│  • AutonomousTaskManager                                    │
│  • Task generation, scheduling, execution                   │
│  • Dependency resolution, priority handling                 │
│  • Self-learning and adaptation                            │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Analysis Engine                           │
├─────────────────────────────────────────────────────────────┤
│  • OmniDimensionalGraphAnalyzer                            │
│  • Pattern Detection                                        │
│  • Anomaly Detection                                        │
│  • Temporal Analysis                                        │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  Data Persistence Layer                     │
├─────────────────────────────────────────────────────────────┤
│  • PostgreSQL (structured data, analysis results)           │
│  • Redis (caching, session state)                          │
│  • File System (raw data, reports)                         │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Monitoring & Observability Layer               │
├─────────────────────────────────────────────────────────────┤
│  • Prometheus (metrics collection)                          │
│  • Grafana (visualization)                                  │
│  • Structured Logging (JSON logs)                          │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Configuration Management

**Location**: `src/forensic_system/config.py`

**Purpose**: Centralized, secure configuration management

**Key Features**:
- Environment variable support
- YAML configuration files
- No hardcoded credentials
- Type-safe configuration objects
- Validation on load

**Configuration Hierarchy**:
1. Environment variables (highest priority)
2. .env file
3. config.yaml (non-sensitive settings)
4. Defaults in code

### 2. API Client Layer

**Location**: `src/forensic_system/api_clients/`

**Base Client** (`base_client.py`):
- HTTP client wrapper around aiohttp
- Automatic retry with exponential backoff
- Rate limit handling
- Error classification and recovery
- Metrics collection
- Request/response logging

**Specialized Clients**:
- `uspto_client.py`: Patent and trademark searches
- `blockchain_client.py`: Blockchain analysis (Chainalysis, explorers)
- Additional clients can be easily added by extending BaseAPIClient

**Error Handling**:
```python
try:
    response = await client.get("/endpoint")
except RateLimitError:
    # Automatic retry with backoff
except AuthenticationError:
    # Log and fail fast
except APIError as e:
    # Retry if appropriate
```

### 3. Task Management System

**Location**: `src/forensic_system/task_management/task_manager.py`

**AutonomousTaskManager**:
- Generates initial investigation tasks
- Creates follow-up tasks based on findings
- Manages task dependencies
- Schedules execution by priority
- Tracks completion and failures

**Task Lifecycle**:
```
PENDING → RUNNING → COMPLETED/FAILED
    ↑                    ↓
    └─── (retry) ────────┘
```

**Task Categories**:
- `code_consolidation`: Codebase cleanup
- `api_validation`: Test API connections
- `data_mining`: Extract data from sources
- `patent_search`: USPTO patent queries
- `blockchain_analysis`: Crypto forensics
- `graph_construction`: Build entity graphs
- `pattern_detection`: Find anomalies
- `evidence_generation`: Create insights

### 4. Analysis Engine

**Location**: `src/forensic_system/analyzers/`

**Graph Analyzer** (`graph_analyzer.py`):

Multiple graph types for different perspectives:

1. **Knowledge Graph** (undirected)
   - Semantic relationships
   - "knows", "owns", "controls"
   - Community detection

2. **Wallet Graph** (undirected)
   - Financial entity connections
   - Wallet clustering
   - Ownership analysis

3. **Transaction Graph** (directed)
   - Temporal financial flows
   - Money trail tracking
   - Fund source/destination

4. **Hypergraph** (directed, multi-edge)
   - Complex multi-party relationships
   - Repeated interactions
   - Pattern mining

**Analysis Algorithms**:
- PageRank / Centrality Analysis
- Community Detection (Louvain)
- Shortest Path Finding
- Anomaly Detection (statistical)
- Tetrahedral Decomposition (data coverage)

### 5. Data Flow

```
External API → API Client → Task Handler → Analyzer → Graph → Insights
                    ↓            ↓           ↓         ↓        ↓
                 Metrics     Results      Entities  Database  Reports
```

**Data Transformations**:

1. **Raw Data** (from APIs):
   - Patents, trademarks, transactions
   - Corporate records, filings

2. **Entities** (extracted):
   - People, companies, wallets
   - Patents, trademarks, addresses

3. **Relationships** (identified):
   - Ownership, transactions, associations
   - Temporal connections

4. **Graphs** (constructed):
   - Nodes = entities
   - Edges = relationships
   - Attributes = metadata

5. **Insights** (generated):
   - Patterns, anomalies
   - Evidence summaries
   - Legal implications

### 6. Monitoring Architecture

**Metrics Collection**:
```python
# Task execution
metrics.record_task_execution(
    task_type="patent_search",
    status="completed",
    duration=2.5
)

# API calls
metrics.record_api_request(
    api_name="uspto",
    status="success",
    response_time=0.8
)

# Graph stats
metrics.update_graph_stats(
    graph_type="knowledge",
    nodes=1000,
    edges=5000
)
```

**Prometheus Metrics**:
- `forensic_tasks_total{task_type, status}` - Counter
- `forensic_api_requests_total{api_name, status}` - Counter
- `forensic_task_duration_seconds{task_type}` - Histogram
- `forensic_active_tasks` - Gauge
- `forensic_graph_nodes{graph_type}` - Gauge

**Grafana Dashboards**:
- Task execution rates and durations
- API performance and error rates
- Graph growth over time
- System resource usage

### 7. Logging Architecture

**Structured Logging**:
```json
{
  "timestamp": "2025-10-23T12:00:00.000Z",
  "level": "INFO",
  "module": "task_manager",
  "function": "execute_task",
  "message": "Executing task",
  "task_id": "abc-123",
  "category": "patent_search"
}
```

**Log Levels**:
- `DEBUG`: Detailed debugging info
- `INFO`: Normal operations
- `WARNING`: Potential issues
- `ERROR`: Operation failures
- `CRITICAL`: System failures

**Log Destinations**:
- Console (formatted for human reading)
- File (JSON formatted, rotated)
- Future: Elasticsearch, CloudWatch, etc.

## Scalability Considerations

### Horizontal Scaling

The system is designed for horizontal scaling:

1. **Stateless Workers**: Multiple forensic-system containers can run in parallel
2. **Shared State**: PostgreSQL and Redis provide shared state
3. **Task Distribution**: Tasks can be distributed via message queue (future)

### Vertical Scaling

Current limits (configurable):
- `MAX_CONCURRENT_TASKS`: Concurrent task execution
- `GRAPH_MAX_NODES`: Maximum graph size
- `MAX_ANALYSIS_CYCLES`: Cycle limit

### Performance Optimization

1. **Connection Pooling**: Database and Redis connections pooled
2. **Async I/O**: All I/O operations are asynchronous
3. **Caching**: Redis caching for expensive queries
4. **Batch Processing**: Process data in batches when possible

## Security Architecture

### Defense in Depth

1. **Secrets Management**:
   - No hardcoded credentials
   - Environment variables only
   - Support for external secret managers (future)

2. **Network Security**:
   - Internal network for Docker services
   - Minimal external exposure
   - HTTPS for all API calls

3. **Data Security**:
   - Encryption at rest (configurable)
   - Encryption in transit (HTTPS/TLS)
   - Audit logging of all operations

4. **Access Control**:
   - Container runs as non-root user
   - Database credentials isolated
   - API keys scoped appropriately

## Deployment Patterns

### Development
```bash
python -m forensic_system.main
```

### Production (Docker Compose)
```bash
docker-compose up -d
```

### Production (Kubernetes) - Future
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: forensic-system
spec:
  replicas: 3
  # ... configuration
```

## Extension Points

### Adding New API Clients

1. Extend `BaseAPIClient`
2. Implement `validate_credentials()`
3. Add client-specific methods
4. Register in configuration

### Adding New Task Types

1. Create task handler function
2. Register with task manager
3. Add to initial or follow-up task generation

### Adding New Analyzers

1. Create analyzer class in `analyzers/`
2. Implement analysis methods
3. Integrate with task handlers

### Adding New Graph Types

1. Add graph to `OmniDimensionalGraphAnalyzer`
2. Implement specific analysis methods
3. Update metrics collection

## Future Enhancements

1. **Machine Learning Integration**:
   - Pattern recognition
   - Anomaly detection improvements
   - Predictive analysis

2. **Real-Time Streaming**:
   - Kafka integration
   - Real-time blockchain monitoring
   - Live data feeds

3. **Distributed Processing**:
   - Spark for large-scale graph analysis
   - Celery for task distribution
   - Kubernetes for orchestration

4. **Advanced Visualizations**:
   - Interactive graph explorer
   - Timeline visualizations
   - Network diagrams

5. **API Layer**:
   - REST API for external access
   - WebSocket for real-time updates
   - GraphQL for flexible queries
