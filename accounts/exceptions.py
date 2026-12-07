class FieldErrors(Exception):
    """Validation errors keyed by field name, returned to the client as HTTP 400:

    {"detail": "Please correct the highlighted fields.", "errors": {"email": ["..."]}}
    """

    def __init__(self, errors: dict[str, list[str]], message: str | None = None):
        self.errors = errors
        self.message = message or "Please correct the highlighted fields."
        super().__init__(self.message)
