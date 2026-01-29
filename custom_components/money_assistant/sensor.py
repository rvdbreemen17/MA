"""Sensor platform for Money Assistant integration."""
from __future__ import annotations

from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CURRENCY_DOLLAR
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import DOMAIN

import logging

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Money Assistant sensors based on a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    
    sensors = [
        TotalIncomeSensor(coordinator, entry),
        TotalExpensesSensor(coordinator, entry),
        MonthlyIncomeSensor(coordinator, entry),
        MonthlyExpensesSensor(coordinator, entry),
        YearlyIncomeSensor(coordinator, entry),
        YearlyExpensesSensor(coordinator, entry),
        NetBalanceSensor(coordinator, entry),
        MonthlyNetSensor(coordinator, entry),
        YearlyNetSensor(coordinator, entry),
    ]
    
    # Add sensors for each budget
    for budget in coordinator.data.get("budgets", []):
        sensors.append(BudgetSensor(coordinator, entry, budget))
    
    # Add sensors for each bank account
    for account in coordinator.data.get("bank_accounts", []):
        sensors.append(BankAccountSensor(coordinator, entry, account))
    
    async_add_entities(sensors, True)


class MoneyAssistantSensor(SensorEntity):
    """Base class for Money Assistant sensors."""
    
    def __init__(self, coordinator, entry: ConfigEntry) -> None:
        """Initialize the sensor."""
        self.coordinator = coordinator
        self._entry = entry
        self._attr_should_poll = False
    
    async def async_added_to_hass(self) -> None:
        """Register callbacks."""
        @callback
        def update(_):
            """Update sensor."""
            self.async_schedule_update_ha_state(True)
        
        self.async_on_remove(
            self.hass.bus.async_listen(f"{DOMAIN}_updated", update)
        )


class TotalIncomeSensor(MoneyAssistantSensor):
    """Sensor for total income."""
    
    _attr_name = "Total Income"
    _attr_icon = "mdi:cash-plus"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_total_income"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        return sum(
            income["amount"]
            for income in self.coordinator.data.get("incomes", [])
        )
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        return {
            "count": len(self.coordinator.data.get("incomes", [])),
            "transactions": self.coordinator.data.get("incomes", [])
        }


class TotalExpensesSensor(MoneyAssistantSensor):
    """Sensor for total expenses."""
    
    _attr_name = "Total Expenses"
    _attr_icon = "mdi:cash-minus"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_total_expenses"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        return sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
        )
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        return {
            "count": len(self.coordinator.data.get("expenses", [])),
            "transactions": self.coordinator.data.get("expenses", [])
        }


class MonthlyIncomeSensor(MoneyAssistantSensor):
    """Sensor for monthly income."""
    
    _attr_name = "Monthly Income"
    _attr_icon = "mdi:calendar-month"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_monthly_income"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        now = date.today()
        current_month = now.month
        current_year = now.year
        
        monthly_total = sum(
            income["amount"]
            for income in self.coordinator.data.get("incomes", [])
            if self._is_current_month(income["date"], current_month, current_year)
        )
        
        return monthly_total
    
    def _is_current_month(self, date_str: str, month: int, year: int) -> bool:
        """Check if date is in current month."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.month == month and trans_date.year == year
        except (ValueError, AttributeError):
            return False
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        now = date.today()
        current_month = now.month
        current_year = now.year
        
        monthly_transactions = [
            income
            for income in self.coordinator.data.get("incomes", [])
            if self._is_current_month(income["date"], current_month, current_year)
        ]
        
        # Group by category
        by_category = {}
        for income in monthly_transactions:
            category = income.get("category", "Other")
            by_category[category] = by_category.get(category, 0) + income["amount"]
        
        return {
            "count": len(monthly_transactions),
            "month": now.strftime("%B %Y"),
            "by_category": by_category,
            "transactions": monthly_transactions
        }


class MonthlyExpensesSensor(MoneyAssistantSensor):
    """Sensor for monthly expenses."""
    
    _attr_name = "Monthly Expenses"
    _attr_icon = "mdi:calendar-month"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_monthly_expenses"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        now = date.today()
        current_month = now.month
        current_year = now.year
        
        monthly_total = sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
            if self._is_current_month(expense["date"], current_month, current_year)
        )
        
        return monthly_total
    
    def _is_current_month(self, date_str: str, month: int, year: int) -> bool:
        """Check if date is in current month."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.month == month and trans_date.year == year
        except (ValueError, AttributeError):
            return False
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        now = date.today()
        current_month = now.month
        current_year = now.year
        
        monthly_transactions = [
            expense
            for expense in self.coordinator.data.get("expenses", [])
            if self._is_current_month(expense["date"], current_month, current_year)
        ]
        
        # Group by category
        by_category = {}
        for expense in monthly_transactions:
            category = expense.get("category", "Other")
            by_category[category] = by_category.get(category, 0) + expense["amount"]
        
        return {
            "count": len(monthly_transactions),
            "month": now.strftime("%B %Y"),
            "by_category": by_category,
            "transactions": monthly_transactions
        }


