class TripError(Exception):
    """A trip that can't be planned. The message is shown to the user."""


class PlaceNotFound(TripError):
    pass


class NoRoute(TripError):
    pass


class ServiceDown(TripError):
    """OpenStreetMap or OSRM did not answer. This is not the user's fault."""
