import unittest
from accounts import Account, get_share_price


class TestGetSharePrice(unittest.TestCase):
    """Test cases for the get_share_price function."""
    
    def test_get_share_price_aapl(self):
        """Test getting price for AAPL."""
        self.assertEqual(get_share_price('AAPL'), 150.0)
    
    def test_get_share_price_tsla(self):
        """Test getting price for TSLA."""
        self.assertEqual(get_share_price('TSLA'), 200.0)
    
    def test_get_share_price_googl(self):
        """Test getting price for GOOGL."""
        self.assertEqual(get_share_price('GOOGL'), 2800.0)
    
    def test_get_share_price_unknown_symbol(self):
        """Test getting price for unknown symbol returns 0.0."""
        self.assertEqual(get_share_price('UNKNOWN'), 0.0)


class TestAccountInitialization(unittest.TestCase):
    """Test cases for Account initialization."""
    
    def test_account_initialization_with_positive_deposit(self):
        """Test account is properly initialized with positive deposit."""
        account = Account(1000.0)
        self.assertEqual(account.balance, 1000.0)
        self.assertEqual(account.initial_deposit, 1000.0)
        self.assertEqual(account.holdings, {})
        self.assertEqual(len(account.transactions), 1)
    
    def test_account_initialization_records_transaction(self):
        """Test that initial deposit is recorded as transaction."""
        account = Account(5000.0)
        self.assertEqual(len(account.transactions), 1)
        self.assertEqual(account.transactions[0]['type'], 'deposit')
        self.assertEqual(account.transactions[0]['amount'], 5000.0)
        self.assertEqual(account.transactions[0]['balance_after'], 5000.0)
    
    def test_account_initialization_with_zero_deposit(self):
        """Test account initialization with zero deposit."""
        account = Account(0.0)
        self.assertEqual(account.balance, 0.0)
        self.assertEqual(account.initial_deposit, 0.0)


class TestAccountDeposit(unittest.TestCase):
    """Test cases for deposit functionality."""
    
    def test_deposit_positive_amount(self):
        """Test depositing a positive amount."""
        account = Account(1000.0)
        account.deposit(500.0)
        self.assertEqual(account.balance, 1500.0)
    
    def test_deposit_records_transaction(self):
        """Test that deposit is recorded in transactions."""
        account = Account(1000.0)
        account.deposit(500.0)
        self.assertEqual(len(account.transactions), 2)
        self.assertEqual(account.transactions[1]['type'], 'deposit')
        self.assertEqual(account.transactions[1]['amount'], 500.0)
        self.assertEqual(account.transactions[1]['balance_after'], 1500.0)
    
    def test_multiple_deposits(self):
        """Test multiple deposits accumulate correctly."""
        account = Account(1000.0)
        account.deposit(200.0)
        account.deposit(300.0)
        account.deposit(500.0)
        self.assertEqual(account.balance, 2000.0)
        self.assertEqual(len(account.transactions), 4)


class TestAccountWithdrawal(unittest.TestCase):
    """Test cases for withdrawal functionality."""
    
    def test_withdraw_with_sufficient_balance(self):
        """Test successful withdrawal with sufficient balance."""
        account = Account(1000.0)
        result = account.withdraw(300.0)
        self.assertTrue(result)
        self.assertEqual(account.balance, 700.0)
    
    def test_withdraw_insufficient_balance(self):
        """Test withdrawal fails with insufficient balance."""
        account = Account(1000.0)
        result = account.withdraw(1500.0)
        self.assertFalse(result)
        self.assertEqual(account.balance, 1000.0)
    
    def test_withdraw_exact_balance(self):
        """Test withdrawing exact balance amount."""
        account = Account(1000.0)
        result = account.withdraw(1000.0)
        self.assertTrue(result)
        self.assertEqual(account.balance, 0.0)
    
    def test_withdraw_records_transaction_on_success(self):
        """Test that successful withdrawal is recorded."""
        account = Account(1000.0)
        account.withdraw(300.0)
        self.assertEqual(len(account.transactions), 2)
        self.assertEqual(account.transactions[1]['type'], 'withdrawal')
        self.assertEqual(account.transactions[1]['amount'], 300.0)
        self.assertEqual(account.transactions[1]['balance_after'], 700.0)
    
    def test_withdraw_no_transaction_on_failure(self):
        """Test that failed withdrawal is not recorded."""
        account = Account(1000.0)
        account.withdraw(1500.0)
        self.assertEqual(len(account.transactions), 1)


