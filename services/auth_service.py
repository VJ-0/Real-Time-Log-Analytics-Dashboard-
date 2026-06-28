#!/usr/bin/env python3
"""Authentication service that generates logs."""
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

USERS = [f"user_{i}" for i in range(1, 50)]
LOGIN_RESULTS = ["success", "failed", "invalid_credentials", "account_locked"]
LOGIN_WEIGHTS = [0.80, 0.15, 0.04, 0.01]


def generate_log_entry():
    """Generate authentication log entry."""
    timestamp = datetime.utcnow().isoformat() + "Z"
    user = random.choice(USERS)
    ip = f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}"
    result = random.choices(LOGIN_RESULTS, weights=LOGIN_WEIGHTS)[0]
    
    if result == "success":
        level = "INFO"
        message = f"Login successful for user {user}"
    else:
        level = random.choice(["WARNING", "ERROR"])
        message = f"Login failed for user {user}: {result}"
    
    entry = {
        "timestamp": timestamp,
        "service": "auth-service",
        "level": level,
        "message": message,
        "user_id": user,
        "ip": ip,
        "action": "login",
        "result": result,
        "session_id": f"sess_{random.randint(1000000, 9999999)}",
    }
    
    return json.dumps(entry)


def main():
    """Main service loop."""
    logger.info("Auth service started")
    
    try:
        while True:
            log = generate_log_entry()
            logger.info(log)
            
            # Login attempts happen roughly every 1-3 seconds
            time.sleep(random.uniform(1.0, 3.0))
    
    except KeyboardInterrupt:
        logger.info("Auth service stopped")


if __name__ == "__main__":
    main()
