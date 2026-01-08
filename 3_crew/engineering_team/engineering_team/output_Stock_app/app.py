import gradio as gr
from accounts import Account, get_share_price

# Global account instance (single user)
account = None

def create_account(initial_deposit):
    global account
    try:
        initial_deposit = float(initial_deposit)
        if initial_deposit < 0:
            return "Error: Initial deposit must be positive"
        account = Account(initial_deposit)
        return f"Account created successfully with initial deposit: ${initial_deposit:.2f}"
    except ValueError:
        return "Error: Invalid amount"

def deposit_funds(amount):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        amount = float(amount)
        if amount <= 0:
            return "Error: Deposit amount must be positive"
        account.deposit(amount)
        return f"Deposited ${amount:.2f}. New balance: ${account.balance:.2f}"
    except ValueError:
        return "Error: Invalid amount"

def withdraw_funds(amount):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        amount = float(amount)
        if amount <= 0:
            return "Error: Withdrawal amount must be positive"
        success = account.withdraw(amount)
        if success:
            return f"Withdrew ${amount:.2f}. New balance: ${account.balance:.2f}"
        else:
            return f"Error: Insufficient funds. Current balance: ${account.balance:.2f}"
    except ValueError:
        return "Error: Invalid amount"

def buy_shares(symbol, quantity):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        quantity = int(quantity)
        if quantity <= 0:
            return "Error: Quantity must be positive"
        symbol = symbol.upper()
        price = get_share_price(symbol)
        if price == 0.0:
            return f"Error: Unknown symbol '{symbol}'. Available: AAPL, TSLA, GOOGL"
        
        total_cost = quantity * price
        success = account.buy_shares(symbol, quantity, price)
        if success:
            return f"Bought {quantity} shares of {symbol} at ${price:.2f} each. Total cost: ${total_cost:.2f}. New balance: ${account.balance:.2f}"
        else:
            return f"Error: Insufficient funds. Cost: ${total_cost:.2f}, Balance: ${account.balance:.2f}"
    except ValueError:
        return "Error: Invalid input"

def sell_shares(symbol, quantity):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        quantity = int(quantity)
        if quantity <= 0:
            return "Error: Quantity must be positive"
        symbol = symbol.upper()
        price = get_share_price(symbol)
        if price == 0.0:
            return f"Error: Unknown symbol '{symbol}'. Available: AAPL, TSLA, GOOGL"
        
        total_revenue = quantity * price
        success = account.sell_shares(symbol, quantity, price)
        if success:
            return f"Sold {quantity} shares of {symbol} at ${price:.2f} each. Total revenue: ${total_revenue:.2f}. New balance: ${account.balance:.2f}"
        else:
            holdings = account.get_holdings()
            owned = holdings.get(symbol, 0)
            return f"Error: Insufficient shares. You own {owned} shares of {symbol}"
    except ValueError:
        return "Error: Invalid input"

def view_portfolio():
    global account
    if account is None:
        return "Error: Please create an account first"
    
    holdings = account.get_holdings()
    portfolio_value = account.get_portfolio_value(get_share_price)
    profit_loss = account.get_profit_or_loss(get_share_price)
    
    result = f"=== Portfolio Summary ===\n"
    result += f"Cash Balance: ${account.balance:.2f}\n\n"
    
    if holdings:
        result += "Stock Holdings:\n"
        total_stock_value = 0
        for symbol, quantity in holdings.items():
            price = get_share_price(symbol)
            value = quantity * price
            total_stock_value += value
            result += f"  {symbol}: {quantity} shares @ ${price:.2f} = ${value:.2f}\n"
        result += f"\nTotal Stock Value: ${total_stock_value:.2f}\n"
    else:
        result += "No stock holdings\n"
    
    result += f"\nTotal Portfolio Value: ${portfolio_value:.2f}\n"
    result += f"Initial Deposit: ${account.initial_deposit:.2f}\n"
    result += f"Profit/Loss: ${profit_loss:.2f} ({'+' if profit_loss >= 0 else ''}{(profit_loss/account.initial_deposit*100):.2f}%)\n"
    
    return result

