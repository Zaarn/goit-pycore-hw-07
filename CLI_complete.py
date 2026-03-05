from collections import UserDict
from datetime import datetime, timedelta





def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Enter a name and a valid phone number or birthday in DD.MM.YYYY format."
        except IndexError:
            return "Enter a name."
        except KeyError:
            return "Contact not found."
    return inner











class Field:
    def __init__(self, value):
        self.value = value

    
    
    def __str__(self):
        return str(self.value)



class Name(Field):
    def __init__(self, value):
        super().__init__(value)
        self.name = value
    

class Phone(Field):
    def __init__(self, value):
        super().__init__(value)
        self.phone = self.validate(value)
    
    
    def validate(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must contain only digits and be 10 digits long.")
        return value

class Birthday(Field):
    def __init__(self, value):
        super().__init__(value)
        self.birthday = self.validate(value)
        
    def validate(self, value):    
        if not value == "%d.%m.%Y":
           raise ValueError("Birthday must be in the format DD.MM.YYYY.") 
        return datetime.strptime(self.birthday, "%d.%m.%Y")
               
            
class Record():
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None
    
    
    def add_phone(self, value):
        self.phones.append(Phone(value))

    def add_birthday(self, value):
        self.birthday = Birthday(value)
    
    
    def edit_phone(self, old_phone, new_phone):
        for phone in self.phones:
            if phone.phone == old_phone:
                phone.phone = new_phone
                return True
        return False
    
    
    
    def remove_phone(self, phone):
        for p in self.phones:
            if p.phone == phone:
                self.phones.remove(p)
                return True
        return False
    
    
    
    def find_phone(self, phone):
        for p in self.phones:
            if p.phone == phone:
                return p
        return None
    
    
    
    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"



class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record
    
    def find(self, name):
        return self.data.get(name)
    
    def delete(self, name):
        if name in self.data:
            del self.data[name]
    def get_upcoming_birthdays(self):
        upcoming = []
        today = datetime.now().date()
        for record in self.data.values():

            if record.birthday:
                birthday_date = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
                next_birthday = birthday_date.replace(year=today.year)
                if today <= next_birthday <= today + timedelta(days=7):
                    if next_birthday.weekday() in [5, 6]:  # Якщо день народження припадає на вихідні
                        next_birthday = next_birthday.replace(day=next_birthday.day + (7 - next_birthday.weekday()))  # Відкласти на понеділок
                    upcoming.append((record.name.value, next_birthday.strftime("%d.%m.%Y")))
        return upcoming
        

@input_error
def add_birthday(args, book: AddressBook):
    name, birthday = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday)
        return "Birthday added."
    else:
        return "Contact not found."

@input_error
def show_birthday(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record and record.birthday:
        return f"{name}'s birthday is {record.birthday.value}."
    else:
        return "Contact not found or birthday not set."

@input_error
def birthdays(book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if upcoming:
        return "Upcoming birthdays:\n" + "\n".join(f"{name}: {date}" for name, date in upcoming)

@input_error
def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone = args
    record = book.find(name)
    if record and len(new_phone) == 10 and new_phone.isdigit():
        record.edit_phone(old_phone, new_phone)
        return "Contact updated."
    else:
        return "Contact not found or invalid phone number. Ensure the contact exists and the phone number is 10 digits long."


@input_error
def get_phone(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record:
        return f"{name}'s phone number is {record.phones[0].phone}."
    else:
        return "Contact not found."


@input_error
def show_all_contacts(book: AddressBook):
    if book.data:
        return "\n".join(str(record) for record in book.data.values())
    else:
        return "No contacts found."



def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
            user_input = input("Enter a command: ")
            command, *args = parse_input(user_input)
            match command:
                case "close" | "exit":
                    print("Good bye!")
                    break
                case "hello":
                    print("How can I help you?")
                case "add":
                    print(add_contact(args, book))
                case "change":
                    print(change_contact(args, book))
                case "phone":
                    print(get_phone(args, book))
                case "all":
                    print(show_all_contacts(book))
                case "add_birthday":
                    print(add_birthday(args, book))
                case "show_birthday":
                    print(show_birthday(args, book))
                case "birthdays":
                    print(birthdays(book))
                case _:
                    print("Invalid command.")
if __name__ == "__main__":
    main()