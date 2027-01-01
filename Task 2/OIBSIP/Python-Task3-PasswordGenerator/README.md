# Random Password Generator (PyQt5)

A polished, dark-themed desktop Random Password Generator built with Python and PyQt5, using Python's cryptographically secure `secrets` module.

## Features

- **Length Control:** Synchronized slider and spinbox supporting lengths from `8` to `64` characters.
- **Character Type Options:** Checkboxes for Uppercase (`A-Z`), Lowercase (`a-z`), Numbers (`0-9`), and Symbols. At least 2 types must be selected; otherwise, an inline error message is displayed.
- **Ambiguous Character Exclusion:** Optional checkbox to exclude look-alike characters (`0`, `O`, `l`, `1`, `I`).
- **Guaranteed Variety:** Every generated password contains at least one character from each selected character type.
- **Strength Indicator:** Real-time Weak (Red), Medium (Orange), and Strong (Green) progress bar based on length and character variety.
- **Clipboard Integration:** Automatically copies newly generated passwords using `pyperclip`, plus a dedicated **Copy to Clipboard** button with a `"Copied!"` confirmation message.
- **Session-Only History:** Displays the last 5 generated passwords in memory only (never written to disk). Double-click any item to copy it again.
- **Responsive Dark UI:** Rounded cards, monospace password display, button hover states, and clean resizing without overlapping elements.

## How to Run

1. Navigate to the project folder:
   ```bash
   cd OIBSIP/Python-Task3-PasswordGenerator
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the application:
   ```bash
   python main.py
   ```

## Screenshots

> Run `python main.py` to launch the dark-themed desktop window showing the password display card, strength bar, length & character options card, and session-only history card.

## Security Notes

- **Cryptographically Secure RNG:** Uses Python's `secrets` module (`secrets.choice` and `secrets.randbelow` for Fisher-Yates shuffling) instead of the `random` module, which is not suitable for security-sensitive passwords.
- **No Disk Persistence:** Generated passwords and the 5-item session history are stored strictly in memory and cleared as soon as the application closes.
- **Clipboard Awareness:** Passwords are copied to the system clipboard for convenience; clear your clipboard after pasting if using a shared machine.