def view_transactions():
    global account
    if account is None:
        return "Error: Please create an account first"
    
    transactions = account.get_transaction_history()
    
    if not transactions:
        return "No transactions yet"
    
    result = "=== Transaction History ===\n\n"
    for i, tx in enumerate(transactions, 1):
        result += f"{i}. "
        tx_type = tx['type'].upper()
        
        if tx_type == 'DEPOSIT':
            result += f"DEPOSIT: ${tx['amount']:.2f}"
        elif tx_type == 'WITHDRAWAL':
            result += f"WITHDRAWAL: ${tx['amount']:.2f}"
        elif tx_type == 'BUY':
            result += f"BUY: {tx['quantity']} shares of {tx['symbol']} @ ${tx['price']:.2f} (Total: ${tx['total_cost']:.2f})"
        elif tx_type == 'SELL':
            result += f"SELL: {tx['quantity']} shares of {tx['symbol']} @ ${tx['price']:.2f} (Total: ${tx['total_revenue']:.2f})"
        
        result += f" | Balance after: ${tx['balance_after']:.2f}\n"
    
    return result

def get_current_prices():
    result = "=== Current Stock Prices ===\n"
    result += f"AAPL: ${get_share_price('AAPL'):.2f}\n"
    result += f"TSLA: ${get_share_price('TSLA'):.2f}\n"
    result += f"GOOGL: ${get_share_price('GOOGL'):.2f}\n"
    return result

# Create Gradio interface
with gr.Blocks(title="Trading Account Simulator") as demo:
    gr.Markdown("# Trading Account Simulator")
    gr.Markdown("A simple demo of the account management system. Available stocks: AAPL, TSLA, GOOGL")
    
    with gr.Tab("Account Setup"):
        gr.Markdown("### Create Account")
        initial_deposit_input = gr.Number(label="Initial Deposit ($)", value=10000)
        create_btn = gr.Button("Create Account")
        create_output = gr.Textbox(label="Result", lines=2)
        create_btn.click(create_account, inputs=[initial_deposit_input], outputs=[create_output])
    
    with gr.Tab("Deposit/Withdraw"):
        with gr.Row():
            with gr.Column():
                gr.Markdown("### Deposit Funds")
                deposit_amount = gr.Number(label="Amount ($)", value=1000)
                deposit_btn = gr.Button("Deposit")
                deposit_output = gr.Textbox(label="Result", lines=2)
                deposit_btn.click(deposit_funds, inputs=[deposit_amount], outputs=[deposit_output])
            
            with gr.Column():
                gr.Markdown("### Withdraw Funds")
                withdraw_amount = gr.Number(label="Amount ($)", value=500)
                withdraw_btn = gr.Button("Withdraw")
                withdraw_output = gr.Textbox(label="Result", lines=2)
                withdraw_btn.click(withdraw_funds, inputs=[withdraw_amount], outputs=[withdraw_output])
    
    with gr.Tab("Trade Stocks"):
        gr.Markdown("### Stock Prices")
        prices_btn = gr.Button("View Current Prices")
        prices_output = gr.Textbox(label="Current Prices", lines=4)
        prices_btn.click(get_current_prices, inputs=[], outputs=[prices_output])
        
        with gr.Row():
            with gr.Column():
                gr.Markdown("### Buy Shares")
                buy_symbol = gr.Textbox(label="Stock Symbol", value="AAPL")
                buy_quantity = gr.Number(label="Quantity", value=10)
                buy_btn = gr.Button("Buy")
                buy_output = gr.Textbox(label="Result", lines=3)
                buy_btn.click(buy_shares, inputs=[buy_symbol, buy_quantity], outputs=[buy_output])
            
            with gr.Column():
                gr.Markdown("### Sell Shares")
                sell_symbol = gr.Textbox(label="Stock Symbol", value="AAPL")
                sell_quantity = gr.Number(label="Quantity", value=5)
                sell_btn = gr.Button("Sell")
                sell_output = gr.Textbox(label="Result", lines=3)
                sell_btn.click(sell_shares, inputs=[sell_symbol, sell_quantity], outputs=[sell_output])
    
    with gr.Tab("Portfolio"):
        gr.Markdown("### View Portfolio")
        portfolio_btn = gr.Button("Refresh Portfolio")
        portfolio_output = gr.Textbox(label="Portfolio Summary", lines=15)
        portfolio_btn.click(view_portfolio, inputs=[], outputs=[portfolio_output])
    
    with gr.Tab("Transaction History"):
        gr.Markdown("### Transaction History")
        history_btn = gr.Button("Refresh History")
        history_output = gr.Textbox(label="Transactions", lines=20)
        history_btn.click(view_transactions, inputs=[], outputs=[history_output])

if __name__ == "__main__":
    demo.launch()
