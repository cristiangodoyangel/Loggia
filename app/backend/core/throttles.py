from rest_framework.throttling import SimpleRateThrottle


class ReservationRateThrottle(SimpleRateThrottle):
    """Limita la creación de reservas por IP para mitigar spam/bots."""

    scope = 'reservation'

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            return None
        return self.cache_format % {
            'scope': self.scope,
            'ident': self.get_ident(request),
        }
