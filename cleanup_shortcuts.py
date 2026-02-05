"""
Cleanup script to remove non-game entries from Steam shortcuts.
Run this to remove entries that were accidentally added.
"""
import os
import configparser
import vdf

# Read configuration
config = configparser.ConfigParser()
config.read('config.ini')
steam_user_data_path = config.get('Paths', 'steam_user_data_path')
shortcuts_file = os.path.join(steam_user_data_path, 'shortcuts.vdf')

# List of app names to remove (case-insensitive)
REMOVE_LIST = [
    'gamesir connect',
    'mozilla maintenance service',
    'python314-32',
    'alldup',
    'k-lite codec pack',
    'gnuwin32',
    'dodi-repacks',
    'wincdemu',
    'pingplotter 5',
    'easyanticheat_eos',
    'steam',
    'musicbee',
    'nirsoft',
    'aomei partition assistant',
    'epic games',
    'ubisoft',
    'overwolf',
]

def cleanup_shortcuts():
    """Remove non-game entries from Steam shortcuts."""
    if not os.path.exists(shortcuts_file):
        print(f"Shortcuts file not found: {shortcuts_file}")
        return

    # Load shortcuts
    with open(shortcuts_file, 'rb') as f:
        shortcuts = vdf.binary_load(f)

    # Find entries to remove
    to_remove = []
    for key, shortcut in shortcuts['shortcuts'].items():
        app_name = shortcut.get('appname', '').strip().lower()
        if app_name in [name.lower() for name in REMOVE_LIST]:
            to_remove.append((key, shortcut.get('appname', '')))

    if not to_remove:
        print("No matching entries found to remove.")
        return

    print(f"Found {len(to_remove)} entries to remove:")
    for key, name in to_remove:
        print(f"  - {name}")

    # Remove entries
    for key, _ in to_remove:
        del shortcuts['shortcuts'][key]

    # Reindex the remaining shortcuts
    remaining = list(shortcuts['shortcuts'].values())
    shortcuts['shortcuts'] = {str(i): entry for i, entry in enumerate(remaining)}

    # Save
    with open(shortcuts_file, 'wb') as f:
        vdf.binary_dump(shortcuts, f)

    print(f"\nRemoved {len(to_remove)} entries. Shortcuts file updated.")
    print("Restart Steam to see the changes.")

if __name__ == "__main__":
    cleanup_shortcuts()
