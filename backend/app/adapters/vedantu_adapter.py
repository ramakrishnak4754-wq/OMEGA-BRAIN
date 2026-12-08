from .public_adapters import ConfigRequiredAdapter
class VedantuAdapter(ConfigRequiredAdapter):
    def __init__(self,client,timeout): super().__init__(client,timeout,'Vedantu','https://www.vedantu.com/')
