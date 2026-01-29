# Money Assistant for Home Assistant

A comprehensive personal finance management integration for Home Assistant that helps you track income, expenses, budgets, and bank accounts with smart budget monitoring and warnings.

## Features

- ✅ **Multiple Income Sources** - Track all your income with categories, descriptions, dates, and bank accounts
- 💸 **Expense Tracking** - Monitor expenses across multiple categories with detailed information
- 📊 **Budget Management** - Create custom budgets with monthly and yearly allocations
- 🏦 **Bank Account Tracking** - Manage multiple bank accounts and monitor balances
- 📈 **Monthly & Yearly Overviews** - Automatic calculation of income and expenses
- ⚠️ **Smart Budget Warnings** - Get notifications when approaching or exceeding budget limits
- 💾 **Secure Storage** - All data stored securely in Home Assistant's database
- 🔔 **Automation Ready** - Fire events for custom automations
- 🎨 **Custom Dashboard Panel** - Beautiful sidebar interface for managing all your finances
- 📱 **Mobile Friendly** - Responsive design works on all devices

## Installation

### HACS (Recommended)
1. Open HACS in Home Assistant
2. Click on "Integrations"
3. Click the three dots in the top right corner
4. Select "Custom repositories"
5. Add this repository URL and select "Integration" as the category
6. Click "Install"
7. Restart Home Assistant

### Manual Installation
1. Copy the `custom_components/money_assistant` folder to your Home Assistant `custom_components` directory
2. Restart Home Assistant
3. Go to Settings → Devices & Services → Add Integration
4. Search for "Money Assistant" and follow the setup process

## Configuration

After installation:
1. Go to **Settings** → **Devices & Services**
2. Click **+ Add Integration**
3. Search for **Money Assistant**
4. Follow the configuration steps
5. **Money Assistant** will appear in your sidebar!

## Using the Dashboard Panel

Money Assistant adds a custom panel to your Home Assistant sidebar (left menu). Click **Money Assistant** to access the dashboard.

### Dashboard Features

**Overview Tab:**
- Real-time summary cards showing monthly net, yearly net, and total balance
- Monthly income vs expenses breakdown
- Budget usage overview with visual progress bars
- Recent transactions list
- Account balances at a glance

**Transactions Tab:**
- Add income and expenses with detailed categorization
- View all transactions in a sortable table
- Filter by income or expenses
- Delete individual transactions
- Link transactions to budgets and bank accounts

**Budgets Tab:**
- Create and manage budgets
- Visual progress bars showing budget usage
- Color-coded warnings (green → orange → red)
- Monthly and yearly budget tracking
- Delete budgets when no longer needed

**Accounts Tab:**
- Add multiple bank accounts
- Track different account types (Checking, Savings, Credit Card, etc.)
- View current balances calculated from transactions
- Monitor account activity

## Services

### Income Management

#### `money_assistant.add_income`
Add a new income transaction.

```yaml
service: money_assistant.add_income
data:
  amount: 3500.00
  category: "Salary"
  description: "Monthly salary payment"
  date: "2026-01-29"
  bank_account: "Main Checking"
  budget: "Monthly Income"
```

#### `money_assistant.update_income`
Update an existing income transaction.

```yaml
service: money_assistant.update_income
data:
  transaction_id: 1706486400.123456
  amount: 3600.00
  description: "Updated salary amount"
```

#### `money_assistant.delete_income`
Delete an income transaction.

```yaml
service: money_assistant.delete_income
data:
  transaction_id: 1706486400.123456
```

### Expense Management

#### `money_assistant.add_expense`
Add a new expense transaction.

```yaml
service: money_assistant.add_expense
data:
  amount: 125.50
  category: "Groceries"
  description: "Weekly grocery shopping"
  date: "2026-01-29"
  bank_account: "Main Checking"
  budget: "Groceries"
```

#### `money_assistant.update_expense`
Update an existing expense transaction.

```yaml
service: money_assistant.update_expense
data:
  transaction_id: 1706486400.123456
  amount: 135.50
  description: "Updated grocery amount"
```

#### `money_assistant.delete_expense`
Delete an expense transaction.

```yaml
service: money_assistant.delete_expense
data:
  transaction_id: 1706486400.123456
```

### Budget Management

#### `money_assistant.add_budget`
Create a new budget.

```yaml
service: money_assistant.add_budget
data:
  category: "Groceries"
  monthly_amount: 500.00
  yearly_amount: 6000.00
  description: "Monthly grocery budget"
```

