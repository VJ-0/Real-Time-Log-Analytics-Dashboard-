#!/usr/bin/env python3
"""API Gateway service that generates logs."""
import logging
import time
import random
import json
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# HTTP status codes
STATUS_CODES = [200, 201, 400, 401, 403, 404, 500, 502, 503]
STATUS_WEIGHTS = [0.60, 0.10, 0.10, 0.05, 0.03, 0.05, 0.03, 0.02, 0.02]

ENDPOINTS = [
    "/api/users",
    "/api/products",
    "/api/orders",
    "/api/auth/login",
    "/api/auth/logout",
    "/api/cart",
    "/api/checkout",
    "/health",
]

METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH"]


def generate_log_entry():
    """Generate a random API log entry."""
    ip = f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}"
    method = random.choice(METHODS)
    endpoint = random.choice(ENDPOINTS)
    status_code = random.choices(STATUS_CODES, weights=STATUS_WEIGHTS)[0]
    response_time = random.randint(10, 5000)
    size = random.randint(100, 10000)
    user_agent = random.choice([
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "curl/7.68.0",
        "python-requests/2.28.0",
    ])
    
    # Log entry as JSON
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "service": "api-gateway",
        "level": "CRITICAL" if status_code >= 500 else "ERROR" if status_code >= 400 else "INFO",
        "message": f"{method} {endpoint} -> {status_code}",
        "ip": ip,
        "method": method,
        "endpoint": endpoint,
        "status_code": status_code,
        "response_time": response_time,
        "size": size,
        "user_agent": user_agent,
        "request_id": f"req_{random.randint(100000, 999999)}",
    }
    
    return json.dumps(entry)


def main():
    """Main service loop."""
    logger.info("API Gateway service started")
    
    try:
        while True:
            # Generate logs at variable rate
            log = generate_log_entry()
            logger.info(log)
            
            # Sleep between 0.1 and 2 seconds
            time.sleep(random.uniform(0.1, 2.0))
    
    except KeyboardInterrupt:
        logger.info("API Gateway service stopped")


if __name__ == "__main__":
    main()
