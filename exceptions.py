class ResumeSystemException(Exception):
    """Base exception for resume system."""
    pass

class ValidationError(ResumeSystemException):
    pass

class InvalidStatusTransitionError(ResumeSystemException):
    pass
