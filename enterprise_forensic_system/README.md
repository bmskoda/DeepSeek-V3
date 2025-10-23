# Enterprise Forensic Investigation System

Advanced autonomous forensic analysis platform for intellectual property theft and financial fraud investigation.

## Overview

The Enterprise Forensic System is a comprehensive, production-ready platform that:

- **Autonomously** executes continuous analysis cycles
- **Integrates** with real-world government and primary source data APIs
- **Analyzes** complex entity relationships using advanced graph algorithms
- **Detects** fraud patterns and anomalies across multiple domains
- **Generates** actionable insights and evidence for prosecution

## Features

### 🔍 Multi-Source Data Integration

- **USPTO API**: Patent and trademark search and analysis
- **Chainalysis API**: Blockchain forensics and transaction tracing
- **OpenCorporates**: Corporate entity research
- **SEC EDGAR**: Corporate filings analysis
- **Local Data Mining**: ZIP files, JSON, CSV, and other formats

### 📊 Advanced Analytics

- **Omni-Dimensional Graph Analysis**: Multiple graph types (knowledge, wallet, transaction, hypergraph)
- **Tetrahedral Decomposition**: Advanced mathematical optimization for data coverage
- **Community Detection**: Identify clusters and networks
- **Centrality Analysis**: Find key players and influencers
- **Anomaly Detection**: Detect suspicious patterns and outliers
- **Temporal Analysis**: Track changes over time (1985-present)

### 🤖 Autonomous Operation

- **Self-Generating Tasks**: Automatically creates follow-up investigations
- **Dependency Management**: Ensures tasks execute in proper order
- **Priority-Based Scheduling**: Critical tasks execute first
- **Continuous Learning**: Adapts based on findings

### 🔒 Enterprise Security

- **No Hardcoded Credentials**: All secrets in environment variables
- **Encryption Support**: AES-256-GCM for sensitive data
- **Audit Logging**: Complete trail of all operations
- **Access Control**: Role-based permissions (when configured)

### 📈 Monitoring & Observability

- **Prometheus Metrics**: Comprehensive system metrics
- **Grafana Dashboards**: Visual monitoring
- **Structured Logging**: JSON-formatted logs with context
- **Error Tracking**: Detailed error reporting and recovery

## Installation

### Prerequisites

- Python 3.10 or higher
- Docker and Docker Compose (for containerized deployment)
- PostgreSQL 13+ (if not using Docker)
- Redis 6+ (if not using Docker)

### Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone https://github.com/bmskoda/enterprise-forensic-system.git
   cd enterprise-forensic-system
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   nano .env
   ```

3. **Start the system**
   ```bash
   docker-compose up -d
   ```

4. **View logs**
   ```bash
   docker-compose logs -f forensic-system
   ```

### Manual Installation

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run the system**
   ```bash
   python -m forensic_system.main
   ```

## Configuration

### Environment Variables

Key configuration variables in `.env`:

```bash
# API Credentials
USPTO_API_KEY=your_uspto_api_key
CHAINALYSIS_API_KEY=your_chainalysis_api_key

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/forensic_system

# Analysis Parameters
MAX_ANALYSIS_CYCLES=1000
MAX_CONCURRENT_TASKS=10

# Monitoring
ENABLE_METRICS=true
PROMETHEUS_PORT=9090
```

See `.env.example` for complete configuration options.

### Configuration File

Edit `config/config.yaml` for non-sensitive configuration:

- Investigation parameters
- Entity lists
- Analysis modules
- Graph settings
- Output formats

## Usage

### Running Analysis

```bash
# Using Docker
docker-compose up

# Using Python directly
python -m forensic_system.main
```

### Viewing Results

Analysis results are saved to `data/results/`:

- `cycle_NNNN_TIMESTAMP.json`: Individual cycle results
- `final_report.json`: Complete investigation summary

### Monitoring

Access monitoring interfaces:

- **Prometheus**: http://localhost:9091
- **Grafana**: http://localhost:3000 (default: admin/admin)

### API Client Examples

```python
from forensic_system.api_clients.uspto_client import USPTOClient
from forensic_system.config import get_config

