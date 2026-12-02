"""Contact Book App - a command-line contact manager with full CRUD support.

Contacts are stored in a JSON file as a dictionary:
    {"Ahmed Ali": {"phone": "...", "email": "...", "address": "..."}}
The contact name is the key, so lookups are fast.
"""

import json
import os

FILE_NAME = "contacts.json"
ALLOWED_PHONE_CHARS = set("0123456789+-() ")


# ---------------------------------------------------------------------------
# Storage
# ---------------------------------------------------------------------------

def load_contacts(path=FILE_NAME):
    """Load contacts from the JSON file. Return an empty dict if it does not exist."""
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        # Keep the broken file as a backup so the user's data is never overwritten
        os.replace(path, path + ".bak")
        print(f"Warning: contacts file was corrupted. Saved a copy as {path}.bak")
        return {}


def save_contacts(contacts, path=FILE_NAME):
    """Save contacts to the JSON file (write to a temp file first to avoid data loss)."""
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        # ensure_ascii=False keeps Arabic names readable inside the file
        json.dump(contacts, file, indent=2, ensure_ascii=False)
    os.replace(temp_path, path)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_name(name):
    """Name must not be empty."""
    if not name.strip():
        raise ValueError("Name cannot be empty.")


def validate_phone(phone):
    """Phone may contain digits, spaces, + - ( ) and must have 7 to 15 digits."""
    phone = phone.strip()
    if not phone:
        raise ValueError("Phone cannot be empty.")
    if any(char not in ALLOWED_PHONE_CHARS for char in phone):
        raise ValueError("Phone can only contain digits, spaces and + - ( ).")
    digit_count = sum(char.isdigit() for char in phone)
    if not 7 <= digit_count <= 15:
        raise ValueError("Phone must contain between 7 and 15 digits.")


def validate_email(email):
    """Email is optional, but if provided it must look like name@domain.com."""
    email = email.strip()
    if not email:
        return
    local, _, domain = email.partition("@")
    if not local or "." not in domain or " " in email or domain.startswith(".") or domain.endswith("."):
        raise ValueError("Invalid email address.")


# ---------------------------------------------------------------------------
# Core CRUD logic
# ---------------------------------------------------------------------------

def find_contact(contacts, name):
    """Return the stored key that matches the name (case-insensitive), or None."""
    wanted = name.strip().lower()
    for key in contacts:
        if key.lower() == wanted:
            return key
    return None


def add_contact(contacts, name, phone, email="", address=""):
    """Create a new contact. Raise ValueError for invalid or duplicate data."""
    validate_name(name)
    validate_phone(phone)
    validate_email(email)

    name = name.strip()
    if find_contact(contacts, name) is not None:
        raise ValueError(f"Contact '{name}' already exists.")

    contacts[name] = {
        "phone": phone.strip(),
        "email": email.strip(),
        "address": address.strip(),
    }


def update_contact(contacts, name, new_name=None, phone=None, email=None, address=None):
    """Update the given fields of a contact. Fields set to None are left unchanged.

    Returns the final name of the contact (it may change if new_name is given).
    """
    key = find_contact(contacts, name)
    if key is None:
        raise ValueError(f"Contact '{name}' was not found.")

    info = dict(contacts[key])  # work on a copy until everything is valid

    if phone is not None:
        validate_phone(phone)
        info["phone"] = phone.strip()
    if email is not None:
        validate_email(email)
        info["email"] = email.strip()
    if address is not None:
        info["address"] = address.strip()

    target = key
    if new_name is not None and new_name.strip() and new_name.strip() != key:
        new_name = new_name.strip()
        existing = find_contact(contacts, new_name)
        # Another contact already uses this name (the same contact is fine)
        if existing is not None and existing != key:
            raise ValueError(f"Contact '{new_name}' already exists.")
        target = new_name

    if target != key:
        del contacts[key]
    contacts[target] = info
    return target


def delete_contact(contacts, name):
    """Delete a contact and return its stored name."""
    key = find_contact(contacts, name)
    if key is None:
        raise ValueError(f"Contact '{name}' was not found.")
    del contacts[key]
    return key


def digits_only(text):
    """Keep only digits so phone numbers can be compared regardless of formatting."""
    return "".join(char for char in text if char.isdigit())


def search_contacts(contacts, query):
    """Return a sorted list of (name, info) whose name or phone contains the query."""
    query = query.strip().lower()
    query_digits = digits_only(query)
    results = []
    for name, info in contacts.items():
        name_match = query in name.lower()
        phone_match = bool(query_digits) and query_digits in digits_only(info["phone"])
        if name_match or phone_match:
            results.append((name, info))
    return sort_contacts(results)


