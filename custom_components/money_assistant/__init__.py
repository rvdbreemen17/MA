"""The Money Assistant integration."""
from __future__ import annotations

import logging
from datetime import datetime, date
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.components.frontend import async_register_built_in_panel, async_remove_panel
from homeassistant.components.http import StaticPathConfig
from pathlib import Path

from .const import (
    DOMAIN,
    SERVICE_ADD_INCOME,
    SERVICE_ADD_EXPENSE,
    SERVICE_ADD_BUDGET,
    SERVICE_ADD_BANK_ACCOUNT,
    SERVICE_UPDATE_INCOME,
    SERVICE_UPDATE_EXPENSE,
    SERVICE_UPDATE_BUDGET,
    SERVICE_DELETE_INCOME,
    SERVICE_DELETE_EXPENSE,
    SERVICE_DELETE_BUDGET,
    ATTR_TRANSACTION_ID,
    ATTR_BUDGET_ID,
    ATTR_AMOUNT,
    ATTR_CATEGORY,
    ATTR_DESCRIPTION,
    ATTR_DATE,
    ATTR_BANK_ACCOUNT,
    ATTR_BUDGET,
    ATTR_MONTHLY_AMOUNT,
    ATTR_YEARLY_AMOUNT,
    ATTR_ACCOUNT_NAME,
    ATTR_ACCOUNT_TYPE,
    ATTR_INITIAL_BALANCE,
    STORAGE_VERSION,
    STORAGE_KEY,
)
from .budget_monitor import BudgetMonitor
from .panel_view import PanelView

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Money Assistant component."""
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Money Assistant from a config entry."""
    
    # Initialize storage
    store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    data = await store.async_load()
    
    if data is None:
        data = {
            "incomes": [],
            "expenses": [],
            "budgets": [],
            "bank_accounts": [],
        }
    
    # Create coordinator
    coordinator = MoneyAssistantData(hass, store, data)
    
    hass.data[DOMAIN][entry.entry_id] = coordinator
    Register static file paths for CSS/JS
    www_path = Path(__file__).parent / "www"
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/money_assistant/static", str(www_path), cache_headers=True)]
    )
    
    # Register panel view
    hass.http.register_view(PanelView(hass))
    
    # Register sidebar panel
    async_register_built_in_panel(
        hass,
        component_name="iframe",
        sidebar_title="Money Assistant",
        sidebar_icon="mdi:cash-multiple",
        frontend_url_path="money_assistant",
        config={"url": "/money_assistant/panel"},
        require_admin=False,
    )
    _LOGGER.debug("Money Assistant sidebar panel registered")
    
        
        # Remove sidebar panel
        try:
            async_remove_panel(hass, "money_assistant")
            _LOGGER.debug("Money Assistant sidebar panel removed")
        except KeyError:
            _LOGGER.debug("Money Assistant sidebar panel was not registered")
    # 
    # Forward the setup to the sensor platform
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    
    # Register services
    await async_setup_services(hass, coordinator)
    
    # Set up budget monitoring
    budget_monitor = BudgetMonitor(hass, coordinator)
    await budget_monitor.async_setup()
    coordinator.budget_monitor = budget_monitor
    
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    
    return unload_ok


