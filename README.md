# Contact Book App

A simple command-line contact manager built with Python.
It supports adding, viewing, searching, editing, and deleting contacts, and saves them in a JSON file.

## Features

- Add a contact (name, phone, email, address)
- View all contacts sorted alphabetically
- Search by name or phone number
- Edit a contact (press Enter to keep the current value)
- Delete a contact with confirmation
- Input validation for name, phone, email, and duplicate names

## Requirements

- Python 3.7 or later
- No extra packages needed

## How to Run

```bash
git clone https://github.com/shimaa-zahran/contact-book.git
cd contact-book
python contact_book.py
```

## Menu

```
1) Add contact
2) View all contacts
3) Search contacts
4) Edit contact
5) Delete contact
6) Exit
```

## Data Storage

Contacts are saved automatically in `contacts.json`:

```json
{
  "Ahmed Ali": {
    "phone": "01012345678",
    "email": "ahmed@example.com",
    "address": "Cairo"
  }
}
```

## Author

Shimaa Zahran
