class TuningAlreadyExistsError(Exception):
    def __init__(self, name: str):
        self.name = name
        self.detail = f"Tuning with name '{name}' already exists"
        super().__init__(self.detail)