import os

RESET = "\033[0m"
BOLD = "\033[1m"

# Colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
WHITE = "\033[97m"

BG_GRAY = "\033[100m"
BG_BLUE = "\033[44m"


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_fancy_table(results: dict, live=False):
    if live:
        clear_screen()

    if not results:
        print(f"{RED}No prices to display!{RESET}")
        return

    print(BG_BLUE + WHITE + BOLD + "  COIN       PRICE (USD)     STATUS  " + RESET)
    print(BG_GRAY + "--------------------------------------" + RESET)

    for coin, info in results.items():
        price_str = f"{CYAN}{info['price']:,.2f}{RESET}" if info['price'] else f"{RED}N/A{RESET}"

        if "Target Hit" in info["status"]:
            status_str = f"{GREEN}🚀 Target Hit{RESET}"
        elif "of Target" in info["status"]:
            status_str = f"{YELLOW}{info['status']}{RESET}"
        else:
            status_str = f"{WHITE}{info['status']}{RESET}"

        print(f"{BOLD}{coin.capitalize():<10}{RESET} {price_str:>12}   {status_str}")