class YearlyIncomeSensor(MoneyAssistantSensor):
    """Sensor for yearly income."""
    
    _attr_name = "Yearly Income"
    _attr_icon = "mdi:calendar"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_yearly_income"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        current_year = date.today().year
        
        yearly_total = sum(
            income["amount"]
            for income in self.coordinator.data.get("incomes", [])
            if self._is_current_year(income["date"], current_year)
        )
        
        return yearly_total
    
    def _is_current_year(self, date_str: str, year: int) -> bool:
        """Check if date is in current year."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.year == year
        except (ValueError, AttributeError):
            return False
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        current_year = date.today().year
        
        yearly_transactions = [
            income
            for income in self.coordinator.data.get("incomes", [])
            if self._is_current_year(income["date"], current_year)
        ]
        
        # Group by category
        by_category = {}
        for income in yearly_transactions:
            category = income.get("category", "Other")
            by_category[category] = by_category.get(category, 0) + income["amount"]
        
        return {
            "count": len(yearly_transactions),
            "year": str(current_year),
            "by_category": by_category,
            "transactions": yearly_transactions
        }


class YearlyExpensesSensor(MoneyAssistantSensor):
    """Sensor for yearly expenses."""
    
    _attr_name = "Yearly Expenses"
    _attr_icon = "mdi:calendar"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_yearly_expenses"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        current_year = date.today().year
        
        yearly_total = sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
            if self._is_current_year(expense["date"], current_year)
        )
        
        return yearly_total
    
    def _is_current_year(self, date_str: str, year: int) -> bool:
        """Check if date is in current year."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.year == year
        except (ValueError, AttributeError):
            return False
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        current_year = date.today().year
        
        yearly_transactions = [
            expense
            for expense in self.coordinator.data.get("expenses", [])
            if self._is_current_year(expense["date"], current_year)
        ]
        
        # Group by category
        by_category = {}
        for expense in yearly_transactions:
            category = expense.get("category", "Other")
            by_category[category] = by_category.get(category, 0) + expense["amount"]
        
        return {
            "count": len(yearly_transactions),
            "year": str(current_year),
            "by_category": by_category,
            "transactions": yearly_transactions
        }


class NetBalanceSensor(MoneyAssistantSensor):
    """Sensor for net balance (total income - total expenses)."""
    
    _attr_name = "Net Balance"
    _attr_icon = "mdi:scale-balance"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_net_balance"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        total_income = sum(
            income["amount"]
            for income in self.coordinator.data.get("incomes", [])
        )
        
        total_expenses = sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
        )
        
        return total_income - total_expenses


class MonthlyNetSensor(MoneyAssistantSensor):
    """Sensor for monthly net (income - expenses)."""
    
    _attr_name = "Monthly Net"
    _attr_icon = "mdi:cash-check"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_monthly_net"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        now = date.today()
        current_month = now.month
        current_year = now.year
        
        monthly_income = sum(
            income["amount"]
            for income in self.coordinator.data.get("incomes", [])
            if self._is_current_month(income["date"], current_month, current_year)
        )
        
        monthly_expenses = sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
            if self._is_current_month(expense["date"], current_month, current_year)
        )
        
        return monthly_income - monthly_expenses
    
    def _is_current_month(self, date_str: str, month: int, year: int) -> bool:
        """Check if date is in current month."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.month == month and trans_date.year == year
        except (ValueError, AttributeError):
            return False


class YearlyNetSensor(MoneyAssistantSensor):
    """Sensor for yearly net (income - expenses)."""
    
    _attr_name = "Yearly Net"
    _attr_icon = "mdi:cash-check"
    _attr_native_unit_of_measurement = CURRENCY_DOLLAR
    _attr_state_class = SensorStateClass.TOTAL
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_yearly_net"
    
    @property
    def native_value(self) -> float:
        """Return the state of the sensor."""
        current_year = date.today().year
        
        yearly_income = sum(
            income["amount"]
            for income in self.coordinator.data.get("incomes", [])
            if self._is_current_year(income["date"], current_year)
        )
        
        yearly_expenses = sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
            if self._is_current_year(expense["date"], current_year)
        )
        
        return yearly_income - yearly_expenses
    
    def _is_current_year(self, date_str: str, year: int) -> bool:
        """Check if date is in current year."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.year == year
        except (ValueError, AttributeError):
            return False


