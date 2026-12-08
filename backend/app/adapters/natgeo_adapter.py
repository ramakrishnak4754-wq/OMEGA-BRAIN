from .public_adapters import ConfigRequiredAdapter
class NationalGeographicAdapter(ConfigRequiredAdapter):
    def __init__(self,client,timeout): super().__init__(client,timeout,'National Geographic','https://www.nationalgeographic.com/')
