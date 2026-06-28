#!/usr/bin/env python3
"""Payment service that generates logs."""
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

TRANSACTION_TYPES = ["charge", "refund", "authorization", "capture"]
PAYMENT_METHODS = ["credit_card", "debit_card", "paypal", "bank_transfer"]
STATUS_OPTIONS = ["success", "failed", "pending", "declined"]
STATUS_WEIGHTS = [0.85, 0.10, 0.03, 0.02]


def generate_log_entry():
    """Generate payment log entry."""
    timestamp = datetime.utcnow().isoformat() + "Z"
    transaction_id = f"txn_{random.randint(10000000, 99999999)}"
    amount = round(random.uniform(10, 1000), 2)
    payment_method = random.choice(PAYMENT_METHODS)
    status = random.choices(STATUS_OPTIONS, weights=STATUS_WEIGHTS)[0]
    user_id = f"user_{random.randint(1, 50)}"
    
    if status == "success":
        level = "INFO"
        message = f"Payment processed: ${amount}"
    elif status == "pending":
        level = "INFO"
        message = f"Payment pending: ${amount}"
    else:
        level = "WARNING" if status == "declined" else "ERROR"
        message = f"Payment failed: ${amount} - {status}"
    
    entry = {
        "timestamp": timestamp,
        "service": "payment-service",
        "level": level,
        "message": message,
        "transaction_id": transaction_id,
        "amount": amount,
        "user_id": user_id,
        "payment_method": payment_method,
        "status": status,
        "processing_time_ms": random.randint(100, 5000),
    }
    
    return json.dumps(entry)


def main():
    """Main service loop."""
    logger.info("Payment service started")
    
    try:
        while True:
            log = generate_log_entry()
            logger.info(log)
            
            # Transactions happen every 2-5 seconds
            time.sleep(random.uniform(2.0, 5.0))
    
    except KeyboardInterrupt:
        logger.info("Payment service stopped")


if __name__ == "__main__":
    main()
