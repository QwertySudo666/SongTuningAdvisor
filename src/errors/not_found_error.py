class NotFoundError(Exception):
    def __init__(self, resource: str, resource_id: str):
        self.resource = resource
        self.resource_id = resource_id
        self.detail = f"{resource} with id '{resource_id}' not found"
        super().__init__(self.detail)