class BudgetSensor(MoneyAssistantSensor):
    """Sensor for individual budget tracking."""
    
    def __init__(self, coordinator, entry: ConfigEntry, budget: dict) -> None:
        """Initialize the budget sensor."""
        super().__init__(coordinator, entry)
        self._budget = budget
        self._attr_icon = "mdi:wallet"
        self._attr_native_unit_of_measurement = CURRENCY_DOLLAR
    
    @property
    def name(self) -> str:
        """Return the name of the sensor."""
        return f"Budget {self._budget['category']}"
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_budget_{self._budget['id']}"
    
    @property
    def native_value(self) -> float:
        """Return remaining budget."""
        now = date.today()
        current_month = now.month
        current_year = now.year
        
        # Calculate spent in this category
        spent = sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
            if expense.get("budget") == self._budget["category"]
            and self._is_current_month(expense["date"], current_month, current_year)
        )
        
        budget_amount = self._budget.get("monthly_amount", 0)
        
        return budget_amount - spent
    
    def _is_current_month(self, date_str: str, month: int, year: int) -> bool:
        """Check if date is in current month."""
        try:
            trans_date = datetime.fromisoformat(date_str).date()
            return trans_date.month == month and trans_date.year == year
        except (ValueError, AttributeError):
            return False
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        now = date.today()
        current_month = now.month
        current_year = now.year
        
        spent = sum(
            expense["amount"]
            for expense in self.coordinator.data.get("expenses", [])
            if expense.get("budget") == self._budget["category"]
            and self._is_current_month(expense["date"], current_month, current_year)
        )
        
        budget_amount = self._budget.get("monthly_amount", 0)
        percentage_used = (spent / budget_amount * 100) if budget_amount > 0 else 0
        
        # Determine warning level
        warning_level = "normal"
        if percentage_used >= 100:
            warning_level = "exceeded"
        elif percentage_used >= 90:
            warning_level = "critical"
        elif percentage_used >= 75:
            warning_level = "warning"
        
        return {
            "category": self._budget["category"],
            "budget_amount": budget_amount,
            "spent": spent,
            "remaining": budget_amount - spent,
            "percentage_used": round(percentage_used, 2),
            "warning_level": warning_level,
            "monthly_budget": self._budget.get("monthly_amount", 0),
            "yearly_budget": self._budget.get("yearly_amount", 0),
            "description": self._budget.get("description", ""),
        }


class BankAccountSensor(MoneyAssistantSensor):
    """Sensor for individual bank account balance."""
    
    def __init__(self, coordinator, entry: ConfigEntry, account: dict) -> None:
        """Initialize the bank account sensor."""
        super().__init__(coordinator, entry)
        self._account = account
        self._attr_icon = "mdi:bank"
        self._attr_native_unit_of_measurement = CURRENCY_DOLLAR
    
    @property
    def name(self) -> str:
        """Return the name of the sensor."""
        return f"Account {self._account['name']}"
    
    @property
    def unique_id(self) -> str:
        """Return unique ID."""
        return f"{self._entry.entry_id}_account_{self._account['id']}"
    
    @property
    def native_value(self) -> float:
        """Return account balance."""
        initial_balance = self._account.get("initial_balance", 0)
        
        # Calculate income for this account
        income = sum(
            trans["amount"]
            for trans in self.coordinator.data.get("incomes", [])
            if trans.get("bank_account") == self._account["name"]
        )
        
        # Calculate expenses for this account
        expenses = sum(
            trans["amount"]
            for trans in self.coordinator.data.get("expenses", [])
            if trans.get("bank_account") == self._account["name"]
        )
        
        return initial_balance + income - expenses
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        initial_balance = self._account.get("initial_balance", 0)
        
        income = sum(
            trans["amount"]
            for trans in self.coordinator.data.get("incomes", [])
            if trans.get("bank_account") == self._account["name"]
        )
        
        expenses = sum(
            trans["amount"]
            for trans in self.coordinator.data.get("expenses", [])
            if trans.get("bank_account") == self._account["name"]
        )
        
        return {
            "account_name": self._account["name"],
            "account_type": self._account.get("type", "Checking"),
            "initial_balance": initial_balance,
            "total_income": income,
            "total_expenses": expenses,
            "current_balance": initial_balance + income - expenses,
        }
