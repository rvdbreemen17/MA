"""Constants for the Money Assistant integration."""

DOMAIN = "money_assistant"

# Configuration
CONF_NAME = "name"

# Default values
DEFAULT_NAME = "Money Assistant"

# Services
SERVICE_ADD_INCOME = "add_income"
SERVICE_ADD_EXPENSE = "add_expense"
SERVICE_ADD_BUDGET = "add_budget"
SERVICE_ADD_BANK_ACCOUNT = "add_bank_account"
SERVICE_UPDATE_INCOME = "update_income"
SERVICE_UPDATE_EXPENSE = "update_expense"
SERVICE_UPDATE_BUDGET = "update_budget"
SERVICE_DELETE_INCOME = "delete_income"
SERVICE_DELETE_EXPENSE = "delete_expense"
SERVICE_DELETE_BUDGET = "delete_budget"

# Service attributes
ATTR_TRANSACTION_ID = "transaction_id"
ATTR_BUDGET_ID = "budget_id"
ATTR_AMOUNT = "amount"
ATTR_CATEGORY = "category"
ATTR_DESCRIPTION = "description"
ATTR_DATE = "date"
ATTR_BANK_ACCOUNT = "bank_account"
ATTR_BUDGET = "budget"
ATTR_MONTHLY_AMOUNT = "monthly_amount"
ATTR_YEARLY_AMOUNT = "yearly_amount"
ATTR_ACCOUNT_NAME = "account_name"
ATTR_ACCOUNT_TYPE = "account_type"
ATTR_INITIAL_BALANCE = "initial_balance"

# Categories
INCOME_CATEGORIES = [
    "Salary",
    "Freelance",
    "Investment",
    "Business",
    "Bonus",
    "Gift",
    "Other"
]

EXPENSE_CATEGORIES = [
    "Housing",
    "Utilities",
    "Groceries",
    "Transportation",
    "Healthcare",
    "Insurance",
    "Entertainment",
    "Dining",
    "Shopping",
    "Education",
    "Travel",
    "Personal Care",
    "Subscriptions",
    "Debt Payment",
    "Savings",
    "Investment",
    "Other"
]

ACCOUNT_TYPES = [
    "Checking",
    "Savings",
    "Credit Card",
    "Cash",
    "Investment",
    "Other"
]

# Storage
STORAGE_VERSION = 1
STORAGE_KEY = "money_assistant.storage"