class TestAccountBuyShares(unittest.TestCase):
    """Test cases for buying shares."""
    
    def test_buy_shares_with_sufficient_balance(self):
        """Test buying shares with sufficient balance."""
        account = Account(10000.0)
        result = account.buy_shares('AAPL', 10, 150.0)
        self.assertTrue(result)
        self.assertEqual(account.balance, 8500.0)
        self.assertEqual(account.holdings['AAPL'], 10)
    
    def test_buy_shares_insufficient_balance(self):
        """Test buying shares with insufficient balance fails."""
        account = Account(1000.0)
        result = account.buy_shares('AAPL', 100, 150.0)
        self.assertFalse(result)
        self.assertEqual(account.balance, 1000.0)
        self.assertEqual(account.holdings, {})
    
    def test_buy_shares_multiple_same_symbol(self):
        """Test buying same symbol multiple times accumulates."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        account.buy_shares('AAPL', 5, 150.0)
        self.assertEqual(account.holdings['AAPL'], 15)
        self.assertEqual(account.balance, 7750.0)
    
    def test_buy_shares_different_symbols(self):
        """Test buying different symbols."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        account.buy_shares('TSLA', 5, 200.0)
        self.assertEqual(account.holdings['AAPL'], 10)
        self.assertEqual(account.holdings['TSLA'], 5)
        self.assertEqual(account.balance, 7500.0)
    
    def test_buy_shares_records_transaction(self):
        """Test that share purchase is recorded."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        self.assertEqual(len(account.transactions), 2)
        transaction = account.transactions[1]
        self.assertEqual(transaction['type'], 'buy')
        self.assertEqual(transaction['symbol'], 'AAPL')
        self.assertEqual(transaction['quantity'], 10)
        self.assertEqual(transaction['price'], 150.0)
        self.assertEqual(transaction['total_cost'], 1500.0)
        self.assertEqual(transaction['balance_after'], 8500.0)
    
    def test_buy_shares_no_transaction_on_failure(self):
        """Test that failed purchase is not recorded."""
        account = Account(1000.0)
        account.buy_shares('AAPL', 100, 150.0)
        self.assertEqual(len(account.transactions), 1)


class TestAccountSellShares(unittest.TestCase):
    """Test cases for selling shares."""
    
    def test_sell_shares_with_sufficient_holdings(self):
        """Test selling shares when user has enough."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 20, 150.0)
        result = account.sell_shares('AAPL', 10, 160.0)
        self.assertTrue(result)
        self.assertEqual(account.holdings['AAPL'], 10)
        self.assertEqual(account.balance, 8600.0)
    
    def test_sell_shares_without_holdings(self):
        """Test selling shares user doesn't own fails."""
        account = Account(10000.0)
        result = account.sell_shares('AAPL', 10, 150.0)
        self.assertFalse(result)
        self.assertEqual(account.balance, 10000.0)
    
    def test_sell_shares_insufficient_quantity(self):
        """Test selling more shares than owned fails."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 5, 150.0)
        result = account.sell_shares('AAPL', 10, 150.0)
        self.assertFalse(result)
        self.assertEqual(account.holdings['AAPL'], 5)
    
    def test_sell_all_shares_removes_from_holdings(self):
        """Test selling all shares removes symbol from holdings."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        account.sell_shares('AAPL', 10, 160.0)
        self.assertNotIn('AAPL', account.holdings)
    
    def test_sell_shares_records_transaction(self):
        """Test that share sale is recorded."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 20, 150.0)
        account.sell_shares('AAPL', 10, 160.0)
        self.assertEqual(len(account.transactions), 3)
        transaction = account.transactions[2]
        self.assertEqual(transaction['type'], 'sell')
        self.assertEqual(transaction['symbol'], 'AAPL')
        self.assertEqual(transaction['quantity'], 10)
        self.assertEqual(transaction['price'], 160.0)
        self.assertEqual(transaction['total_revenue'], 1600.0)
        self.assertEqual(transaction['balance_after'], 8600.0)
    
    def test_sell_shares_no_transaction_on_failure(self):
        """Test that failed sale is not recorded."""
        account = Account(10000.0)
        account.sell_shares('AAPL', 10, 150.0)
        self.assertEqual(len(account.transactions), 1)


class TestAccountPortfolioValue(unittest.TestCase):
    """Test cases for portfolio value calculation."""
    
    def test_portfolio_value_cash_only(self):
        """Test portfolio value with only cash."""
        account = Account(10000.0)
        value = account.get_portfolio_value(get_share_price)
        self.assertEqual(value, 10000.0)
    
    def test_portfolio_value_with_stocks(self):
        """Test portfolio value with stocks."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        account.buy_shares('TSLA', 5, 200.0)
        value = account.get_portfolio_value(get_share_price)
        self.assertEqual(value, 10000.0)
    
    def test_portfolio_value_after_price_change(self):
        """Test portfolio value reflects price changes."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        
        def mock_price_func(symbol):
            return 200.0 if symbol == 'AAPL' else 0.0
        
        value = account.get_portfolio_value(mock_price_func)
        self.assertEqual(value, 10500.0)
    
    def test_portfolio_value_no_holdings(self):
        """Test portfolio value with empty holdings."""
        account = Account(5000.0)
        account.deposit(2000.0)
        value = account.get_portfolio_value(get_share_price)
        self.assertEqual(value, 7000.0)


class TestAccountProfitOrLoss(unittest.TestCase):
    """Test cases for profit/loss calculation."""
    
    def test_profit_with_price_increase(self):
        """Test profit calculation when stock price increases."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        
        def mock_price_func(symbol):
            return 200.0 if symbol == 'AAPL' else 0.0
        
        profit = account.get_profit_or_loss(mock_price_func)
        self.assertEqual(profit, 500.0)
    
    def test_loss_with_price_decrease(self):
        """Test loss calculation when stock price decreases."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        
        def mock_price_func(symbol):
            return 100.0 if symbol == 'AAPL' else 0.0
        
        loss = account.get_profit_or_loss(mock_price_func)
        self.assertEqual(loss, -500.0)
    
    def test_no_profit_or_loss(self):
        """Test zero profit/loss when no trading occurred."""
        account = Account(10000.0)
        result = account.get_profit_or_loss(get_share_price)
        self.assertEqual(result, 0.0)
    
    def test_profit_loss_after_deposits_withdrawals(self):
        """Test that profit/loss accounts for deposits and withdrawals."""
        account = Account(10000.0)
        account.deposit(5000.0)
        account.buy_shares('AAPL', 10, 150.0)
        
        def mock_price_func(symbol):
            return 200.0 if symbol == 'AAPL' else 0.0
        
        profit = account.get_profit_or_loss(mock_price_func)
        self.assertEqual(profit, 500.0)


class TestAccountGetHoldings(unittest.TestCase):
    """Test cases for get_holdings method."""
    
    def test_get_holdings_empty(self):
        """Test getting holdings when account has no stocks."""
        account = Account(10000.0)
        holdings = account.get_holdings()
        self.assertEqual(holdings, {})
    
    def test_get_holdings_with_stocks(self):
        """Test getting holdings with stocks."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        account.buy_shares('TSLA', 5, 200.0)
        holdings = account.get_holdings()
        self.assertEqual(holdings['AAPL'], 10)
        self.assertEqual(holdings['TSLA'], 5)
    
    def test_get_holdings_returns_copy(self):
        """Test that get_holdings returns a copy, not reference."""
        account = Account(10000.0)
        account.buy_shares('AAPL', 10, 150.0)
        holdings = account.get_holdings()
        holdings['AAPL'] = 100
        self.assertEqual(account.holdings['AAPL'], 10)


class TestAccountGetTransactionHistory(unittest.TestCase):
    """Test cases for get_transaction_history method."""
    
    def test_get_transaction_history_initial(self):
        """Test transaction history contains initial deposit."""
        account = Account(10