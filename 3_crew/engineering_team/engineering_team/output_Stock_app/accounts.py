# accounts.py - Account management system for trading simulation platform

def get_share_price(symbol: str) -> float:
    """Returns the current price of a share for testing purposes.
    
    Args:
        symbol: The stock symbol
        
    Returns:
        The price of the specified stock
    """
    prices = {
        'AAPL': 150.0,
        'TSLA': 200.0,
        'GOOGL': 2800.0
    }
    return prices.get(symbol, 0.0)


class Account:
    """Manages user accounts in a trading simulation platform."""
    
    def __init__(self, initial_deposit: float) -> None:
        """Initializes a new account with the specified initial deposit.
        
        Args:
            initial_deposit: The initial amount deposited into the account
        """
        self.balance = initial_deposit
        self.initial_deposit = initial_deposit
        self.holdings = {}  # {symbol: quantity}
        self.transactions = []  # List of transaction records
        
        # Record initial deposit as a transaction
        self.transactions.append({
            'type': 'deposit',
            'amount': initial_deposit,
            'balance_after': self.balance
        })
    
    def deposit(self, amount: float) -> None:
        """Increases the account balance by the specified amount.
        
        Args:
            amount: The amount to deposit
        """
        self.balance += amount
        self.transactions.append({
            'type': 'deposit',
            'amount': amount,
            'balance_after': self.balance
        })
    
    def withdraw(self, amount: float) -> bool:
        """Decreases the account balance if sufficient funds exist.
        
        Args:
            amount: The amount to withdraw
            
        Returns:
            True if withdrawal was successful, False otherwise
        """
        if amount > self.balance:
            return False
        
        self.balance -= amount
        self.transactions.append({
            'type': 'withdrawal',
            'amount': amount,
            'balance_after': self.balance
        })
        return True
    
    def buy_shares(self, symbol: str, quantity: int, price: float) -> bool:
        """Records the purchase of shares if sufficient balance exists.
        
        Args:
            symbol: The stock symbol
            quantity: The number of shares to buy
            price: The price per share
            
        Returns:
            True if purchase was successful, False otherwise
        """
        total_cost = quantity * price
        
        if total_cost > self.balance:
            return False
        
        self.balance -= total_cost
        
        # Update holdings
        if symbol in self.holdings:
            self.holdings[symbol] += quantity
        else:
            self.holdings[symbol] = quantity
        
        # Record transaction
        self.transactions.append({
            'type': 'buy',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'total_cost': total_cost,
            'balance_after': self.balance
        })
        return True
    
    def sell_shares(self, symbol: str, quantity: int, price: float) -> bool:
        """Records the sale of shares if user has enough shares.
        
        Args:
            symbol: The stock symbol
            quantity: The number of shares to sell
            price: The price per share
            
        Returns:
            True if sale was successful, False otherwise
        """
        # Check if user has enough shares
        if symbol not in self.holdings or self.holdings[symbol] < quantity:
            return False
        
        total_revenue = quantity * price
        self.balance += total_revenue
        
        # Update holdings
        self.holdings[symbol] -= quantity
        if self.holdings[symbol] == 0:
            del self.holdings[symbol]
        
        # Record transaction
        self.transactions.append({
            'type': 'sell',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'total_revenue': total_revenue,
            'balance_after': self.balance
        })
        return True
    
    def get_portfolio_value(self, get_price_func) -> float:
        """Calculates the total value of held stocks.
        
        Args:
            get_price_func: Function to get the current price of a share
            
        Returns:
            The total portfolio value (cash + stocks)
        """
        stock_value = 0.0
        for symbol, quantity in self.holdings.items():
            current_price = get_price_func(symbol)
            stock_value += quantity * current_price
        
        return self.balance + stock_value
    
    def get_profit_or_loss(self, get_price_func) -> float:
        """Computes the profit or loss from the initial deposit.
        
        Args:
            get_price_func: Function to get the current price of a share
            
        Returns:
            The profit or loss amount
        """
        current_total = self.get_portfolio_value(get_price_func)
        return current_total - self.initial_deposit
    
    def get_holdings(self) -> dict:
        """Returns the current stock holdings.
        
        Returns:
            A dictionary of stock symbols and quantities
        """
        return self.holdings.copy()
    
    def get_transaction_history(self) -> list:
        """Returns the history of all transactions.
        
        Returns:
            A list of transaction dictionaries
        """
        return self.transactions.copy()