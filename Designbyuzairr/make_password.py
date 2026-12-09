from getpass import getpass
from werkzeug.security import generate_password_hash

password = getpass("Choose an admin password: ")
print("\nCopy this hash into ADMIN_PASSWORD_HASH:\n")
print(generate_password_hash(password))
