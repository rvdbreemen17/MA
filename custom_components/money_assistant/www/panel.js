// Money Assistant Panel JavaScript

// State
let currentData = {
    incomes: [],
    expenses: [],
    budgets: [],
    bank_accounts: []
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', async function() {
    await loadData();
    setupTabs();
    setupForms();
    setupFilters();
    renderAll();
    
    // Set default date to today
    document.querySelectorAll('input[type="date"]').forEach(input => {
        if (!input.value) {
            input.value = new Date().toISOString().split('T')[0];
        }
    });
});

// Tab Management
function setupTabs() {
    const tabs = document.querySelectorAll('.tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            const tabName = this.dataset.tab;
            showTab(tabName);
        });
    });
}

function showTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.tab === tabName);
    });
    
    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.toggle('active', content.id === tabName + '-tab');
    });
}

// Load Data from Home Assistant
async function loadData() {
    try {
        const response = await fetch('/api/states');
        const states = await response.json();
        
        // Find Money Assistant sensors
        const totalIncome = states.find(s => s.entity_id.includes('total_income'));
        const totalExpenses = states.find(s => s.entity_id.includes('total_expenses'));
        
        if (totalIncome && totalIncome.attributes.transactions) {
            currentData.incomes = totalIncome.attributes.transactions;
        }
        
        if (totalExpenses && totalExpenses.attributes.transactions) {
            currentData.expenses = totalExpenses.attributes.transactions;
        }
        
        // Get budgets and accounts from sensor attributes
        states.forEach(state => {
            if (state.entity_id.includes('budget_') && state.attributes.category) {
                const existing = currentData.budgets.find(b => b.category === state.attributes.category);
                if (!existing) {
                    currentData.budgets.push({
                        id: state.attributes.budget_id || Date.now(),
                        category: state.attributes.category,
                        monthly_amount: state.attributes.monthly_budget || 0,
                        yearly_amount: state.attributes.yearly_budget || 0,
                        description: state.attributes.description || ''
                    });
                }
            }
            
            if (state.entity_id.includes('account_') && state.attributes.account_name) {
                const existing = currentData.bank_accounts.find(a => a.name === state.attributes.account_name);
                if (!existing) {
                    currentData.bank_accounts.push({
                        id: Date.now(),
                        name: state.attributes.account_name,
                        type: state.attributes.account_type || 'Checking',
                        initial_balance: state.attributes.initial_balance || 0,
                        current_balance: parseFloat(state.state) || 0
                    });
                }
            }
        });
        
    } catch (error) {
        console.error('Error loading data:', error);
    }
}

// Call Home Assistant Services
async function callService(service, data) {
    try {
        const response = await fetch('/api/services/money_assistant/' + service, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            throw new Error('Service call failed');
        }
        
        // Reload data and re-render
        await new Promise(resolve => setTimeout(resolve, 500)); // Wait for state update
        await loadData();
        renderAll();
        
        return true;
    } catch (error) {
        console.error('Error calling service:', error);
        alert('Error: ' + error.message);
        return false;
    }
}

// Setup Forms
function setupForms() {
    // Income Form
    document.getElementById('income-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        const data = {
            amount: parseFloat(formData.get('amount')),
            category: formData.get('category'),
            description: formData.get('description') || '',
            date: formData.get('date') || new Date().toISOString().split('T')[0],
            bank_account: formData.get('bank_account') || ''
        };
        
        const success = await callService('add_income', data);
        if (success) {
            closeModal('income-modal');
            this.reset();
        }
    });
    
    // Expense Form
    document.getElementById('expense-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        const data = {
            amount: parseFloat(formData.get('amount')),
            category: formData.get('category'),
            description: formData.get('description') || '',
            date: formData.get('date') || new Date().toISOString().split('T')[0],
            bank_account: formData.get('bank_account') || '',
            budget: formData.get('budget') || ''
        };
        
        const success = await callService('add_expense', data);
        if (success) {
            closeModal('expense-modal');
            this.reset();
        }
    });
    
    // Budget Form
    document.getElementById('budget-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        const data = {
            category: formData.get('category'),
            monthly_amount: parseFloat(formData.get('monthly_amount')) || 0,
            yearly_amount: parseFloat(formData.get('yearly_amount')) || 0,
            description: formData.get('description') || ''
        };
        
        const success = await callService('add_budget', data);
        if (success) {
            closeModal('budget-modal');
            this.reset();
        }
    });
    
    // Account Form
    document.getElementById('account-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        const data = {
            account_name: formData.get('account_name'),
            account_type: formData.get('account_type'),
            initial_balance: parseFloat(formData.get('initial_balance')) || 0
        };
        
        const success = await callService('add_bank_account', data);
        if (success) {
            closeModal('account-modal');
            this.reset();
        }
    });
}

