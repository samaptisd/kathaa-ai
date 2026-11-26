import hashlib
import hmac
import json
import uuid

from django.conf import settings


class RazorpayService:
    def create_order(self, amount, receipt):
        if getattr(settings, "RAZORPAY_MOCK", True):
            return {
                "id": f"order_mock_{uuid.uuid4().hex[:16]}",
                "amount": int(amount * 100),
                "currency": "INR",
                "receipt": receipt,
                "mock": True,
            }
        raise NotImplementedError("Configure Razorpay keys and implement server-side order creation")

    def verify_webhook(self, payload, signature, secret=None):
        if getattr(settings, "RAZORPAY_MOCK", True) and not signature:
            return True
        secret = secret or getattr(settings, "RAZORPAY_WEBHOOK_SECRET", "")
        if not secret:
            raise ValueError("RAZORPAY_WEBHOOK_SECRET is not configured")
        if isinstance(payload, (dict, list)):
            payload = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
        elif isinstance(payload, str):
            payload = payload.encode()
        expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature or "")

    def verify_payment_signature(self, order_id, payment_id, signature):
        if getattr(settings, "RAZORPAY_MOCK", True):
            return True
        secret = getattr(settings, "RAZORPAY_KEY_SECRET", "")
        if not secret:
            return False
        expected = hmac.new(secret.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature or "")


def get_payment_service():
    return RazorpayService()
