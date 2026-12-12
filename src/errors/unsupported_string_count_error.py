class UnsupportedStringCountError(Exception):
    def __init__(self, instrument: str, string_count: int, supported: list[int]):
        counts = ", ".join(str(count) for count in supported)
        self.detail = (
            f"Recommendations for {instrument} support {counts} strings, "
            f"not {string_count}."
        )
        super().__init__(self.detail)
