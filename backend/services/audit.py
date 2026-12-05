from backend.database.models import AuditLog


def log_action(db, actor_id, action, details, target_user_id=None):
    """Add an audit row to the session. The caller commits, so it is atomic with the action.
    Never put passwords, tokens or phone numbers in details."""
    db.add(AuditLog(actor_id=actor_id, target_user_id=target_user_id, action=action, details=details))
