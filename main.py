from collections import UserDict
from datetime import datetime, timedelta


# Base class for all fields in a contact record
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


# Represents a contact's name; inherits from Field
class Name(Field):
    def __init__(self, value):
        self.value = value


# Represents a phone number with validation: must be exactly 10 digits
class Phone(Field):
    def __init__(self, value):
            if not value.isdigit() or len(value) != 10:
                raise ValueError("Phone number must be 10 digits.")
            self.value = value


class Birthday(Field):
    def __init__(self, value):
        try:
            date_obj = datetime.strptime(value, "%d.%m.%Y").date()
            super().__init__(date_obj)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)      # Store the contact's name as a Name object
# Initialize an empty list to hold Phone objects
        self.birthday = None
        self.phones = []

    def add_phone(self, phone_number):
#Add a new phone number to the contact after validating it.
        self.phones.append(Phone(phone_number))

    def remove_phone(self, phone_number):
#Remove a phone number from the contact if it exists.
        for phone in self.phones:
            if phone.value == phone_number:
                self.phones.remove(phone)
                return

    def edit_phone(self, old_phone, new_phone):
        # Check if the old phone number exists in the contact
        old_exists = any(phone.value == old_phone for phone in self.phones)
        if not old_exists:
            raise ValueError(f"Phone {old_phone} not found.")
        # Validate the new phone number by creating a Phone instance
        new_phone_obj = Phone(new_phone)
        # Update the old phone number with the new one
        for phone in self.phones:
            if phone.value == old_phone:
                phone.value = new_phone_obj.value
                return

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None   # Return None only after checking all phones

    def add_birthday(self, birthday_date):
#Add a birthday date to the contact after validating it.
        self.birthday = Birthday(birthday_date)

    def __str__(self):
        birthday_str = self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "N/A"
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}, birthday: {birthday_str}"


# Represents an address book that stores multiple contact records
class AddressBook(UserDict):
# Add a new record to the address book
    def add_record(self, record: Record):
        self.data[record.name.value] = record

# Find a record by contact name
    def find(self, name):
        return self.data.get(name)

# Delete a record by contact name
    def delete(self, name):
        if name in self.data:
            del self.data[name]

# Get upcoming birthdays within the next 7 days
    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming_birthdays = []
    # Iterate through all records to find upcoming birthdays
        for record in self.data.values():
            if record.birthday is None:
                continue
            birthday = record.birthday.value
            birthday_this_year = birthday.replace(year=today.year)
    # Default congratulation date is the birthday this year
            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            days_until_birthday = (birthday_this_year - today).days

            if 0 <= days_until_birthday <= 7:
                congratulation_date = birthday_this_year

            if congratulation_date.weekday() == 5:  # Saturday
                congratulation_date += timedelta(days=2)
            elif congratulation_date.weekday() == 6:  # Sunday
                congratulation_date += timedelta(days=1)

    # Add to the list of upcoming birthdays
            upcoming_birthdays.append({
                "name": record.name.value,
                "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
            })
        return upcoming_birthdays


def parse_input(user_input):
    # Split input into words after trimming whitespace
    parts = user_input.strip().split()
    if not parts:
        # Return empty command and args if input is blank
        return "", []
    # First word = command (case-insensitive)
    cmd = parts[0].lower()
    args = parts[1:]
    return cmd, args

# Decorator to handle input errors for command functions
def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Value error: {e}"
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Not enough arguments provided."
        except Exception as e:
            return f"Unexpected error: {e}"
    return inner


@input_error
def add_contact(args, book: AddressBook):
    # Ensure at least name is provided
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
        # Add phone number if provided
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args, book):
    # Ensure name, old phone, and new phone are provided
    if len(args) < 3:
        raise ValueError("Need: name, old_phone, new_phone")
    name, old_phone, new_phone = args
    record = book.find(name)
    # Ensure the contact exists
    if record is None:
        raise KeyError
    record.edit_phone(old_phone, new_phone)
    return "Phone updated."


@input_error
def show_phone(args, book):
    name = args[0]
    record = book.find(name)
    if record is None:
        return f"Contact '{name}' not found."
    # Return stored phone number
    return "; ".join(phone.value for phone in record.phones)


@input_error
def add_birthday(args, book):
    # Ensure name and birthday are provided
    if len(args) < 2:
        raise ValueError("Give me name and birthday (DD.MM.YYYY).")
    name, birthday_str = args
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    record.add_birthday(birthday_str)
    return f"Birthday added for {name}."


@input_error
def show_all(book):
    if not book.data:
        return "No contacts."
    return "\n".join(str(record) for record in book.data.values())


@input_error
def show_birthday(args, book):
    if not args:
        raise IndexError
    name = args[0]
    record = book.find(name)
    if record is None or record.birthday is None:
        return f"No birthday set for {name}."
    return f"{name}'s birthday: {record.birthday.value.strftime('%d.%m.%Y')}"


@input_error
def birthdays(args, book):
    # Get upcoming birthdays
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the upcoming week."
    result = []
    for item in upcoming:
        result.append(f"{item['name']} → {item['congratulation_date']}")
    return "\n".join(result)


def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
