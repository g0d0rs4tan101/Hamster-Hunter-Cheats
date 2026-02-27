import winreg
import sys
import struct

REG_PATH = r"Software\Hamuno\Hamster Hunter"

def open_key(write=False):
    try:
        access = winreg.KEY_READ | (winreg.KEY_WRITE if write else 0)
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, access)
        return key
    except FileNotFoundError:
        print("Error: Registry path not found. Make sure you've launched and played Hamster Hunter at least once.")
        sys.exit(1)
    except PermissionError:
        print("Error: Permission denied. Please run this script as Administrator.")
        sys.exit(1)

def read_binary(key, value_name):
    try:
        data, reg_type = winreg.QueryValueEx(key, value_name)
        if reg_type != winreg.REG_BINARY:
            print(f"Warning: {value_name} is type {reg_type} (expected REG_BINARY)")
        return data
    except FileNotFoundError:
        print(f"Value '{value_name}' not found.")
        return None

def read_int(key, value_name, default=0):
    try:
        data, reg_type = winreg.QueryValueEx(key, value_name)
        if reg_type in (winreg.REG_DWORD, winreg.REG_QWORD):
            return int(data)
        elif reg_type == winreg.REG_BINARY and isinstance(data, bytes):
            return int.from_bytes(data, "little")
        else:
            print(f"Warning: {value_name} has unexpected type {reg_type}")
            return default
    except FileNotFoundError:
        return default

def set_binary(key, value_name, bytes_data):
    winreg.SetValueEx(key, value_name, 0, winreg.REG_BINARY, bytes_data)

def set_int(key, value_name, value):
    val = int(value)
    if not (0 <= val <= 0xFFFFFFFF):
        print(f"Warning: Value {val} is outside DWORD range (0–4294967295). Clamping.")
        val = max(0, min(val, 0xFFFFFFFF))
    winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, val)

def get_money():
    key = open_key()
    data = read_binary(key, "Currency_Money_h785583853")
    if data and len(data) >= 8:
        value = struct.unpack("<d", data[:8])[0]
        if value == float('inf'):
            print("Current money: (infinite)")
        else:
            print(f"Current money: {value:g}")
    else:
        print("Could not read money (value missing or too short).")
    winreg.CloseKey(key)

def set_money(amount_str):
    amount_str = amount_str.strip().lower()

    if amount_str in ("inf", "infinite", "infinity"):
        money_bytes = bytes.fromhex("00 00 00 00 00 00 f0 7f")
        print("Setting money to (infinite)")
    else:
        try:
            val = float(amount_str)
            if val < 0:
                val = 0
            money_bytes = struct.pack("<d", val)
            print(f"Setting money to {val:g}")
        except ValueError:
            print("Invalid amount. Use a number (e.g. 999999) or 'inf' / 'infinite'.")
            return

    key = open_key(write=True)
    set_binary(key, "Currency_Money_h785583853", money_bytes)
    winreg.CloseKey(key)
    print("Money updated → restart the game to see the change.")

def get_kills():
    key = open_key()
    kills = read_int(key, "Kills_h221663060")
    print(f"Current kills: {kills}")
    winreg.CloseKey(key)

def set_kills(amount_str):
    try:
        val = int(amount_str)
        if val < 0:
            val = 0
        print(f"Setting kills to {val:,}")
        key = open_key(write=True)
        set_int(key, "Kills_h221663060", val)
        winreg.CloseKey(key)
        print("Kills updated → restart the game to see the change.")
    except ValueError:
        print("Invalid number for kills.")

def get_blocks():
    key = open_key()
    blocks = read_int(key, "BlocksOwned_h828956744")
    print(f"Current blocks owned: {blocks}")
    winreg.CloseKey(key)

def set_blocks(amount_str):
    try:
        val = int(amount_str)
        if val < 0:
            val = 0
        print(f"Setting blocks owned to {val:,}")
        key = open_key(write=True)
        set_int(key, "BlocksOwned_h828956744", val)
        winreg.CloseKey(key)
        print("Blocks owned updated → restart the game to see the change.")
    except ValueError:
        print("Invalid number for blocks.")

def main():
    print("Hamster Hunter Cheats Made by HJr")
    print("[0]  money cheat")
    print("[1]  kills cheat")
    print("[2]  blocks cheat")
    print("[3]  exit\n")

    while True:
        choice = input("Option: ").strip()

        if choice == "0":
            print("\nMoney cheat:")
            print("  [0] view current money")
            print("  [1] set money amount")
            print("  [2] set infinite money")
            sub = input("  → ").strip()

            if sub == "0":
                get_money()
            elif sub == "1":
                amt = input("  Money amount: ").strip()
                set_money(amt)
            elif sub in ("2", "inf", "infinite"):
                set_money("inf")
            else:
                print("Invalid sub-option.")

        elif choice == "1":
            print("\nKills cheat:")
            print("  [0] view current kills")
            print("  [1] set kills amount")
            sub = input("  → ").strip()

            if sub == "0":
                get_kills()
            elif sub == "1":
                amt = input("  Kills amount: ").strip()
                set_kills(amt)
            else:
                print("Invalid sub-option.")

        elif choice == "2":
            print("\nBlocks cheat:")
            print("  [0] view current blocks owned")
            print("  [1] set blocks owned amount")
            sub = input("  → ").strip()

            if sub == "0":
                get_blocks()
            elif sub == "1":
                amt = input("  Blocks amount: ").strip()
                set_blocks(amt)
            else:
                print("Invalid sub-option.")

        elif choice == "3":
            print("Exiting.")
            break

        else:
            print("Invalid option.")

        print()  # empty line between actions

if __name__ == "__main__":
    if sys.platform != "win32":
        print("This script only works on Windows.")
        sys.exit(1)

    try:
        main()
    except KeyboardInterrupt:
        print("\nExited by user.")
    except Exception as e:
        print(f"Unexpected error: {e}")