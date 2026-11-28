import uuid


def unique_username(prefix="testuser"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def unique_email(prefix="test"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"


def unique_transaction_reference():
    return f"SP-{uuid.uuid4().hex[:12].upper()}"
