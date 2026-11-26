from rest_framework.throttling import UserRateThrottle


class AiRateThrottle(UserRateThrottle):
    scope = "ai"
