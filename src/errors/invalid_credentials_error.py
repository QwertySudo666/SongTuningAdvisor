class InvalidCredentialsError(Exception):
    def __init__(self, detail: str = "Invalid email or password"):
        self.detail = detail
        super().__init__(detail)
