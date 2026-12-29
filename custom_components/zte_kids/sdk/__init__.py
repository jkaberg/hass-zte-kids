"""Public SDK surface for the ZTE Kids reverse-engineered client."""

from .client import ZTEKidsClient
from .config import Environment, EnvironmentConfig, PlatformMetadata
from .exceptions import (
    APIError,
    AuthenticationError,
    CaptchaAnswerIncorrectError,
    CaptchaRefreshRequiredError,
    CaptchaRequiredError,
    SessionExpiredError,
    TransportError,
    VerificationChallengeError,
    VerificationCodeExpiredError,
    ZTEKidsError,
)

__all__ = [
    "APIError",
    "AuthenticationError",
    "CaptchaAnswerIncorrectError",
    "CaptchaRefreshRequiredError",
    "CaptchaRequiredError",
    "Environment",
    "EnvironmentConfig",
    "PlatformMetadata",
    "SessionExpiredError",
    "TransportError",
    "VerificationChallengeError",
    "VerificationCodeExpiredError",
    "ZTEKidsClient",
    "ZTEKidsError",
]
