class HiflyException(Exception):
    """Raised for errors in the Hifly API interactions."""
    def __init__(self,statue_code:int=500, code:int = 500,message: str = "Hifly API 调用失败"):
        self.message = message
        self.code = code
        self.statue_code = statue_code
        super().__init__(message)
