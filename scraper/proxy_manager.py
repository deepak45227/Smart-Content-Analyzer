import random

class ProxyManager:
    def __init__(self):
        self.proxies = [
            "http://user:pass@proxy1:port",
            "http://user:pass@proxy2:port",
        ]

    def get_proxy(self):
        return random.choice(self.proxies)