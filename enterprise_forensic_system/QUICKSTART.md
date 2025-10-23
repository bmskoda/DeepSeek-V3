# Quick Start Guide

Get the Enterprise Forensic System running in 5 minutes.

## Prerequisites

- Docker and Docker Compose installed
- API keys for data sources (USPTO, Chainalysis, etc.)

## Step 1: Clone and Configure

```bash
# Navigate to the system directory
cd enterprise_forensic_system

# Copy environment template
cp .env.example .env
```

## Step 2: Add Your API Keys

Edit `.env` file and add your actual API keys:

```bash
# Required API Keys
USPTO_API_KEY=your_actual_uspto_key_here
CHAINALYSIS_API_KEY=your_actual_chainalysis_key_here

# Optional but recommended
OPENCORPORATES_API_KEY=your_key_here
BLOCKCHAIN_API_KEY=your_key_here
ETHERSCAN_API_KEY=your_key_here
```

**Important**: Never commit the `.env` file to version control!

## Step 3: Start the System

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f forensic-system
```

## Step 4: Monitor Progress

The system will start running autonomous analysis cycles. Monitor through:

### Logs
```bash
# Follow logs in real-time
docker-compose logs -f forensic-system

# Or check log files
tail -f logs/forensic_system.log
```

### Metrics Dashboard
- Open browser to http://localhost:3000
- Login: admin / admin (change this!)
- View real-time metrics and graphs

### Prometheus
- Open browser to http://localhost:9091
- Query metrics directly

## Step 5: Check Results

Results are saved to `data/results/`:

```bash
# List all cycle results
ls -lh data/results/

# View latest cycle
cat data/results/cycle_*.json | jq .

# View final report (when analysis completes)
cat data/results/final_report.json | jq .
```

## Understanding the Output

Each cycle produces a JSON file with:

```json
{
  "cycle": 0,
  "timestamp": "2025-10-23T12:00:00Z",
  "results": {
    "tasks_executed": 10,
    "tasks_completed": 10,
    "tasks_failed": 0
  },
  "task_statistics": {
    "total_tasks": 10,
    "completed": 10,
    "completion_rate": 1.0
  },
  "graph_statistics": {
    "entities": 150,
    "relationships": 300
  },
  "insights": [
    {
      "type": "entity_network",
      "title": "Complex Entity Relationship Network Identified",
      "confidence": 0.95,
      "legal_implications": ["RICO", "Conspiracy"]
    }
  ]
}
```

## Common Tasks

### Stop the System
```bash
docker-compose down
```

### Restart After Configuration Change
```bash
docker-compose restart forensic-system
```

### View Database
```bash
docker-compose exec postgres psql -U forensic -d forensic_system
```

### Clear All Data and Start Fresh
```bash
docker-compose down -v
rm -rf data/results/*
docker-compose up -d
```

## Troubleshooting

### "API key not found" Error

**Problem**: System can't find API credentials

**Solution**:
```bash
# Check .env file exists
ls -la .env

# Check keys are set
grep API_KEY .env

# Restart container to pick up changes
docker-compose restart forensic-system
```

### "Database connection failed" Error

**Problem**: PostgreSQL not ready

**Solution**:
```bash
# Check postgres is running
docker-compose ps postgres

# Restart postgres
docker-compose restart postgres

# Wait a few seconds, then restart main system
docker-compose restart forensic-system
```

### High Memory Usage

**Problem**: System using too much memory

**Solution**: Edit `.env` and reduce concurrent tasks:
```bash
MAX_CONCURRENT_TASKS=5
GRAPH_MAX_NODES=100000
```

Then restart:
```bash
docker-compose restart forensic-system
```

## Next Steps

1. **Review Configuration**: Edit `config/config.yaml` to customize entity lists and analysis parameters

2. **Add Data Sources**: Place additional data files in `data/raw/` for analysis

3. **Monitor Insights**: Check `data/results/` regularly for new findings

4. **Export Results**: Results are in JSON format and can be imported into other tools

## Getting Help

- Check logs: `docker-compose logs forensic-system`
- Review README.md for detailed documentation
- Check configuration: `config/config.yaml`
- View metrics: http://localhost:9091

## Security Reminder

⚠️ **Important Security Notes**:

- Never commit `.env` file
- Rotate API keys regularly
- Keep results confidential
- Use strong passwords for Grafana
- Review audit logs regularly

---

**System Status**: Monitor at http://localhost:9091/metrics

**Dashboard**: http://localhost:3000 (admin/admin)
