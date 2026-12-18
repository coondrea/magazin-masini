import logging


class FiltruNivel(logging.Filter):
    def __init__(self, nivel):
        super().__init__()
        self.nivel = nivel

    def filter(self, record):
        return record.levelno == self.nivel