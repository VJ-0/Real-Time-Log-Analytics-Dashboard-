# Setup Guide

## Quick Start (5 minutes)

### Using Docker Compose (Recommended)

```bash
# 1. Navigate to project directory
cd Real-Time-Log-Analytics-Dashboard

# 2. Build and start everything
docker compose up --build

# 3. Open browser
# Dashboard: http://localhost:8501
# Sample services: Logging to containers

# 4. Stop services
docker compose down
```

Done! The dashboard will automatically start collecting logs from all sample services.

## Local Development Setup

### Prerequisites

```bash
# Check Python version
python --version
# Output should be: Python 3.12.x or higher

# Check Docker
docker --version
docker compose --version
```

### Step 1: Clone or Navigate to Project

```bash
cd Real-Time-Log-Analytics-Dashboard
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Start Services (Optional - for testing)

In separate terminal windows:

```bash
# Terminal 1: API Gateway
python services/api_gateway.py

# Terminal 2: Auth Service
python services/auth_service.py

# Terminal 3: Payment Service
python services/payment_service.py

# Terminal 4: Database Service
python services/database_service.py

# Terminal 5: Notification Service
python services/notification_service.py
```

### Step 5: Start Dashboard

```bash
streamlit run src/dashboard/app.py
```

This will open the dashboard at `http://localhost:8501`

## Configuration

### Edit Configuration File

```bash
# Edit config/default_config.yaml
```

Key settings:

```yaml
dashboard:
  port: 8501                    # Streamlit port
  refresh_interval: 2.0         # Seconds between refreshes

collectors:
  docker:
    enabled: true               # Collect from Docker
    containers: []              # All or specific names
  files:
    enabled: true               # Collect from files
    paths:                       # Paths to monitor
      - "logs/"

alerts:
  error_rate_threshold: 0.05    # 5% alert threshold
  response_time_threshold: 5000 # 5000ms alert threshold
```

## Running Tests

```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_parsers.py -v

# With coverage
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html  # View results
```

## Docker Quick Reference

```bash
# Build images
docker compose build

# Start services
docker compose up

# Start in background
docker compose up -d

# Stop services
docker compose down

# View logs
docker compose logs -f

# View specific service logs
docker compose logs -f api-gateway

# Stop specific service
docker compose stop api-gateway

# Restart specific service
docker compose restart api-gateway

# Remove all containers and volumes
docker compose down -v
```

## Troubleshooting

### "Port 8501 already in use"

```bash
# Option 1: Kill process using port
# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8501
kill -9 <PID>

# Option 2: Change port in config
# Edit config/default_config.yaml
dashboard:
  port: 8502  # Use different port
```

### "Docker daemon not running"

```bash
# Start Docker
# Windows: Open Docker Desktop
# macOS: brew services start docker
# Linux: sudo systemctl start docker
```

### "ModuleNotFoundError" when running locally

```bash
# Ensure virtual environment is activated
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Services not logging

```bash
# Verify services are running
docker compose ps

# Check service logs
docker compose logs api-gateway

# Restart services
docker compose restart

# Verify file permissions
ls -la logs/
```

### Dashboard shows "No logs to display"

1. Wait 10-20 seconds for logs to be collected
2. Check that services are running: `docker compose ps`
3. Verify refresh interval: Dashboard Settings (sidebar)
4. Check application logs: `tail -f logs/dashboard.log`

## Performance Tuning

### Reduce Memory Usage

```yaml
# config/default_config.yaml
# Reduce retention period
# In code: LogProcessor(retention_minutes=30)

# Reduce max entries
# In code: LogProcessor(max_entries=5000)
```

### Improve Dashboard Response Time

```yaml
# Increase refresh interval
dashboard:
  refresh_interval: 5.0  # Slower updates, less CPU
```

### Handle Large Log Volumes

```bash
# Increase memory allocation for Docker
# Docker Desktop Settings → Resources → Memory: 4GB+

# Or use file-based collection with archival
collectors:
  files:
    paths:
      - "/var/log/app/"  # Use faster disk location
```

## Environment Variables

```bash
# Optional: Set custom config file
export LOG_ANALYTICS_CONFIG=/path/to/config.yaml

# Optional: Set logging level
export LOG_LEVEL=DEBUG
```

## First-Time Usage Walkthrough

1. **Start Dashboard** - See "System Overview" page
2. **Monitor Metrics** - Watch metrics update in real-time
3. **View Analytics** - Click "Analytics" tab for detailed metrics
4. **Check Security** - Review detected threats
5. **Browse Logs** - Use "Logs" tab to filter and search
6. **Review Alerts** - Check "Alerts" tab for system health
7. **Export Data** - Use "Export" tab to download logs

## Next Steps

- Customize configuration for your needs
- Add your own log sources (collectors)
- Configure alert thresholds
- Set up external integrations
- Deploy to production (see Production Deployment in README.md)

## Getting Help

### Check Logs

```bash
# Dashboard logs
tail -f logs/dashboard.log

# Docker logs
docker compose logs -f

# Specific service
docker compose logs -f database-service
```

### Common Issues

| Issue | Solution |
|-------|----------|
| No logs showing | Wait 10-20s, verify services running with `docker compose ps` |
| High CPU/Memory | Reduce refresh_interval, max_entries, or retention_minutes |
| Docker build fails | Run `docker compose build --no-cache` |
| Python import errors | Ensure venv activated, run `pip install -r requirements.txt` |

## Production Deployment

See main README.md for cloud deployment instructions:
- AWS
- GCP
- Azure
- Kubernetes

---

Need help? Check the README.md or troubleshooting section above.
