from .public_adapters import ConfigRequiredAdapter
class BYJUSAdapter(ConfigRequiredAdapter):
    def __init__(self,client,timeout): super().__init__(client,timeout,"BYJU'S",'https://byjus.com/')