# Load configuration
config = get_config()

# Create USPTO client
async with USPTOClient(config.apis["uspto"]) as client:
    # Search patents
    patents = await client.search_patents_by_inventor(
        inventor_name="John Smith",
        start_date="2020-01-01",
        end_date="2024-12-31"
    )
```

## Architecture

```
enterprise_forensic_system/
├── src/forensic_system/
│   ├── main.py                    # Main application entry point
│   ├── config.py                  # Configuration management
│   ├── api_clients/               # API client implementations
│   │   ├── base_client.py         # Base HTTP client with retry logic
│   │   ├── uspto_client.py        # USPTO API integration
│   │   ├── blockchain_client.py   # Blockchain analysis clients
│   │   └── ...
│   ├── task_management/           # Autonomous task system
│   │   └── task_manager.py
│   ├── analyzers/                 # Analysis modules
│   │   ├── graph_analyzer.py      # Graph analytics
│   │   └── ...
│   ├── data_miners/               # Data mining modules
│   └── utils/                     # Utilities
│       ├── logging_config.py      # Logging setup
│       └── metrics.py             # Metrics collection
├── config/                        # Configuration files
│   └── config.yaml
├── data/                          # Data storage
│   ├── raw/                       # Raw data inputs
│   ├── processed/                 # Processed data
│   └── results/                   # Analysis results
├── logs/                          # Log files
├── tests/                         # Test suite
├── Dockerfile                     # Container definition
├── docker-compose.yml             # Multi-container setup
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Development

### Running Tests

```bash
pytest tests/ -v --cov=forensic_system
```

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint
flake8 src/ tests/

# Type checking
mypy src/
```

### Adding New API Clients

1. Extend `BaseAPIClient` in `src/forensic_system/api_clients/`
2. Implement `validate_credentials()` method
3. Add API-specific methods
4. Register in configuration
5. Add tests

## Security

### Best Practices

- **Never** commit `.env` file or API keys
- **Always** use environment variables for secrets
- **Rotate** API keys regularly (configure in `.env`)
- **Enable** encryption for sensitive data
- **Review** audit logs regularly

### Credential Management

API credentials should be stored in `.env` file:

```bash
# Example - DO NOT use these values
USPTO_API_KEY=your_actual_key_here
CHAINALYSIS_API_KEY=your_actual_key_here
```

The system will validate credentials on startup and report any issues.

## Monitoring

### Metrics

The system exposes Prometheus metrics:

- Task execution counts and durations
- API request counts and response times
- Graph statistics (nodes, edges, density)
- Error rates by type and component
- Data processing volumes

### Alerts

Configure alerts in `config/prometheus.yml`:

- Task failure rate > threshold
- API error rate > threshold
- Analysis anomalies detected

## Troubleshooting

### Common Issues

**API Authentication Failures**
```bash
# Check API keys are set
echo $USPTO_API_KEY

# Verify in .env file
cat .env | grep API_KEY
```

**Database Connection Issues**
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Test connection
psql -h localhost -U forensic -d forensic_system
```

**Memory Issues**
```bash
# Reduce concurrent tasks
export MAX_CONCURRENT_TASKS=5

# Limit graph size
export GRAPH_MAX_NODES=100000
```

## Support

For issues, questions, or contributions:

- **GitHub Issues**: https://github.com/bmskoda/enterprise-forensic-system/issues
- **Documentation**: https://docs.forensic-system.example.com
- **Email**: bmskoda@example.com

## License

Proprietary - All Rights Reserved

Copyright (c) 2025 Brent Michael Škoda

## Acknowledgments

This system is designed for legitimate forensic investigation purposes by authorized parties only. Misuse for unauthorized surveillance or harassment is prohibited.

---

**Version**: 2.0.0
**Last Updated**: 2025-10-23
