from cryptography.fernet import Fernet
from cryptography.fernet import InvalidToken
from getpass import getpass
import pyperclip
import json
import os

DATA_FILE = "storage.json"

def genMasterKey(KEY_FILE="key.key"):
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as key_file:
            key_file.write(key)
        print(f"Master key created and saved to {KEY_FILE}. Do not share this!")
    else:
        with open(KEY_FILE, "rb") as key_file:
            key = key_file.read()
    return key
master_key = genMasterKey()
fernet = Fernet(master_key) 


def storePassword(service, password, fernet, DATA_FILE=DATA_FILE):

    encrypted_password = fernet.encrypt(password.encode()).decode()

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)
        except json.JSONDecodeError:
            data = {}
    else:
        data = {}

    data[service] = encrypted_password

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)

    print(f"Password for {service} stored successfully.")

def retrievePassword(service, fernet, DATA_FILE=DATA_FILE):
    if not os.path.exists(DATA_FILE):
        print("No passwords stored yet.")
        return None
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        print("Data file is corrupted.")
        return None
    encrypted_password = data.get(service)
    if not encrypted_password:
        print(f"No password found for {service}.")
        return None
    try:
        decrypted_password = fernet.decrypt(encrypted_password.encode()).decode()
    except InvalidToken:
        print("Failed to decrypt the password. The master key may be incorrect.")
        return None
    pyperclip.copy(decrypted_password)
    print(f"Password for {service} copied to clipboard.")
    return decrypted_password

def listServices(DATA_FILE=DATA_FILE):
    if not os.path.exists(DATA_FILE):
        print("No passwords stored yet.")
        return []
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        print("Data file is corrupted.")
        return []
    services = list(data.keys())
    if services:
        print("Stored services:")
        for service in services:
            print(f"- {service}")
    else:
        print("No passwords stored yet.")
    return services

def SeePassword(service, fernet, DATA_FILE=DATA_FILE):
    if not os.path.exists(DATA_FILE):
        print("No passwords stored yet.")
        return None
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        print("Data file is corrupted.")
        return None
    encrypted_password = data.get(service)
    if not encrypted_password:
        print(f"No password found for {service}.")
        return None
    try:
        decrypted_password = fernet.decrypt(encrypted_password.encode()).decode()
    except InvalidToken:
        print("Failed to decrypt the password. The master key may be incorrect.")
        return None
    print(f"Password for {service}: {decrypted_password}")
    return decrypted_password

def deletePassword(service, DATA_FILE=DATA_FILE):
    if not os.path.exists(DATA_FILE):
        print("No passwords stored yet.")
        return
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        print("Data file is corrupted.")
        return
    if service in data:
        del data[service]
        with open(DATA_FILE, "w") as file:
            json.dump(data, file, indent=4)
        print(f"Password for {service} deleted successfully.")
    else:
        print(f"No password found for {service}.")

def main():
    while True:
        print("\nPassword Manager")
        print("1. Store Password")
        print("2. Retrieve Password")
        print("3. List Services")
        print("4. See Password")
        print("5. Delete Password")
        print("6. Exit")
        choice = input("Choose an option: ")

        if choice == '1':
            service = input("Enter service name: ")
            password = getpass("Enter password: ")
            storePassword(service, password, fernet)
        elif choice == '2':
            print(f"List of passworded services: {listServices()}")
            service = input("Enter service name: ")
            retrievePassword(service, fernet)
        elif choice == '3':
            listServices()
        elif choice == '4':
            print(f"List of passworded services: {listServices()}")
            service = input("Enter service name: ")
            SeePassword(service, fernet)
        elif choice == '5':
            print(f"List of passworded services: {listServices()}")
            service = input("Enter service name to delete: ")
            deletePassword(service)
        elif choice == '6':
            print("Exiting Password Manager.")
            break
        else:
            print("Invalid choice. Please try again.")
    
if __name__ == "__main__":
    main()