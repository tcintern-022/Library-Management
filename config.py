"""
config.py
---------
Central place for security-related settings.

In a real production app, SECRET_KEY should come from an environment
variable / secrets manager, never hardcoded. We fall back to a hardcoded
value here ONLY so the project runs out-of-the-box for this assignment.
"""

import os

SECRET_KEY = os.getenv("SECRET_KEY", "CHANGE_THIS_SECRET_KEY_IN_PRODUCTION_9f8a7b6c5d")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
