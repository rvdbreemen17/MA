"""Budget monitoring and warning system for Money Assistant."""
from __future__ import annotations

import logging
from datetime import datetime, date
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.const import EVENT_HOMEASSISTANT_START
from homeassistant.components import persistent_notification
from datetime import timedelta

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

WARNING_CHECK_INTERVAL = timedelta(hours=1)


class BudgetMonitor:
    """Monitor budgets and send warnings."""
    
    def __init__(self, hass: HomeAssistant, coordinator) -> None:
        """Initialize the budget monitor."""
        self.hass = hass
        self.coordinator = coordinator
        self._notified_budgets = set()
    
    async def async_setup(self) -> None:
        """Set up the budget monitor."""
        
        @callback
        def check_budgets_on_startup(event):
            """Check budgets when Home Assistant starts."""
            self.hass.async_create_task(self.async_check_budgets())
        
        self.hass.bus.async_listen_once(
            EVENT_HOMEASSISTANT_START, check_budgets_on_startup
        )
        
        # Check budgets periodically
        async_track_time_interval(
            self.hass, self.async_check_budgets, WARNING_CHECK_INTERVAL
        )
        
        _LOGGER.info("Budget monitor initialized")
    
    async def async_check_budgets(self, now=None) -> None:
        """Check all budgets and send warnings if needed."""
        current_month = date.today().month
        current_year = date.today().year
        
        for budget in self.coordinator.data.get("budgets", []):
            budget_id = budget["id"]
            category = budget["category"]
            monthly_budget = budget.get("monthly_amount", 0)
            
            if monthly_budget == 0:
                continue
            
            # Calculate spent in this category this month
            spent = sum(
                expense["amount"]
                for expense in self.coordinator.data.get("expenses", [])
                if expense.get("budget") == category
                and self._is_current_month(expense["date"], current_month, current_year)
            )
            
            percentage_used = (spent / monthly_budget * 100) if monthly_budget > 0 else 0
            
            # Reset notification tracking at the start of each month
            notification_key = f"{budget_id}_{current_month}_{current_year}"
            
            # Send warnings at different thresholds
            if percentage_used >= 100 and f"{notification_key}_exceeded" not in self._notified_budgets:
                await self._send_warning(
                    category,
                    spent,
                    monthly_budget,
                    percentage_used,
                    "exceeded"
                )
                self._notified_budgets.add(f"{notification_key}_exceeded")
                
            elif percentage_used >= 90 and f"{notification_key}_critical" not in self._notified_budgets:
                await self._send_warning(
                    category,
                    spent,
                    monthly_budget,
                    percentage_used,
                    "critical"
                )
                self._notified_budgets.add(f"{notification_key}_critical")
                
            elif percentage_used >= 75 and f"{notification_key}_warning" not in self._notified_budgets:
                await self._send_warning(
                    category,
                    spent,
                    monthly_budget,
                    percentage_used,
                    "warning"
                )
                self._notified_budgets.add(f"{notification_key}_warning")
    
    def _is_current_month(self, date_str: str, month: int, year: int) -> bool:
        """Check if date is in current month."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.month == month and trans_date.year == year
        except (ValueError, AttributeError):
            return False
    
    async def _send_warning(
        self,
        category: str,
        spent: float,
        budget: float,
        percentage: float,
        level: str
    ) -> None:
        """Send a budget warning notification."""
        
        if level == "exceeded":
            title = f"🚨 Budget Exceeded: {category}"
            message = (
                f"You have exceeded your budget for {category}!\n\n"
                f"Budget: ${budget:.2f}\n"
                f"Spent: ${spent:.2f}\n"
                f"Over budget: ${spent - budget:.2f}\n"
                f"Percentage: {percentage:.1f}%"
            )
            notification_id = f"money_assistant_budget_exceeded_{category}"
            
        elif level == "critical":
            title = f"⚠️ Budget Alert: {category}"
            message = (
                f"You have used 90% or more of your budget for {category}!\n\n"
                f"Budget: ${budget:.2f}\n"
                f"Spent: ${spent:.2f}\n"
                f"Remaining: ${budget - spent:.2f}\n"
                f"Percentage: {percentage:.1f}%"
            )
            notification_id = f"money_assistant_budget_critical_{category}"
            
        else:  # warning
            title = f"📊 Budget Warning: {category}"
            message = (
                f"You have used 75% or more of your budget for {category}.\n\n"
                f"Budget: ${budget:.2f}\n"
                f"Spent: ${spent:.2f}\n"
                f"Remaining: ${budget - spent:.2f}\n"
                f"Percentage: {percentage:.1f}%"
            )
            notification_id = f"money_assistant_budget_warning_{category}"
        
        # Create a persistent notification
        persistent_notification.async_create(
            self.hass,
            message,
            title,
            notification_id
        )
        
        # Fire an event for automation triggers
        self.hass.bus.async_fire(
            f"{DOMAIN}_budget_warning",
            {
                "category": category,
                "budget": budget,
                "spent": spent,
                "remaining": budget - spent,
                "percentage": percentage,
                "level": level,
            }
        )
        
        _LOGGER.warning(
            "Budget %s for %s: spent $%.2f of $%.2f (%.1f%%)",
            level,
            category,
            spent,
            budget,
            percentage
        )