// Setup Filters
function setupFilters() {
    document.getElementById('transaction-filter').addEventListener('change', function() {
        renderTransactionsTable();
    });
}

// Modal Management
function showAddIncomeModal() {
    updateAccountSelects();
    document.getElementById('income-modal').classList.add('active');
}

function showAddExpenseModal() {
    updateAccountSelects();
    updateBudgetSelect();
    document.getElementById('expense-modal').classList.add('active');
}

function showAddBudgetModal() {
    document.getElementById('budget-modal').classList.add('active');
}

function showAddAccountModal() {
    document.getElementById('account-modal').classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// Update Selects
function updateAccountSelects() {
    const selects = [
        document.getElementById('income-account-select'),
        document.getElementById('expense-account-select')
    ];
    
    selects.forEach(select => {
        select.innerHTML = '<option value="">Select account</option>';
        currentData.bank_accounts.forEach(account => {
            const option = document.createElement('option');
            option.value = account.name;
            option.textContent = account.name;
            select.appendChild(option);
        });
    });
}

function updateBudgetSelect() {
    const select = document.getElementById('expense-budget-select');
    select.innerHTML = '<option value="">Select budget</option>';
    
    currentData.budgets.forEach(budget => {
        const option = document.createElement('option');
        option.value = budget.category;
        option.textContent = budget.category;
        select.appendChild(option);
    });
}

// Render Functions
function renderAll() {
    renderHeaderStats();
    renderMonthlySummary();
    renderBudgetOverview();
    renderRecentTransactions();
    renderAccountBalances();
    renderTransactionsTable();
    renderBudgetsGrid();
    renderAccountsGrid();
}

function renderHeaderStats() {
    const monthlyNet = calculateMonthlyNet();
    const yearlyNet = calculateYearlyNet();
    const totalBalance = calculateTotalBalance();
    
    document.getElementById('monthly-net').textContent = formatCurrency(monthlyNet);
    document.getElementById('yearly-net').textContent = formatCurrency(yearlyNet);
    document.getElementById('total-balance').textContent = formatCurrency(totalBalance);
}

function renderMonthlySummary() {
    const monthly = getMonthlyData();
    
    document.getElementById('monthly-income').textContent = formatCurrency(monthly.income);
    document.getElementById('monthly-expenses').textContent = formatCurrency(monthly.expenses);
    document.getElementById('monthly-net-detail').textContent = formatCurrency(monthly.net);
}

function renderBudgetOverview() {
    const container = document.getElementById('budget-list');
    
    if (currentData.budgets.length === 0) {
        container.innerHTML = '<p class="empty-state">No budgets created yet</p>';
        return;
    }
    
    container.innerHTML = '';
    const monthly = getCurrentMonthTransactions();
    
    currentData.budgets.forEach(budget => {
        const spent = monthly.expenses
            .filter(e => e.budget === budget.category)
            .reduce((sum, e) => sum + e.amount, 0);
        
        const percentage = budget.monthly_amount > 0 ? (spent / budget.monthly_amount * 100) : 0;
        const progressClass = percentage >= 100 ? 'danger' : percentage >= 75 ? 'warning' : '';
        
        const item = document.createElement('div');
        item.className = 'budget-item';
        item.innerHTML = `
            <div class="budget-header">
                <span class="budget-name">${budget.category}</span>
                <span>${formatCurrency(spent)} / ${formatCurrency(budget.monthly_amount)}</span>
            </div>
            <div class="budget-progress">
                <div class="budget-progress-bar ${progressClass}" style="width: ${Math.min(percentage, 100)}%"></div>
            </div>
            <div class="budget-details">
                <span>${percentage.toFixed(1)}% used</span>
                <span>Remaining: ${formatCurrency(budget.monthly_amount - spent)}</span>
            </div>
        `;
        container.appendChild(item);
    });
}

function renderRecentTransactions() {
    const container = document.getElementById('recent-transactions');
    const allTransactions = [...currentData.incomes.map(t => ({...t, type: 'income'})), 
                             ...currentData.expenses.map(t => ({...t, type: 'expense'}))];
    
    if (allTransactions.length === 0) {
        container.innerHTML = '<p class="empty-state">No transactions yet</p>';
        return;
    }
    
    // Sort by date and get last 5
    allTransactions.sort((a, b) => new Date(b.date) - new Date(a.date));
    const recent = allTransactions.slice(0, 5);
    
    container.innerHTML = '';
    recent.forEach(transaction => {
        const item = document.createElement('div');
        item.className = 'transaction-item';
        item.innerHTML = `
            <div class="transaction-info">
                <div class="transaction-category">${transaction.category}</div>
                <div class="transaction-description">${transaction.description || 'No description'}</div>
            </div>
            <div class="transaction-amount ${transaction.type}">
                ${transaction.type === 'income' ? '+' : '-'}${formatCurrency(transaction.amount)}
            </div>
        `;
        container.appendChild(item);
    });
}

function renderAccountBalances() {
    const container = document.getElementById('account-balances');
    
    if (currentData.bank_accounts.length === 0) {
        container.innerHTML = '<p class="empty-state">No accounts added yet</p>';
        return;
    }
    
    container.innerHTML = '';
    currentData.bank_accounts.forEach(account => {
        const balance = calculateAccountBalance(account);
        
        const item = document.createElement('div');
        item.className = 'account-item';
        item.innerHTML = `
            <div>
                <div class="account-name">${account.name}</div>
                <div class="account-type">${account.type}</div>
            </div>
            <div class="account-balance">${formatCurrency(balance)}</div>
        `;
        container.appendChild(item);
    });
}

function renderTransactionsTable() {
    const tbody = document.getElementById('transactions-tbody');
    const filter = document.getElementById('transaction-filter').value;
    
    let transactions = [];
    
    if (filter === 'all' || filter === 'income') {
        transactions.push(...currentData.incomes.map(t => ({...t, type: 'income'})));
    }
    
    if (filter === 'all' || filter === 'expense') {
        transactions.push(...currentData.expenses.map(t => ({...t, type: 'expense'})));
    }
    
    if (transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="empty-state">No transactions to display</td></tr>';
        return;
    }
    
    transactions.sort((a, b) => new Date(b.date) - new Date(a.date));
    
    tbody.innerHTML = '';
    transactions.forEach(transaction => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${formatDate(transaction.date)}</td>
            <td><span class="badge ${transaction.type}">${transaction.type}</span></td>
            <td>${transaction.category}</td>
            <td>${transaction.description || '-'}</td>
            <td>${transaction.bank_account || '-'}</td>
            <td class="${transaction.type}">${transaction.type === 'income' ? '+' : '-'}${formatCurrency(transaction.amount)}</td>
            <td>
                <button class="btn btn-small btn-danger" onclick="deleteTransaction('${transaction.type}', ${transaction.id})">Delete</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function renderBudgetsGrid() {
    const container = document.getElementById('budgets-grid');
    
    if (currentData.budgets.length === 0) {
        container.innerHTML = '<p class="empty-state">No budgets created yet</p>';
        return;
    }
    
    container.innerHTML = '';
    const monthly = getCurrentMonthTransactions();
    
    currentData.budgets.forEach(budget => {
        const spent = monthly.expenses
            .filter(e => e.budget === budget.category)
            .reduce((sum, e) => sum + e.amount, 0);
        
        const percentage = budget.monthly_amount > 0 ? (spent / budget.monthly_amount * 100) : 0;
        const progressClass = percentage >= 100 ? 'danger' : percentage >= 75 ? 'warning' : '';
        
        const card = document.createElement('div');
        card.className = 'budget-card';
        card.innerHTML = `
            <div class="budget-card-header">
                <div class="budget-card-title">${budget.category}</div>
                <div class="budget-card-amount">${formatCurrency(budget.monthly_amount)}/mo</div>
            </div>
            <div class="budget-card-progress">
                <div class="budget-progress">
                    <div class="budget-progress-bar ${progressClass}" style="width: ${Math.min(percentage, 100)}%"></div>
                </div>
            </div>
            <div class="budget-card-stats">
                <span>Spent: ${formatCurrency(spent)}</span>
                <span>Remaining: ${formatCurrency(budget.monthly_amount - spent)}</span>
            </div>
            ${budget.description ? `<p style="margin-top: 8px; font-size: 12px; color: var(--text-secondary);">${budget.description}</p>` : ''}
            <button class="btn btn-small btn-danger" style="margin-top: 12px; width: 100%;" onclick="deleteBudget(${budget.id})">Delete Budget</button>
        `;
        container.appendChild(card);
    });
}

function renderAccountsGrid() {
    const container = document.getElementById('accounts-grid');
    
    if (currentData.bank_accounts.length === 0) {
        container.innerHTML = '<p class="empty-state">No accounts added yet</p>';
        return;
    }
    
    container.innerHTML = '';
    currentData.bank_accounts.forEach(account => {
        const balance = calculateAccountBalance(account);
        
        const card = document.createElement('div');
        card.className = 'account-card';
        card.innerHTML = `
            <div class="account-card-header">
                <div class="account-card-name">${account.name}</div>
                <div class="account-card-type">${account.type}</div>
            </div>
            <div class="account-card-balance">${formatCurrency(balance)}</div>
            <div style="margin-top: 12px; font-size: 12px; color: var(--text-secondary);">
                Initial Balance: ${formatCurrency(account.initial_balance)}
            </div>
        `;
        container.appendChild(card);
    });
}

// Delete Functions
async function deleteTransaction(type, id) {
    if (!confirm('Are you sure you want to delete this transaction?')) {
        return;
    }
    
    const service = type === 'income' ? 'delete_income' : 'delete_expense';
    await callService(service, { transaction_id: id });
}

async function deleteBudget(id) {
    if (!confirm('Are you sure you want to delete this budget?')) {
        return;
    }
    
    await callService('delete_budget', { budget_id: id });
}

// Calculation Functions
function getMonthlyData() {
    const now = new Date();
    const currentMonth = now.getMonth();
    const currentYear = now.getFullYear();
    
    const monthlyIncome = currentData.incomes
        .filter(t => {
            const date = new Date(t.date);
            return date.getMonth() === currentMonth && date.getFullYear() === currentYear;
        })
        .reduce((sum, t) => sum + t.amount, 0);
    
    const monthlyExpenses = currentData.expenses
        .filter(t => {
            const date = new Date(t.date);
            return date.getMonth() === currentMonth && date.getFullYear() === currentYear;
        })
        .reduce((sum, t) => sum + t.amount, 0);
    
    return {
        income: monthlyIncome,
        expenses: monthlyExpenses,
        net: monthlyIncome - monthlyExpenses
    };
}

function getCurrentMonthTransactions() {
    const now = new Date();
    const currentMonth = now.getMonth();
    const currentYear = now.getFullYear();
    
    return {
        incomes: currentData.incomes.filter(t => {
            const date = new Date(t.date);
            return date.getMonth() === currentMonth && date.getFullYear() === currentYear;
        }),
        expenses: currentData.expenses.filter(t => {
            const date = new Date(t.date);
            return date.getMonth() === currentMonth && date.getFullYear() === currentYear;
        })
    };
}

function calculateMonthlyNet() {
    const monthly = getMonthlyData();
    return monthly.net;
}

function calculateYearlyNet() {
    const now = new Date();
    const currentYear = now.getFullYear();
    
    const yearlyIncome = currentData.incomes
        .filter(t => new Date(t.date).getFullYear() === currentYear)
        .reduce((sum, t) => sum + t.amount, 0);
    
    const yearlyExpenses = currentData.expenses
        .filter(t => new Date(t.date).getFullYear() === currentYear)
        .reduce((sum, t) => sum + t.amount, 0);
    
    return yearlyIncome - yearlyExpenses;
}

function calculateTotalBalance() {
    const totalIncome = currentData.incomes.reduce((sum, t) => sum + t.amount, 0);
    const totalExpenses = currentData.expenses.reduce((sum, t) => sum + t.amount, 0);
    return totalIncome - totalExpenses;
}

function calculateAccountBalance(account) {
    const accountIncome = currentData.incomes
        .filter(t => t.bank_account === account.name)
        .reduce((sum, t) => sum + t.amount, 0);
    
    const accountExpenses = currentData.expenses
        .filter(t => t.bank_account === account.name)
        .reduce((sum, t) => sum + t.amount, 0);
    
    return account.initial_balance + accountIncome - accountExpenses;
}

// Utility Functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    }).format(date);
}

// Auto-refresh every 30 seconds
setInterval(async () => {
    await loadData();
    renderAll();
}, 30000);
