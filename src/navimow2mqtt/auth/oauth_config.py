"""OAuth constants proven by the official NavimowHA integration.

Source: references/NavimowHA/custom_components/navimow/const.py
Analyzed commit: 2331841f1fbb5b28440228426469d2ceab0cbb28
"""

from typing import Final

UPSTREAM_COMMIT: Final = "2331841f1fbb5b28440228426469d2ceab0cbb28"
AUTHORIZE_URL: Final = "https://navimow-h5-fra.willand.com/smartHome/login?channel=homeassistant"
TOKEN_URL: Final = "https://navimow-fra.ninebot.com/openapi/oauth/getAccessToken"
CLIENT_ID: Final = "homeassistant"
# This is a public OAuth client credential embedded in the official integration. It must
# nevertheless never be emitted by this tool. Kept private to this module on purpose.
_CLIENT_SECRET: Final = "57056e15-722e-42be-bbaa-b0cbfb208a52"
API_BASE_URL: Final = "https://navimow-fra.ninebot.com"
CHANNEL: Final = "homeassistant"


def client_secret() -> str:
    """Return the upstream OAuth client credential to the token transport only."""
    return _CLIENT_SECRET