async def async_setup_services(hass: HomeAssistant, coordinator: MoneyAssistantData) -> None:
    """Set up services for Money Assistant."""
    
    # Service: Add Income
    async def add_income(call: ServiceCall) -> None:
        """Add a new income transaction."""
        income_data = {
            "id": datetime.now().timestamp(),
            "amount": call.data[ATTR_AMOUNT],
            "category": call.data[ATTR_CATEGORY],
            "description": call.data.get(ATTR_DESCRIPTION, ""),
            "date": call.data.get(ATTR_DATE, date.today().isoformat()),
            "bank_account": call.data.get(ATTR_BANK_ACCOUNT, ""),
            "budget": call.data.get(ATTR_BUDGET, ""),
        }
        
        coordinator.data["incomes"].append(income_data)
        await coordinator.async_save()
        
        _LOGGER.info("Added income: %s", income_data)
    
    # Service: Add Expense
    async def add_expense(call: ServiceCall) -> None:
        """Add a new expense transaction."""
        expense_data = {
            "id": datetime.now().timestamp(),
            "amount": call.data[ATTR_AMOUNT],
            "category": call.data[ATTR_CATEGORY],
            "description": call.data.get(ATTR_DESCRIPTION, ""),
            "date": call.data.get(ATTR_DATE, date.today().isoformat()),
            "bank_account": call.data.get(ATTR_BANK_ACCOUNT, ""),
            "budget": call.data.get(ATTR_BUDGET, ""),
        }
        
        coordinator.data["expenses"].append(expense_data)
        await coordinator.async_save()
        
        _LOGGER.info("Added expense: %s", expense_data)
    
    # Service: Add Budget
    async def add_budget(call: ServiceCall) -> None:
        """Add a new budget."""
        budget_data = {
            "id": datetime.now().timestamp(),
            "category": call.data[ATTR_CATEGORY],
            "monthly_amount": call.data.get(ATTR_MONTHLY_AMOUNT, 0),
            "yearly_amount": call.data.get(ATTR_YEARLY_AMOUNT, 0),
            "description": call.data.get(ATTR_DESCRIPTION, ""),
        }
        
        coordinator.data["budgets"].append(budget_data)
        await coordinator.async_save()
        
        _LOGGER.info("Added budget: %s", budget_data)
    
    # Service: Add Bank Account
    async def add_bank_account(call: ServiceCall) -> None:
        """Add a new bank account."""
        account_data = {
            "id": datetime.now().timestamp(),
            "name": call.data[ATTR_ACCOUNT_NAME],
            "type": call.data.get(ATTR_ACCOUNT_TYPE, "Checking"),
            "initial_balance": call.data.get(ATTR_INITIAL_BALANCE, 0),
        }
        
        coordinator.data["bank_accounts"].append(account_data)
        await coordinator.async_save()
        
        _LOGGER.info("Added bank account: %s", account_data)
    
    # Service: Update Income
    async def update_income(call: ServiceCall) -> None:
        """Update an existing income transaction."""
        transaction_id = call.data[ATTR_TRANSACTION_ID]
        
        for income in coordinator.data["incomes"]:
            if income["id"] == transaction_id:
                if ATTR_AMOUNT in call.data:
                    income["amount"] = call.data[ATTR_AMOUNT]
                if ATTR_CATEGORY in call.data:
                    income["category"] = call.data[ATTR_CATEGORY]
                if ATTR_DESCRIPTION in call.data:
                    income["description"] = call.data[ATTR_DESCRIPTION]
                if ATTR_DATE in call.data:
                    income["date"] = call.data[ATTR_DATE]
                if ATTR_BANK_ACCOUNT in call.data:
                    income["bank_account"] = call.data[ATTR_BANK_ACCOUNT]
                if ATTR_BUDGET in call.data:
                    income["budget"] = call.data[ATTR_BUDGET]
                
                await coordinator.async_save()
                _LOGGER.info("Updated income: %s", income)
                return
        
        _LOGGER.warning("Income with ID %s not found", transaction_id)
    
    # Service: Update Expense
    async def update_expense(call: ServiceCall) -> None:
        """Update an existing expense transaction."""
        transaction_id = call.data[ATTR_TRANSACTION_ID]
        
        for expense in coordinator.data["expenses"]:
            if expense["id"] == transaction_id:
                if ATTR_AMOUNT in call.data:
                    expense["amount"] = call.data[ATTR_AMOUNT]
                if ATTR_CATEGORY in call.data:
                    expense["category"] = call.data[ATTR_CATEGORY]
                if ATTR_DESCRIPTION in call.data:
                    expense["description"] = call.data[ATTR_DESCRIPTION]
                if ATTR_DATE in call.data:
                    expense["date"] = call.data[ATTR_DATE]
                if ATTR_BANK_ACCOUNT in call.data:
                    expense["bank_account"] = call.data[ATTR_BANK_ACCOUNT]
                if ATTR_BUDGET in call.data:
                    expense["budget"] = call.data[ATTR_BUDGET]
                
                await coordinator.async_save()
                _LOGGER.info("Updated expense: %s", expense)
                return
        
        _LOGGER.warning("Expense with ID %s not found", transaction_id)
    
    # Service: Update Budget
    async def update_budget(call: ServiceCall) -> None:
        """Update an existing budget."""
        budget_id = call.data[ATTR_BUDGET_ID]
        
        for budget in coordinator.data["budgets"]:
            if budget["id"] == budget_id:
                if ATTR_CATEGORY in call.data:
                    budget["category"] = call.data[ATTR_CATEGORY]
                if ATTR_MONTHLY_AMOUNT in call.data:
                    budget["monthly_amount"] = call.data[ATTR_MONTHLY_AMOUNT]
                if ATTR_YEARLY_AMOUNT in call.data:
                    budget["yearly_amount"] = call.data[ATTR_YEARLY_AMOUNT]
                if ATTR_DESCRIPTION in call.data:
                    budget["description"] = call.data[ATTR_DESCRIPTION]
                
                await coordinator.async_save()
                _LOGGER.info("Updated budget: %s", budget)
                return
        
        _LOGGER.warning("Budget with ID %s not found", budget_id)
    
    # Service: Delete Income
    async def delete_income(call: ServiceCall) -> None:
        """Delete an income transaction."""
        transaction_id = call.data[ATTR_TRANSACTION_ID]
        
        coordinator.data["incomes"] = [
            i for i in coordinator.data["incomes"] if i["id"] != transaction_id
        ]
        await coordinator.async_save()
        _LOGGER.info("Deleted income with ID: %s", transaction_id)
    
    # Service: Delete Expense
    async def delete_expense(call: ServiceCall) -> None:
        """Delete an expense transaction."""
        transaction_id = call.data[ATTR_TRANSACTION_ID]
        
        coordinator.data["expenses"] = [
            e for e in coordinator.data["expenses"] if e["id"] != transaction_id
        ]
        await coordinator.async_save()
        _LOGGER.info("Deleted expense with ID: %s", transaction_id)
    
    # Service: Delete Budget
    async def delete_budget(call: ServiceCall) -> None:
        """Delete a budget."""
        budget_id = call.data[ATTR_BUDGET_ID]
        
        coordinator.data["budgets"] = [
            b for b in coordinator.data["budgets"] if b["id"] != budget_id
        ]
        await coordinator.async_save()
        _LOGGER.info("Deleted budget with ID: %s", budget_id)
    
    # Register services
    hass.services.async_register(
        DOMAIN,
        SERVICE_ADD_INCOME,
        add_income,
        schema=vol.Schema({
            vol.Required(ATTR_AMOUNT): cv.positive_float,
            vol.Required(ATTR_CATEGORY): cv.string,
            vol.Optional(ATTR_DESCRIPTION): cv.string,
            vol.Optional(ATTR_DATE): cv.date,
            vol.Optional(ATTR_BANK_ACCOUNT): cv.string,
            vol.Optional(ATTR_BUDGET): cv.string,
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_ADD_EXPENSE,
        add_expense,
        schema=vol.Schema({
            vol.Required(ATTR_AMOUNT): cv.positive_float,
            vol.Required(ATTR_CATEGORY): cv.string,
            vol.Optional(ATTR_DESCRIPTION): cv.string,
            vol.Optional(ATTR_DATE): cv.date,
            vol.Optional(ATTR_BANK_ACCOUNT): cv.string,
            vol.Optional(ATTR_BUDGET): cv.string,
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_ADD_BUDGET,
        add_budget,
        schema=vol.Schema({
            vol.Required(ATTR_CATEGORY): cv.string,
            vol.Optional(ATTR_MONTHLY_AMOUNT): cv.positive_float,
            vol.Optional(ATTR_YEARLY_AMOUNT): cv.positive_float,
            vol.Optional(ATTR_DESCRIPTION): cv.string,
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_ADD_BANK_ACCOUNT,
        add_bank_account,
        schema=vol.Schema({
            vol.Required(ATTR_ACCOUNT_NAME): cv.string,
            vol.Optional(ATTR_ACCOUNT_TYPE): cv.string,
            vol.Optional(ATTR_INITIAL_BALANCE): vol.Coerce(float),
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_UPDATE_INCOME,
        update_income,
        schema=vol.Schema({
            vol.Required(ATTR_TRANSACTION_ID): vol.Coerce(float),
            vol.Optional(ATTR_AMOUNT): cv.positive_float,
            vol.Optional(ATTR_CATEGORY): cv.string,
            vol.Optional(ATTR_DESCRIPTION): cv.string,
            vol.Optional(ATTR_DATE): cv.date,
            vol.Optional(ATTR_BANK_ACCOUNT): cv.string,
            vol.Optional(ATTR_BUDGET): cv.string,
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_UPDATE_EXPENSE,
        update_expense,
        schema=vol.Schema({
            vol.Required(ATTR_TRANSACTION_ID): vol.Coerce(float),
            vol.Optional(ATTR_AMOUNT): cv.positive_float,
            vol.Optional(ATTR_CATEGORY): cv.string,
            vol.Optional(ATTR_DESCRIPTION): cv.string,
            vol.Optional(ATTR_DATE): cv.date,
            vol.Optional(ATTR_BANK_ACCOUNT): cv.string,
            vol.Optional(ATTR_BUDGET): cv.string,
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_UPDATE_BUDGET,
        update_budget,
        schema=vol.Schema({
            vol.Required(ATTR_BUDGET_ID): vol.Coerce(float),
            vol.Optional(ATTR_CATEGORY): cv.string,
            vol.Optional(ATTR_MONTHLY_AMOUNT): cv.positive_float,
            vol.Optional(ATTR_YEARLY_AMOUNT): cv.positive_float,
            vol.Optional(ATTR_DESCRIPTION): cv.string,
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_DELETE_INCOME,
        delete_income,
        schema=vol.Schema({
            vol.Required(ATTR_TRANSACTION_ID): vol.Coerce(float),
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_DELETE_EXPENSE,
        delete_expense,
        schema=vol.Schema({
            vol.Required(ATTR_TRANSACTION_ID): vol.Coerce(float),
        }),
    )
    
    hass.services.async_register(
        DOMAIN,
        SERVICE_DELETE_BUDGET,
        delete_budget,
        schema=vol.Schema({
            vol.Required(ATTR_BUDGET_ID): vol.Coerce(float),
        }),
    )


class MoneyAssistantData:
    """Class to manage Money Assistant data."""
    
    def __init__(self, hass: HomeAssistant, store: Store, data: dict[str, Any]) -> None:
        """Initialize the data manager."""
        self.hass = hass
        self.store = store
        self.data = data
    
    async def async_save(self) -> None:
        """Save data to storage."""
        await self.store.async_save(self.data)
        
        # Notify sensors to update
        self.hass.bus.async_fire(f"{DOMAIN}_updated")
