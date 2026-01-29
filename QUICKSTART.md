# Money Assistant - Quick Start Guide

## Installation Steps

1. **Copy the integration to Home Assistant**
   ```
   Copy the 'custom_components/money_assistant' folder to:
   /config/custom_components/money_assistant
   ```

2. **Restart Home Assistant**
   - Go to Developer Tools → Restart
   - Or restart from the command line

3. **Add the Integration**
   - Go to Settings → Devices & Services
   - Click "+ Add Integration"
   - Search for "Money Assistant"
   - Click to install

4. **Configure**
   - Enter a name (e.g., "My Finances")
   - Click Submit

## Quick Setup Example

### Step 1: Add a Bank Account
```yaml
service: money_assistant.add_bank_account
data:
  account_name: "Main Checking"
  account_type: "Checking"
  initial_balance: 2000.00
```

### Step 2: Create Budgets
```yaml
# Groceries Budget
service: money_assistant.add_budget
data:
  category: "Groceries"
  monthly_amount: 500.00
  yearly_amount: 6000.00
  description: "Monthly grocery budget"

# Entertainment Budget
service: money_assistant.add_budget
data:
  category: "Entertainment"
  monthly_amount: 200.00
  yearly_amount: 2400.00
  description: "Fun money"
```

### Step 3: Add Income
```yaml
service: money_assistant.add_income
data:
  amount: 3500.00
  category: "Salary"
  description: "Monthly salary"
  date: "2026-01-29"
  bank_account: "Main Checking"
```

### Step 4: Add Expenses
```yaml
service: money_assistant.add_expense
data:
  amount: 125.50
  category: "Groceries"
  description: "Weekly shopping"
  date: "2026-01-29"
  bank_account: "Main Checking"
  budget: "Groceries"
```

## View Your Dashboard

Add these sensors to your dashboard:

```yaml
type: entities
title: Financial Overview
entities:
  - entity: sensor.monthly_income
    name: Monthly Income
  - entity: sensor.monthly_expenses
    name: Monthly Expenses
  - entity: sensor.monthly_net
    name: Monthly Net
  - type: divider
  - entity: sensor.budget_groceries
    name: Groceries Budget
  - entity: sensor.budget_entertainment
    name: Entertainment Budget
  - type: divider
  - entity: sensor.account_main_checking
    name: Checking Account
```

## Enable Budget Warnings

Budget warnings are automatically enabled! You'll receive notifications when:
- 75% of budget used (Warning)
- 90% of budget used (Critical)
- 100% of budget exceeded (Alert)

## Next Steps

1. **Set up recurring transactions** using automations
2. **Create custom dashboards** with charts
3. **Build automations** based on budget warnings
4. **Track your spending** patterns over time

## Getting Transaction IDs

To update or delete transactions, you need the transaction ID. You can find it in:
- Sensor attributes (Developer Tools → States)
- Or note it when you create the transaction

Example - View all expenses:
```
Developer Tools → States → sensor.total_expenses → Attributes → transactions
```

## Common Use Cases

### Monthly Rent Payment Automation
```yaml
automation:
  - alias: "Auto Add Rent Payment"
    trigger:
      - platform: time
        at: "00:01:00"
    condition:
      - condition: template
        value_template: "{{ now().day == 1 }}"
    action:
      - service: money_assistant.add_expense
        data:
          amount: 1200.00
          category: "Housing"
          description: "Monthly rent"
          bank_account: "Main Checking"
```

### Voice Command to Add Expense
Use with Assist or Alexa/Google Home:
```yaml
script:
  add_quick_expense:
    alias: "Quick Add Expense"
    fields:
      amount:
        description: "Amount"
      category:
        description: "Category"
    sequence:
      - service: money_assistant.add_expense
        data:
          amount: "{{ amount }}"
          category: "{{ category }}"
          bank_account: "Main Checking"
```

## Troubleshooting

### Integration not showing up?
- Check that files are in `/config/custom_components/money_assistant/`
- Restart Home Assistant
- Check logs for errors: Settings → System → Logs

### Sensors not updating?
- The sensors update automatically when transactions are added
- Force update: Reload the integration

### Lost transaction IDs?
- Check sensor attributes in Developer Tools → States
- All transactions are stored with their IDs

## Support

For more examples and advanced usage, see:
- [README.md](README.md) - Full documentation
- [examples.yaml](examples.yaml) - Automation examples

Happy budgeting! 💰
