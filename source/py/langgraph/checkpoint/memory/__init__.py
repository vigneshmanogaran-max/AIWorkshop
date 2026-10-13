class InMemorySaver:
    """Saves each thread's state after every step (in memory: lost on restart)."""

    def __init__(self):
        self.storage = {}


MemorySaver = InMemorySaver
