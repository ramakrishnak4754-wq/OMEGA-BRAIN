from .public_adapters import ConfigRequiredAdapter
class KhanAcademyAdapter(ConfigRequiredAdapter):
    def __init__(self,client,timeout): super().__init__(client,timeout,'Khan Academy','https://www.khanacademy.org/')
