class ForbiddenError(Exception):
    def __init__(self, detail: str = "You do not have permission to perform this action"):
        self.detail = detail
        super().__init__(detail)
