from .public_adapters import ConfigRequiredAdapter
class ScienceBuddiesAdapter(ConfigRequiredAdapter):
    def __init__(self,client,timeout): super().__init__(client,timeout,'Science Buddies','https://www.sciencebuddies.org/')
