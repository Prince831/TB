#!/usr/bin/env python3
"""
Credentials Setup Script
Helps you configure MT5 trading bot credentials securely
"""
import os
from pathlib import Path

def create_env_file():
    """Create .env file with user input"""
    env_file = Path('.env')
    
    if env_file.exists():
        response = input('.env file already exists. Overwrite? (y/n): ')
        if response.lower() != 'y':
            print('Cancelled. Exiting.')
            return
    
    print('\n=== MT5 Trading Bot Credentials Setup ===\n')
    print('Enter your MT5 credentials:')
    print('(Press Enter to skip optional fields and use defaults)\n')
    
    # Required fields
    login = input('MT5 Login (account number): ').strip()
    password = input('MT5 Password: ').strip()
    server = input('MT5 Server (broker server name): ').strip()
    
    if not login or not password or not server:
        print('\n❌ Error: Login, Password, and Server are required!')
        return
    
    # Optional fields
    print('\nOptional settings (press Enter for defaults):')
    default_mt5_path = r'C:\Program Files\MetaTrader 5\terminal64.exe'
    path = input(f'MT5 Path [{default_mt5_path}]: ').strip()
    symbol = input('Trading Symbol [XAUUSD]: ').strip() or 'XAUUSD'
    timeframe = input('Trading Timeframe [M15]: ').strip() or 'M15'
    db_path = input('Database Path [./data/trading_bot.db]: ').strip() or './data/trading_bot.db'
    log_level = input('Log Level [INFO]: ').strip() or 'INFO'
    debug = input('Debug Mode (true/false) [false]: ').strip() or 'false'

    # Write .env file
    env_content = f"""# MT5 Trading Bot Credentials
# DO NOT commit this file to git - it contains sensitive information
# This file is automatically ignored by .gitignore

# Required: Your MT5 Account Credentials
MT5_LOGIN={login}
MT5_PASSWORD={password}
MT5_SERVER={server}

# Optional: MT5 Configuration
MT5_PATH={path if path else default_mt5_path}
MT5_SYMBOL={symbol}
MT5_TIMEFRAME={timeframe}

# Optional: Database and Logging
MT5_DB_PATH={db_path}
MT5_LOG_LEVEL={log_level}
MT5_DEBUG={debug}
"""
    
    try:
        env_file.write_text(env_content)
        print(f'\n✅ Successfully created {env_file.absolute()}')
        print('\n⚠️  IMPORTANT: Keep this file secure and never commit it to git!')
        print('\nNext steps:')
        print('1. Verify your credentials are correct')
        print('2. Test connection: python test_connection.py')
        print('3. Run bot: python main.py')
    except Exception as e:
        print(f'\n❌ Error creating .env file: {e}')


def show_template():
    """Show template for manual creation"""
    template = """# MT5 Trading Bot Credentials
# DO NOT commit this file to git - it contains sensitive information

# Required: Your MT5 Account Credentials
MT5_LOGIN=12345678
MT5_PASSWORD=your_password_here
MT5_SERVER=YourBroker-Demo

# Optional: MT5 Configuration (has defaults)
MT5_PATH=C:\\Program Files\\MetaTrader 5\\terminal64.exe
MT5_SYMBOL=XAUUSD
MT5_TIMEFRAME=M15

# Optional: Database and Logging
MT5_DB_PATH=./data/trading_bot.db
MT5_LOG_LEVEL=INFO
MT5_DEBUG=false
"""
    print('\n=== Manual Template ===\n')
    print('Copy this template to create .env file manually:\n')
    print(template)
    print('\nTo create manually:')
    print('1. Create a file named ".env" in the mt5-trading-bot directory')
    print('2. Copy the template above')
    print('3. Replace the placeholder values with your actual credentials')


def main():
    """Main function"""
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    print('MT5 Trading Bot - Credentials Setup\n')
    print('Choose an option:')
    print('1. Interactive setup (recommended)')
    print('2. Show template for manual creation')
    print('3. Exit')
    
    choice = input('\nEnter choice (1/2/3): ').strip()
    
    if choice == '1':
        create_env_file()
    elif choice == '2':
        show_template()
    elif choice == '3':
        print('Exiting.')
    else:
        print('Invalid choice. Exiting.')


if __name__ == '__main__':
    main()

