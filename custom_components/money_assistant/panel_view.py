"""HTTP views for Money Assistant panel interface."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from aiohttp import web
from homeassistant.components.http import HomeAssistantView

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)


class PanelView(HomeAssistantView):
    """Serve the Money Assistant panel page."""
    
    url = "/money_assistant/panel"
    name = "money_assistant:panel"
    requires_auth = True
    
    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the panel view."""
        self.hass = hass
    
    async def get(self, request: web.Request) -> web.Response:  # noqa: ARG002
        """Serve the panel HTML page."""
        html_path = Path(__file__).parent.parent / "www" / "panel.html"
        
        if not html_path.exists():
            _LOGGER.error("Panel page not found: %s", html_path)
            return web.Response(text="Panel page not found", status=500)
        
        try:
            with open(html_path, "r", encoding="utf-8") as file:
                html_content = file.read()
            return web.Response(text=html_content, content_type="text/html")
        except Exception as e:
            _LOGGER.error("Error reading panel HTML: %s", e)
            return web.Response(text="Error loading panel", status=500)
