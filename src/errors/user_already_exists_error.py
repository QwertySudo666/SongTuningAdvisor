class UserAlreadyExistsError(Exception):
    def __init__(self, email: str):
        self.email = email
        self.detail = f"User with email '{email}' already exists"
        super().__init__(self.detail)
