# Real-Time Log Analytics Dashboard

## Overview

The Real-Time Log Analytics Dashboard is a Python-based application for collecting, parsing, and analyzing logs from Docker containers and local log files. It provides a real-time dashboard for monitoring system health, tracking performance metrics, and identifying common security threats.

I built this project to better understand how log monitoring and observability systems work. Instead of relying on a complete ELK stack, I wanted to implement the core components myself, including log collection, parsing, analytics, alerting, and visualization.

---

## Features

* Collect logs from Docker containers and local log files
* Automatically detect and parse multiple log formats
* Monitor logs in real time
* Visualize system metrics using interactive dashboards
* Detect common security threats such as SQL injection and brute-force attempts
* Generate alerts when configurable thresholds are exceeded
* Export filtered logs as CSV or JSON

---

## Technologies Used

* Python
* Streamlit
* Docker & Docker Compose
* Pandas
* Plotly
* Regular Expressions (Regex)
* Watchdog
* Pytest

---

## Supported Log Sources

The application can monitor:

* Docker containers
* Local log files
* Continuously updated log files

Docker support allows multiple services to generate logs simultaneously, making it easier to simulate a microservices environment.

---

## Supported Log Formats

The parser automatically detects and processes multiple log formats, including:

* JSON logs
* Apache access logs
* Nginx logs
* Generic text logs

Each log entry is converted into a structured object containing fields such as:

* Timestamp
* Service name
* Log level
* IP address
* Endpoint
* Response time
* User ID
* Error message

---

## Dashboard

The dashboard consists of six sections:

### Overview

Provides a quick summary of the system:

* Total logs processed
* Error rate
* Average response time
* Active services
* Current alerts

### Analytics

Displays system metrics including:

* Error trends
* Request volume
* Response time distribution
* P95 and P99 latency
* Service activity
* Endpoint usage

### Security

Shows detected threats such as:

* SQL injection attempts
* Cross-site scripting (XSS)
* Directory traversal
* Command injection
* Brute-force login attempts
* Suspicious IP activity

### Logs

Allows users to:

* View raw logs
* Search by keyword
* Filter by service
* Filter by severity
* Filter by date and time

### Alerts

Displays active alerts triggered by configurable thresholds such as:

* High error rate
* High response time
* Service failures
* Security events

### Export

Export filtered log data as:

* CSV
* JSON

---

## Project Architecture

```text
Log Sources
    │
    ▼
Collectors
    │
    ▼
Parsers
    │
    ▼
Structured Log Entries
    │
    ▼
Analytics Engine
    │
    ├────────► Security Detector
    │
    ├────────► Alert Manager
    │
    ▼
Streamlit Dashboard
```

---

## Design Decisions

Some of the design choices made during development include:

* **Modular architecture:** Log collection, parsing, analytics, security detection, and alerting are implemented as separate modules to improve maintainability and extensibility.
* **In-memory storage:** Recent logs are stored in memory for faster access and simpler deployment. This keeps the project lightweight but means logs are not retained after restarting the application.
* **Regex-based parsing:** Regular expressions provide an efficient way to support multiple log formats without introducing additional parsing libraries.
* **Streamlit dashboard:** Streamlit was chosen to quickly build an interactive dashboard entirely in Python instead of maintaining a separate frontend.

---

## Project Structure

```text
Real-Time-Log-Analytics-Dashboard/
│
├── src/
│   ├── collectors/
│   ├── parsers/
│   ├── analytics/
│   ├── security/
│   ├── alerts/
│   ├── dashboard/
│   ├── utils/
│   └── log_processor.py
│
├── services/
├── tests/
├── config/
├── logs/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## How It Works

1. Log collectors continuously monitor Docker containers or log files.
2. Each new log entry is passed to the appropriate parser.
3. The parser extracts structured information using regular expressions.
4. Parsed logs are analyzed to calculate metrics such as error rate and response time.
5. Security rules inspect logs for suspicious patterns.
6. Alert rules generate notifications when configured thresholds are exceeded.
7. The Streamlit dashboard refreshes automatically to display the latest information.

---

## Running the Project

### Clone the repository

```bash
git clone https://github.com/VJ-0/Real-Time-Log-Analytics-Dashboard.git
cd Real-Time-Log-Analytics-Dashboard
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the dashboard

```bash
streamlit run src/dashboard/app.py
```

The dashboard will be available at:

```text
http://localhost:8501
```

---

## Running with Docker

```bash
docker compose up --build
```

This starts:

* Dashboard
* API Gateway simulator
* Authentication service
* Payment service
* Database service
* Notification service

Each service continuously generates logs that are collected and displayed on the dashboard.

---

## Configuration

Configuration is stored in:

```text
config/default_config.yaml
```

You can customize:

* Dashboard refresh interval
* Alert thresholds
* Log file locations
* Docker containers to monitor

---

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

The tests cover:

* Log parsers
* Analytics calculations
* Security detection
* Alert generation

---

## Current Limitations

* Logs are stored in memory and are not persisted after restart.
* The project is intended for small to medium workloads rather than production-scale deployments.
* Security detection is rule-based and does not use anomaly detection or machine learning.

---

## Future Improvements

If I continue developing this project, I would like to add:

* Persistent log storage using PostgreSQL or ClickHouse
* User authentication and role-based access control
* Slack or email notifications
* Support for additional log formats
* Distributed log collectors
* REST API for external integrations

---

## Why I Built This

I wanted to build a project that demonstrates the core concepts behind modern observability systems while keeping the setup lightweight and easy to run locally.

Working on this project helped me gain practical experience with Docker, Streamlit, log processing, real-time analytics, and designing modular Python applications.

---

## Key Learnings

Through this project, I gained hands-on experience with:

* Designing modular Python applications
* Parsing structured and semi-structured log formats
* Real-time data processing
* Docker-based microservice simulation
* Building interactive dashboards with Streamlit
* Detecting security events using rule-based analysis

---

## License

This project is licensed under the MIT License.