def sort_contacts(items):
    """Sort (name, info) pairs alphabetically, ignoring upper/lower case."""
    return sorted(items, key=lambda item: item[0].lower())


# ---------------------------------------------------------------------------
# Command-line interface
# ---------------------------------------------------------------------------

def print_contact(name, info):
    """Print one contact in a readable format."""
    print(f"  Name   : {name}")
    print(f"  Phone  : {info['phone']}")
    print(f"  Email  : {info['email'] or '-'}")
    print(f"  Address: {info['address'] or '-'}")
    print("  " + "-" * 30)


def print_contacts(items):
    """Print a list of (name, info) pairs."""
    if not items:
        print("No contacts found.")
        return
    print(f"\nFound {len(items)} contact(s):")
    for name, info in items:
        print_contact(name, info)


def ask_valid(label, validator):
    """Keep asking until the validator accepts the input."""
    while True:
        value = input(f"{label}: ").strip()
        try:
            validator(value)
            return value
        except ValueError as error:
            print("Error:", error)


def ask_edit(label, current, validator=None, clearable=False):
    """Ask for a new value; pressing Enter keeps the current one."""
    hint = "Enter to keep" + (", '-' to clear" if clearable else "")
    while True:
        value = input(f"{label} [{current or '-'}] ({hint}): ").strip()
        if not value:
            return current
        if clearable and value == "-":
            return ""
        try:
            if validator:
                validator(value)
            return value
        except ValueError as error:
            print("Error:", error)


def add_flow(contacts):
    """Menu option: add a new contact."""
    print("\n--- Add contact ---")
    name = ask_valid("Name", validate_name)
    if find_contact(contacts, name) is not None:
        print(f"Error: Contact '{name}' already exists.")
        return
    phone = ask_valid("Phone", validate_phone)
    email = ask_valid("Email (optional)", validate_email)
    address = input("Address (optional): ").strip()

    add_contact(contacts, name, phone, email, address)
    save_contacts(contacts)
    print(f"Contact '{name}' added.")


def view_flow(contacts):
    """Menu option: show all contacts sorted alphabetically."""
    print_contacts(sort_contacts(contacts.items()))


def search_flow(contacts):
    """Menu option: search by name or phone."""
    query = input("\nSearch by name or phone: ").strip()
    if not query:
        print("Error: Search text cannot be empty.")
        return
    print_contacts(search_contacts(contacts, query))


def edit_flow(contacts):
    """Menu option: edit an existing contact."""
    name = input("\nName of the contact to edit: ").strip()
    key = find_contact(contacts, name)
    if key is None:
        print(f"Error: Contact '{name}' was not found.")
        return

    info = contacts[key]
    print("Current details:")
    print_contact(key, info)

    new_name = ask_edit("Name", key, validate_name)
    phone = ask_edit("Phone", info["phone"], validate_phone)
    email = ask_edit("Email", info["email"], validate_email, clearable=True)
    address = ask_edit("Address", info["address"], clearable=True)

    try:
        final_name = update_contact(contacts, key, new_name, phone, email, address)
    except ValueError as error:
        print("Error:", error)
        return

    save_contacts(contacts)
    print(f"Contact '{final_name}' updated.")


def delete_flow(contacts):
    """Menu option: delete a contact after confirmation."""
    name = input("\nName of the contact to delete: ").strip()
    key = find_contact(contacts, name)
    if key is None:
        print(f"Error: Contact '{name}' was not found.")
        return

    answer = input(f"Delete '{key}'? (y/n): ").strip().lower()
    if answer != "y":
        print("Cancelled.")
        return

    delete_contact(contacts, key)
    save_contacts(contacts)
    print(f"Contact '{key}' deleted.")


def main():
    contacts = load_contacts()

    actions = {
        "1": add_flow,
        "2": view_flow,
        "3": search_flow,
        "4": edit_flow,
        "5": delete_flow,
    }

    print("=== Contact Book ===")
    while True:
        print("\n1) Add contact")
        print("2) View all contacts")
        print("3) Search contacts")
        print("4) Edit contact")
        print("5) Delete contact")
        print("6) Exit")

        choice = input("Choose an option (1-6): ").strip()

        if choice == "6":
            print("Goodbye!")
            break

        action = actions.get(choice)
        if action is None:
            print("Error: Please choose a number from 1 to 6.")
            continue
        action(contacts)


if __name__ == "__main__":
    main()
