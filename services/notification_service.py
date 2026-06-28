#!/usr/bin/env python3
"""Notification service that generates logs."""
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

NOTIFICATION_TYPES = ["email", "sms", "push", "webhook"]
STATUS_OPTIONS = ["sent", "failed", "bounced", "pending"]
STATUS_WEIGHTS = [0.80, 0.12, 0.05, 0.03]


def generate_log_entry():
    """Generate notification log entry."""
    timestamp = datetime.utcnow().isoformat() + "Z"
    notif_type = random.choice(NOTIFICATION_TYPES)
    status = random.choices(STATUS_OPTIONS, weights=STATUS_WEIGHTS)[0]
    user_id = f"user_{random.randint(1, 100)}"
    recipient = f"{user_id}@example.com" if notif_type == "email" else f"+1{random.randint(1000000000, 9999999999)}"
    
    if status == "sent":
        level = "INFO"
        message = f"Notification {notif_type} sent successfully"
    elif status == "pending":
        level = "INFO"
        message = f"Notification {notif_type} pending"
    else:
        level = "WARNING"
        message = f"Notification {notif_type} {status}"
    
    entry = {
        "timestamp": timestamp,
        "service": "notification-service",
        "level": level,
        "message": message,
        "notification_type": notif_type,
        "recipient": recipient,
        "status": status,
        "user_id": user_id,
        "delivery_time_ms": random.randint(10, 5000),
    }
    
    return json.dumps(entry)


def main():
    """Main service loop."""
    logger.info("Notification service started")
    
    try:
        while True:
            log = generate_log_entry()
            logger.info(log)
            
            # Notifications vary in frequency
            time.sleep(random.uniform(0.5, 2.0))
    
    except KeyboardInterrupt:
        logger.info("Notification service stopped")


if __name__ == "__main__":
    main()