#### `money_assistant.update_budget`
Update an existing budget.

```yaml
service: money_assistant.update_budget
data:
  budget_id: 1706486400.123456
  monthly_amount: 550.00
  yearly_amount: 6600.00
```

#### `money_assistant.delete_budget`
Delete a budget.

```yaml
service: money_assistant.delete_budget
data:
  budget_id: 1706486400.123456
```

### Bank Account Management

#### `money_assistant.add_bank_account`
Add a new bank account.

```yaml
service: money_assistant.add_bank_account
data:
  account_name: "Main Checking"
  account_type: "Checking"
  initial_balance: 5000.00
```

## Sensors

The integration automatically creates the following sensors:

### Overview Sensors
- `sensor.total_income` - Total of all income transactions
- `sensor.total_expenses` - Total of all expense transactions
- `sensor.net_balance` - Net balance (income - expenses)

### Monthly Sensors
- `sensor.monthly_income` - Current month's income
- `sensor.monthly_expenses` - Current month's expenses
- `sensor.monthly_net` - Current month's net (income - expenses)

### Yearly Sensors
- `sensor.yearly_income` - Current year's income
- `sensor.yearly_expenses` - Current year's expenses
- `sensor.yearly_net` - Current year's net (income - expenses)

### Budget Sensors
For each budget you create, a sensor is automatically generated:
- `sensor.budget_[category]` - Shows remaining budget for the category
  - Attributes include: spent, remaining, percentage_used, warning_level

### Bank Account Sensors
For each bank account, a sensor is automatically generated:
- `sensor.account_[name]` - Shows current account balance
  - Attributes include: initial_balance, total_income, total_expenses

## Budget Warnings

The integration monitors your budgets hourly and sends notifications at these thresholds:

- 📊 **75% Used** - Warning level
- ⚠️ **90% Used** - Critical level
- 🚨 **100% Exceeded** - Budget exceeded

Warnings appear as:
1. **Persistent Notifications** in Home Assistant
2. **Events** for automation (`money_assistant_budget_warning`)

### Example Automation for Budget Warnings

```yaml
automation:
  - alias: "Budget Warning Notification"
    trigger:
      - platform: event
        event_type: money_assistant_budget_warning
    condition:
      - condition: template
        value_template: "{{ trigger.event.data.level == 'critical' }}"
    action:
      - service: notify.mobile_app
        data:
          title: "Budget Alert!"
          message: >
            {{ trigger.event.data.category }} budget is at 
            {{ trigger.event.data.percentage }}%!
            Spent: ${{ trigger.event.data.spent }}
            Budget: ${{ trigger.event.data.budget }}
```

## Categories

### Income Categories
- Salary
- Freelance
- Investment
- Business
- Bonus
- Gift
- Other

### Expense Categories
- Housing
- Utilities
- Groceries
- Transportation
- Healthcare
- Insurance
- Entertainment
- Dining
- Shopping
- Education
- Travel
- Personal Care
- Subscriptions
- Debt Payment
- Savings
- Investment
- Other

### Account Types
- Checking
- Savings
- Credit Card
- Cash
- Investment
- Other

## Lovelace Dashboard Example

```yaml
type: vertical-stack
cards:
  - type: entities
    title: Monthly Overview
    entities:
      - sensor.monthly_income
      - sensor.monthly_expenses
      - sensor.monthly_net
  
  - type: entities
    title: Budgets
    entities:
      - sensor.budget_groceries
      - sensor.budget_dining
      - sensor.budget_entertainment
  
  - type: entities
    title: Bank Accounts
    entities:
      - sensor.account_main_checking
      - sensor.account_savings
  
  - type: custom:apexcharts-card
    header:
      title: Income vs Expenses
    series:
      - entity: sensor.monthly_income
        name: Income
      - entity: sensor.monthly_expenses
        name: Expenses
```

## Data Storage

All data is stored securely in Home Assistant's internal storage using the Storage Helper. The data persists across restarts and is automatically backed up with your Home Assistant configuration.

Storage location: `.storage/money_assistant.storage`

## Support

For issues, feature requests, or questions:
- GitHub Issues: https://github.com/moneyassistant/money_assistant/issues

## License

MIT License - see LICENSE file for details

## Credits

Developed with inspiration from quality Home Assistant integrations like [Beatify](https://github.com/mholzi/beatify).
