from .public_adapters import ConfigRequiredAdapter
class BritannicaAdapter(ConfigRequiredAdapter):
    def __init__(self,client,timeout): super().__init__(client,timeout,'Britannica','https://www.britannica.com/')
