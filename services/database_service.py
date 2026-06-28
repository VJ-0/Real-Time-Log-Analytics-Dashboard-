#!/usr/bin/env python3
"""Database service simulator that generates logs."""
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

OPERATIONS = ["SELECT", "INSERT", "UPDATE", "DELETE", "CREATE", "DROP"]
TABLES = ["users", "products", "orders", "payments", "sessions", "logs"]


def generate_log_entry():
    """Generate database log entry."""
    timestamp = datetime.utcnow().isoformat() + "Z"
    operation = random.choice(OPERATIONS)
    table = random.choice(TABLES)
    query_time = random.randint(5, 1000)
    rows_affected = random.randint(0, 100)
    
    # Occasionally add errors
    if random.random() < 0.05:
        level = "ERROR"
        message = f"Query error on {table}: {operation} failed after {query_time}ms"
        error = "Query timeout or constraint violation"
    else:
        level = "INFO"
        message = f"{operation} on {table} completed in {query_time}ms"
        error = None
    
    entry = {
        "timestamp": timestamp,
        "service": "database",
        "level": level,
        "message": message,
        "operation": operation,
        "table": table,
        "query_time_ms": query_time,
        "rows_affected": rows_affected,
        "error": error,
    }
    
    return json.dumps(entry)


def main():
    """Main service loop."""
    logger.info("Database service started")
    
    try:
        while True:
            log = generate_log_entry()
            logger.info(log)
            
            # Database queries happen frequently
            time.sleep(random.uniform(0.2, 1.0))
    
    except KeyboardInterrupt:
        logger.info("Database service stopped")


if __name__ == "__main__":
    main()
