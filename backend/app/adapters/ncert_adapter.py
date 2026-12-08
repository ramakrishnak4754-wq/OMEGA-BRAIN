from .public_adapters import ConfigRequiredAdapter
class NCERTAdapter(ConfigRequiredAdapter):
    def __init__(self,client,timeout): super().__init__(client,timeout,'NCERT','https://ncert.nic.in/')
