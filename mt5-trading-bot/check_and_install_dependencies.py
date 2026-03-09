#!/usr/bin/env python3
"""
Dependency Checker and Installer
Checks for installed packages and installs missing dependencies
"""
import sys
import subprocess
import pkg_resources
from pathlib import Path

# Required packages from requirements.txt
REQUIRED_PACKAGES = {
    'MetaTrader5': 'MetaTrader5>=5.0.45',
    'pandas': 'pandas>=2.0.0',
    'numpy': 'numpy>=1.24.0',
    'flask': 'flask>=3.0.0',
    'flask-cors': 'flask-cors>=4.0.0',
    'flask-limiter': 'flask-limiter>=3.5.0',
    'newsapi': 'newsapi-python>=0.2.7',
    'alpha_vantage': 'alpha_vantage>=2.3.1',
    'nltk': 'nltk>=3.8',
    'requests': 'requests>=2.31.0',
    'beautifulsoup4': 'beautifulsoup4>=4.12.0',
    'vaderSentiment': 'vaderSentiment>=3.3.2',
    'twilio': 'twilio>=8.0.0',
    'feedparser': 'feedparser>=6.0.0',
    'python-dotenv': 'python-dotenv>=1.0.0',
}

# Optional packages (won't fail if missing)
OPTIONAL_PACKAGES = {
    'MetaTrader5': 'MetaTrader5 (Windows only - optional on macOS/Linux)',
}

def check_package_installed(package_name: str) -> tuple[bool, str]:
    """Check if a package is installed
    
    Returns:
        (is_installed, version_string)
    """
    try:
        dist = pkg_resources.get_distribution(package_name)
        return True, dist.version
    except pkg_resources.DistributionNotFound:
        return False, ""
    except Exception as e:
        return False, f"Error: {str(e)}"

def install_package(package_spec: str, use_user: bool = True) -> bool:
    """Install a package using pip
    
    Args:
        package_spec: Package specification (e.g., "pandas>=2.0.0")
        use_user: If True, install to user directory (avoids permission issues)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        print(f"  Installing {package_spec}...")
        cmd = [sys.executable, '-m', 'pip', 'install']
        if use_user:
            cmd.append('--user')
        cmd.append(package_spec)
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        print(f"  ✓ Successfully installed {package_spec}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Failed to install {package_spec}")
        # Show error output
        error_output = e.stderr if e.stderr else e.stdout
        if error_output:
            # Extract key error message
            error_lines = error_output.strip().split('\n')
            # Find the actual error (usually at the end)
            for line in reversed(error_lines[-10:]):
                if 'ERROR' in line or 'error' in line.lower() or 'failed' in line.lower():
                    print(f"    {line[:150]}")
                    break
            else:
                # If no ERROR found, show last line
                if error_lines:
                    print(f"    {error_lines[-1][:150]}")
        else:
            print(f"    Check output above for details")
        return False
    except Exception as e:
        print(f"  ✗ Error installing {package_spec}: {e}")
        return False

def main():
    """Main function to check and install dependencies"""
    print("=" * 60)
    print("MT5 Trading Bot - Dependency Checker")
    print("=" * 60)
    print()
    
    # Read requirements.txt
    requirements_file = Path(__file__).parent / 'requirements.txt'
    if requirements_file.exists():
        print(f"Reading requirements from: {requirements_file}")
        print()
    
    # Check installed packages
    print("Checking installed packages...")
    print("-" * 60)
    
    missing_packages = []
    installed_packages = []
    optional_missing = []
    
    for package_name, package_spec in REQUIRED_PACKAGES.items():
        is_installed, version = check_package_installed(package_name)
        
        if is_installed:
            installed_packages.append((package_name, version))
            print(f"✓ {package_name:20s} {version:15s} [INSTALLED]")
        else:
            if package_name in OPTIONAL_PACKAGES:
                optional_missing.append((package_name, package_spec))
                print(f"⚠ {package_name:20s} {'':15s} [OPTIONAL - {OPTIONAL_PACKAGES[package_name]}]")
            else:
                missing_packages.append((package_name, package_spec))
                print(f"✗ {package_name:20s} {'':15s} [MISSING]")
    
    print()
    print("-" * 60)
    print(f"Summary:")
    print(f"  Installed: {len(installed_packages)}")
    print(f"  Missing: {len(missing_packages)}")
    print(f"  Optional: {len(optional_missing)}")
    print()
    
    # Install missing packages
    if missing_packages:
        print("=" * 60)
        print("Installing missing packages...")
        print("(Using --user flag to avoid permission issues)")
        print("=" * 60)
        print()
        
        failed_packages = []
        for package_name, package_spec in missing_packages:
            if not install_package(package_spec, use_user=True):
                failed_packages.append((package_name, package_spec))
            print()
        
        if failed_packages:
            print("=" * 60)
            print("⚠ Some packages failed to install:")
            for package_name, package_spec in failed_packages:
                print(f"  - {package_name} ({package_spec})")
            print()
            print("You may need to install these manually:")
            print(f"  pip install {' '.join([spec for _, spec in failed_packages])}")
            print()
        else:
            print("=" * 60)
            print("✓ All required packages installed successfully!")
            print("=" * 60)
            print()
    else:
        print("=" * 60)
        print("✓ All required packages are already installed!")
        print("=" * 60)
        print()
    
    # Note about optional packages
    if optional_missing:
        print("Note about optional packages:")
        for package_name, note in optional_missing:
            print(f"  - {package_name}: {note}")
        print()
    
    # Final check
    print("=" * 60)
    print("Final Status Check")
    print("=" * 60)
    
    all_ok = True
    for package_name, package_spec in REQUIRED_PACKAGES.items():
        if package_name not in OPTIONAL_PACKAGES:
            is_installed, version = check_package_installed(package_name)
            if is_installed:
                print(f"✓ {package_name:20s} {version}")
            else:
                print(f"✗ {package_name:20s} MISSING")
                all_ok = False
    
    print()
    if all_ok:
        print("✓ All required dependencies are installed!")
        print()
        print("You can now run:")
        print("  python main.py          # Start the trading bot")
        print("  python run_dashboard.py # Start the dashboard")
    else:
        print("⚠ Some dependencies are still missing.")
        print("  Please install them manually or run this script again.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
