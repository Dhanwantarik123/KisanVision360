"""Optional Firebase Admin SDK sender for KisanVision360+ push notifications."""
import os
import logging

logger = logging.getLogger(__name__)
_firebase_app = None


def _get_firebase_app():
    global _firebase_app
    if _firebase_app is not None:
        return _firebase_app
    credentials_path = os.getenv("FIREBASE_ADMIN_CREDENTIALS", "").strip()
    if not credentials_path or not os.path.isfile(credentials_path):
        return None
    try:
        import firebase_admin
        from firebase_admin import credentials
        try:
            _firebase_app = firebase_admin.get_app()
        except ValueError:
            _firebase_app = firebase_admin.initialize_app(
                credentials.Certificate(credentials_path)
            )
        return _firebase_app
    except Exception:
        logger.exception("Firebase Admin initialization failed.")
        return None


def send_push_to_user(user_id, title, message, data=None):
    """Send an FCM message to all registered devices for a user; no-op until configured."""
    app = _get_firebase_app()
    if app is None:
        return {"sent": 0, "configured": False}
    try:
        from firebase_admin import messaging
        from database.db import get_db_connection
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS push_devices (
                    id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL,
                    token TEXT NOT NULL UNIQUE, platform VARCHAR(30) DEFAULT 'web',
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("SELECT id, token FROM push_devices WHERE user_id = %s", (user_id,))
            rows = cur.fetchall()
        finally:
            cur.close()
            conn.close()

        sent = 0
        stale = []
        for row in rows:
            if isinstance(row, dict):
                row_id, token = row.get("id"), row.get("token")
            else:
                row_id, token = row[0], row[1]
            try:
                message_obj = messaging.Message(
                    notification=messaging.Notification(title=str(title)[:180],
                                                        body=str(message)[:900]),
                    data={str(k): str(v) for k, v in (data or {}).items()},
                    token=token
                )
                messaging.send(message_obj, app=app)
                sent += 1
            except Exception as exc:
                # Invalid/unregistered tokens are removed on next maintenance if provider identifies them.
                logger.warning("FCM send failed for device %s: %s", row_id, exc)
        return {"sent": sent, "configured": True, "registered": len(rows)}
    except Exception:
        logger.exception("FCM push delivery failed.")
        return {"sent": 0, "configured": True}
