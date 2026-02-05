import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog
import subprocess
import configparser
import sys
import webbrowser

# Create a new configuration file if not present
config_file = 'config.ini'
exclusions_file = 'exclusions.txt'

config = configparser.ConfigParser()

if not os.path.exists(config_file):
    config['Paths'] = {
        'steam_user_data_path': '',
        'game_installation_paths': '',
        'steamdir_path': '',
        'desktop_path': ''
    }
    config['SteamGridDB'] = {
        'api_key': ''
    }
    with open(config_file, 'w') as f:
        config.write(f)

config.read(config_file)

# ============== Color Scheme (Steam-inspired dark theme) ==============
COLORS = {
    'bg_dark': '#1b2838',        # Main background (Steam dark blue)
    'bg_medium': '#2a475e',      # Secondary background
    'bg_light': '#3d6a8a',       # Lighter accent
    'bg_card': '#16202d',        # Card/panel background
    'accent': '#66c0f4',         # Steam blue accent
    'accent_hover': '#8ed1f7',   # Lighter accent for hover
    'accent_green': '#5ba32b',   # Success green
    'accent_orange': '#e5a00d',  # Warning orange
    'accent_red': '#c44040',     # Error red
    'text_primary': '#ffffff',   # White text
    'text_secondary': '#8b929a', # Gray text
    'text_muted': '#5a6570',     # Muted text
    'border': '#3d6a8a',         # Border color
    'entry_bg': '#1e2e3e',       # Entry field background
    'button_bg': '#4c6b8a',      # Button background
    'button_hover': '#5a7fa3',   # Button hover
}


