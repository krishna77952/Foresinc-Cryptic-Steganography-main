import hashlib
import pandas as pd
from datetime import datetime
import os
from PIL import Image

LOG_FILE = "forensic_logs.csv"

def log_event(user, action, details):
    timestamp = datetime.now().isoformat()
    raw = f"{timestamp},{user},{action},{details}"
    hash_val = hashlib.sha256(raw.encode()).hexdigest()

    log = {
        "Timestamp": timestamp,
        "User": user,
        "Action": action,
        "Details": details,
        "Hash": hash_val
    }

    try:
        from core.auth_utils import get_client, MONGO_DB_NAME
        db = get_client()[MONGO_DB_NAME]
        db["forensic_logs"].insert_one(log)
    except Exception:
        if os.path.exists(LOG_FILE):
            df = pd.read_csv(LOG_FILE)
            df = pd.concat([df, pd.DataFrame([log])], ignore_index=True)
        else:
            df = pd.DataFrame([log])
        df.to_csv(LOG_FILE, index=False)