def load_exclusions():
    """Load the exclusion list from file."""
    exclusions = []
    if os.path.exists(exclusions_file):
        with open(exclusions_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    exclusions.append(line)
    return exclusions


def save_exclusions(exclusions):
    """Save the exclusion list to file."""
    with open(exclusions_file, 'w', encoding='utf-8') as f:
        f.write("# Exclusion list for SteamLocalGameSync\n")
        f.write("# Add folder names (one per line) to automatically skip them\n")
        f.write("# Lines starting with # are comments\n\n")
        for item in exclusions:
            f.write(f"{item}\n")


def add_to_exclusions(folder_name):
    """Add a folder to the exclusions list."""
    exclusions = load_exclusions()
    if folder_name.lower() not in [e.lower() for e in exclusions]:
        exclusions.append(folder_name.lower())
        save_exclusions(exclusions)


# ============== Main Window Setup ==============
root = tk.Tk()
root.title("GameSync - Steam Library Manager")
root.geometry("800x700")
root.minsize(700, 600)
root.configure(bg=COLORS['bg_dark'])

# Set window icon
try:
    if os.name == 'nt':
        root.iconbitmap('steam_icon.ico')
    else:
        steam_icon = tk.PhotoImage(file='steam_icon.png')
        root.iconphoto(False, steam_icon)
except Exception:
    pass

# ============== Custom Styles ==============
style = ttk.Style(root)
style.theme_use('clam')

# Configure ttk styles
style.configure("TFrame", background=COLORS['bg_dark'])
style.configure("Card.TFrame", background=COLORS['bg_card'])
style.configure("TLabel", background=COLORS['bg_dark'], foreground=COLORS['text_primary'], font=('Segoe UI', 10))
style.configure("Card.TLabel", background=COLORS['bg_card'], foreground=COLORS['text_primary'])
style.configure("Header.TLabel", background=COLORS['bg_dark'], foreground=COLORS['text_primary'], font=('Segoe UI', 14, 'bold'))
style.configure("SubHeader.TLabel", background=COLORS['bg_card'], foreground=COLORS['accent'], font=('Segoe UI', 11, 'bold'))
style.configure("Muted.TLabel", background=COLORS['bg_card'], foreground=COLORS['text_secondary'], font=('Segoe UI', 9))

style.configure("TEntry",
    fieldbackground=COLORS['entry_bg'],
    foreground=COLORS['text_primary'],
    insertcolor=COLORS['text_primary'],
    borderwidth=0,
    padding=8
)

style.configure("TButton",
    background=COLORS['button_bg'],
    foreground=COLORS['text_primary'],
    font=('Segoe UI', 10),
    borderwidth=0,
    padding=(12, 8)
)
style.map("TButton",
    background=[('active', COLORS['button_hover']), ('pressed', COLORS['accent'])]
)

style.configure("Accent.TButton",
    background=COLORS['accent'],
    foreground=COLORS['bg_dark'],
    font=('Segoe UI', 10, 'bold'),
    padding=(16, 10)
)
style.map("Accent.TButton",
    background=[('active', COLORS['accent_hover']), ('pressed', COLORS['accent'])]
)

style.configure("Success.TButton",
    background=COLORS['accent_green'],
    foreground=COLORS['text_primary'],
    font=('Segoe UI', 10, 'bold'),
    padding=(16, 10)
)
style.map("Success.TButton",
    background=[('active', '#6ec435')]
)

style.configure("TSeparator", background=COLORS['border'])

# Scrollbar style
style.configure("Vertical.TScrollbar",
    background=COLORS['bg_medium'],
    troughcolor=COLORS['bg_dark'],
    borderwidth=0,
    arrowsize=0
)

entry_widgets = {}


# ============== Helper Functions ==============
def create_card(parent, title=None, icon=None):
    """Create a styled card container."""
    card = ttk.Frame(parent, style="Card.TFrame", padding=15)
    if title:
        header_frame = ttk.Frame(card, style="Card.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        title_text = f"{icon}  {title}" if icon else title
        ttk.Label(header_frame, text=title_text, style="SubHeader.TLabel").pack(side=tk.LEFT)
    return card


def select_directory(title, key):
    """Helper function to browse and select a directory."""
    directory = filedialog.askdirectory(title=title)
    if directory:
        entry_widgets[key].delete(0, tk.END)
        entry_widgets[key].insert(0, directory)


def open_api_key_page():
    """Open the SteamGridDB API key page in the default web browser."""
    webbrowser.open('https://www.steamgriddb.com/profile/preferences/api')


def save_config():
    """Save all input fields into the config file."""
    config['Paths']['steam_user_data_path'] = entry_widgets['steam_user_data_path'].get()
    config['Paths']['game_installation_paths'] = entry_widgets['game_installation_paths'].get()
    config['Paths']['steamdir_path'] = entry_widgets['steamdir_path'].get()
    config['Paths']['desktop_path'] = entry_widgets['desktop_path'].get()
    config['SteamGridDB']['api_key'] = entry_widgets['api_key'].get()

    with open(config_file, 'w') as f:
        config.write(f)

    show_toast("Configuration saved!", COLORS['accent_green'])


def show_toast(message, color=COLORS['accent']):
    """Show a temporary toast notification."""
    toast = tk.Toplevel(root)
    toast.overrideredirect(True)
    toast.configure(bg=color)

    label = tk.Label(toast, text=message, bg=color, fg='white',
                     font=('Segoe UI', 11, 'bold'), padx=20, pady=10)
    label.pack()

    # Position toast at bottom center of main window
    root.update_idletasks()
    x = root.winfo_x() + (root.winfo_width() // 2) - 100
    y = root.winfo_y() + root.winfo_height() - 80
    toast.geometry(f"+{x}+{y}")

    # Auto-close after 2 seconds
    toast.after(2000, toast.destroy)


def add_game_directory():
    """Add a game installation directory."""
    directory = filedialog.askdirectory(title="Select Game Installation Directory")
    if directory:
        current_paths = entry_widgets['game_installation_paths'].get()
        if current_paths:
            entry_widgets['game_installation_paths'].insert(tk.END, f",{directory}")
        else:
            entry_widgets['game_installation_paths'].insert(tk.END, directory)


def run_script(selective=False, preview=False):
    """Run the Python script and display real-time logs."""

    def read_process_output(process):
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                log_text.insert(tk.END, output)
                log_text.see(tk.END)

                if "Please choose one:" in output or "Enter your choice:" in output:
                    root.after(0, get_user_input, process)
                elif "Press Enter to add" in output or "skip" in output.lower():
                    root.after(0, get_skip_input, process, output)
                elif "Add anyway?" in output:
                    root.after(0, get_add_anyway_input, process)
                elif "Your choice:" in output:
                    root.after(0, get_preview_input, process)
                elif "Add " in output and "to permanent exclusions?" in output:
                    root.after(0, get_exclusion_input, process)

        # Show completion toast
        root.after(0, lambda: show_toast("Sync complete!", COLORS['accent_green']))
        return process.poll()

    def get_user_input(process):
        user_input = simpledialog.askstring("Input Required",
            "Multiple executables found. Please enter your choice:", parent=root)
        if user_input is not None:
            process.stdin.write(user_input + '\n')
            process.stdin.flush()
        else:
            process.terminate()
            log_text.insert(tk.END, "Process terminated by user.\n")

    def get_skip_input(process, context):
        result = messagebox.askyesnocancel("Game Processing",
            "Add this game to Steam?\n\nYes = Add\nNo = Skip\nCancel = Skip & Exclude",
            parent=root)
        if result is True:
            process.stdin.write('\n')
        elif result is False:
            process.stdin.write('s\n')
        else:
            process.stdin.write('e\n')
        process.stdin.flush()

    def get_add_anyway_input(process):
        result = messagebox.askyesnocancel("No Images Found",
            "No images found on SteamGridDB.\n\nYes = Add anyway\nNo = Skip\nCancel = Skip & Exclude",
            parent=root)
        if result is True:
            process.stdin.write('y\n')
        elif result is False:
            process.stdin.write('n\n')
        else:
            process.stdin.write('e\n')
        process.stdin.flush()

    def get_preview_input(process):
        user_input = simpledialog.askstring("Preview Mode",
            "Enter numbers to exclude (comma-separated),\n'all' to proceed, or 'none' to cancel:",
            parent=root)
        process.stdin.write((user_input or 'none') + '\n')
        process.stdin.flush()

    def get_exclusion_input(process):
        result = messagebox.askyesno("Add to Exclusions",
            "Add this game to permanent exclusions list?", parent=root)
        process.stdin.write('y\n' if result else 'n\n')
        process.stdin.flush()

    # Save config
    config['Paths']['steam_user_data_path'] = entry_widgets['steam_user_data_path'].get()
    config['Paths']['game_installation_paths'] = entry_widgets['game_installation_paths'].get()
    config['Paths']['steamdir_path'] = entry_widgets['steamdir_path'].get()
    config['Paths']['desktop_path'] = entry_widgets['desktop_path'].get()
    config['SteamGridDB']['api_key'] = entry_widgets['api_key'].get()
    with open(config_file, 'w') as f:
        config.write(f)

    # Clear log
    log_text.delete(1.0, tk.END)
    log_text.insert(tk.END, "Starting GameSync...\n\n")

    # Build command
    cmd = [sys.executable, 'GameSync_Main.py']
    if selective:
        cmd.append('-s')
    if preview:
        cmd.append('-p')

    try:
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   stdin=subprocess.PIPE, text=True, bufsize=1)
        threading.Thread(target=read_process_output, args=(process,), daemon=True).start()
    except Exception as e:
        messagebox.showerror("Error", f"Error executing script: {e}")


def install_requirements():
    """Install required Python packages."""
    install_btn.configure(state='disabled')
    install_status.config(text="...", foreground=COLORS['accent_orange'])

    def install_thread():
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                                    capture_output=True, text=True)
            if result.returncode == 0:
                install_status.config(text="OK", foreground=COLORS['accent_green'])
                root.after(0, lambda: show_toast("Requirements installed!", COLORS['accent_green']))
            else:
                install_status.config(text="ERR", foreground=COLORS['accent_red'])
                log_text.insert(tk.END, f"Failed to install:\n{result.stderr}\n")
        except Exception as e:
            install_status.config(text="ERR", foreground=COLORS['accent_red'])
            log_text.insert(tk.END, f"Error: {e}\n")
        finally:
            install_btn.configure(state='normal')
            log_text.see(tk.END)

    threading.Thread(target=install_thread, daemon=True).start()


def open_exclusions_editor():
    """Open exclusions editor window."""
    editor = tk.Toplevel(root)
    editor.title("Manage Exclusions")
    editor.geometry("450x400")
    editor.configure(bg=COLORS['bg_dark'])
    editor.transient(root)

    # Header
    header = ttk.Frame(editor, style="TFrame", padding=15)
    header.pack(fill=tk.X)
    ttk.Label(header, text="Exclusion List", style="Header.TLabel").pack(anchor=tk.W)
    ttk.Label(header, text="Games in this list will be automatically skipped",
              foreground=COLORS['text_secondary']).pack(anchor=tk.W, pady=(5, 0))

    # Text area
    text_frame = ttk.Frame(editor, style="TFrame", padding=(15, 0, 15, 15))
    text_frame.pack(fill=tk.BOTH, expand=True)

    text_widget = scrolledtext.ScrolledText(text_frame, height=15, width=50,
        font=('Consolas', 10), bg=COLORS['entry_bg'], fg=COLORS['text_primary'],
        insertbackground=COLORS['text_primary'], relief='flat', padx=10, pady=10)
    text_widget.pack(fill=tk.BOTH, expand=True)

    exclusions = load_exclusions()
    text_widget.insert(tk.END, '\n'.join(exclusions))

    def save_and_close():
        content = text_widget.get("1.0", tk.END)
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        save_exclusions(lines)
        show_toast(f"Saved {len(lines)} exclusions", COLORS['accent_green'])
        editor.destroy()

    # Buttons
    btn_frame = ttk.Frame(editor, style="TFrame", padding=15)
    btn_frame.pack(fill=tk.X)
    ttk.Button(btn_frame, text="Save", style="Accent.TButton", command=save_and_close).pack(side=tk.RIGHT, padx=(10, 0))
    ttk.Button(btn_frame, text="Cancel", command=editor.destroy).pack(side=tk.RIGHT)


# ============== UI Layout ==============

# Main container with padding
main_container = ttk.Frame(root, style="TFrame", padding=20)
main_container.pack(fill=tk.BOTH, expand=True)

# ---- Header ----
header_frame = ttk.Frame(main_container, style="TFrame")
header_frame.pack(fill=tk.X, pady=(0, 20))

title_label = ttk.Label(header_frame, text="GameSync", style="Header.TLabel")
title_label.configure(font=('Segoe UI', 20, 'bold'))
title_label.pack(side=tk.LEFT)

ttk.Label(header_frame, text="Steam Library Manager",
          foreground=COLORS['text_secondary']).pack(side=tk.LEFT, padx=(10, 0), pady=(8, 0))

# ---- Configuration Card ----
config_card = create_card(main_container, "Configuration", None)
config_card.pack(fill=tk.X, pady=(0, 15))

fields = [
    ("Steam User Data", 'steam_user_data_path', "Browse"),
    ("Game Directories", 'game_installation_paths', "Add"),
    ("Steam Directory", 'steamdir_path', "Browse"),
    ("Desktop Path", 'desktop_path', "Browse"),
    ("SteamGridDB API Key", 'api_key', "Get Key")
]

for i, (label_text, key, btn_text) in enumerate(fields):
    row_frame = ttk.Frame(config_card, style="Card.TFrame")
    row_frame.pack(fill=tk.X, pady=4)

    ttk.Label(row_frame, text=label_text, style="Card.TLabel", width=18, anchor=tk.E).pack(side=tk.LEFT, padx=(0, 10))

    entry = ttk.Entry(row_frame, style="TEntry")
    entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
    entry.insert(0, config.get('Paths' if key != 'api_key' else 'SteamGridDB', key))
    entry_widgets[key] = entry

    if key == 'api_key':
        ttk.Button(row_frame, text=btn_text, command=open_api_key_page, width=10).pack(side=tk.RIGHT)
    elif key == 'game_installation_paths':
        ttk.Button(row_frame, text=btn_text, command=add_game_directory, width=10).pack(side=tk.RIGHT)
    else:
        ttk.Button(row_frame, text=btn_text,
                   command=lambda k=key, t=label_text: select_directory(t, k), width=10).pack(side=tk.RIGHT)

# Save button row
save_row = ttk.Frame(config_card, style="Card.TFrame")
save_row.pack(fill=tk.X, pady=(10, 0))
ttk.Button(save_row, text="Save Configuration", command=save_config).pack(side=tk.RIGHT)

# Install requirements
install_row = ttk.Frame(config_card, style="Card.TFrame")
install_row.pack(fill=tk.X, pady=(10, 0))
install_btn = ttk.Button(install_row, text="Install Requirements", command=install_requirements)
install_btn.pack(side=tk.LEFT)
install_status = ttk.Label(install_row, text="", font=('Segoe UI', 10, 'bold'), style="Card.TLabel")
install_status.pack(side=tk.LEFT, padx=10)

# ---- Actions Card ----
actions_card = create_card(main_container, "Sync Actions", None)
actions_card.pack(fill=tk.X, pady=(0, 15))

# Mode descriptions
modes_info = ttk.Frame(actions_card, style="Card.TFrame")
modes_info.pack(fill=tk.X, pady=(0, 15))

mode_texts = [
    ("Automatic", "Auto-select best executable for each game"),
    ("Selective", "Manually choose executable when multiple found"),
    ("Preview", "Review games before adding to Steam"),
]

for mode_name, desc in mode_texts:
    mode_row = ttk.Frame(modes_info, style="Card.TFrame")
    mode_row.pack(fill=tk.X, pady=2)
    ttk.Label(mode_row, text=mode_name, style="Card.TLabel", width=12, anchor=tk.W,
              font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT)
    ttk.Label(mode_row, text="-  " + desc, style="Muted.TLabel").pack(side=tk.LEFT)

# Action buttons
btn_row = ttk.Frame(actions_card, style="Card.TFrame")
btn_row.pack(fill=tk.X)

ttk.Button(btn_row, text="Automatic", style="Success.TButton",
           command=lambda: run_script(selective=False)).pack(side=tk.LEFT, padx=(0, 10))
ttk.Button(btn_row, text="Selective", style="Accent.TButton",
           command=lambda: run_script(selective=True)).pack(side=tk.LEFT, padx=(0, 10))
ttk.Button(btn_row, text="Preview",
           command=lambda: run_script(preview=True)).pack(side=tk.LEFT, padx=(0, 10))
ttk.Button(btn_row, text="Exclusions",
           command=open_exclusions_editor).pack(side=tk.RIGHT)

# ---- Log Card ----
log_card = create_card(main_container, "Activity Log", None)
log_card.pack(fill=tk.BOTH, expand=True)

log_text = scrolledtext.ScrolledText(log_card, height=10, wrap=tk.WORD,
    font=('Consolas', 9), bg=COLORS['entry_bg'], fg=COLORS['text_primary'],
    insertbackground=COLORS['text_primary'], relief='flat', padx=10, pady=10)
log_text.pack(fill=tk.BOTH, expand=True)
log_text.insert(tk.END, "Welcome to GameSync!\n\nClick a sync button above to start adding games to Steam.\n")

# ---- Footer ----
footer = ttk.Frame(main_container, style="TFrame")
footer.pack(fill=tk.X, pady=(10, 0))
ttk.Label(footer, text="GameSync v2.0",
          foreground=COLORS['text_muted'], font=('Segoe UI', 9)).pack(side=tk.RIGHT)


# ============== Start Application ==============
root.mainloop()
