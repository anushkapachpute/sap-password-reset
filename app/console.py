from app.services.password_reset import reset_password


def main():
    print("=" * 50)
    print("SAP PASSWORD RESET POC")
    print("=" * 50)
    print()

    employee_id = input("Enter employee ID: ").strip()

    if not employee_id:
        print("Employee ID cannot be empty.")
        return

    print()
    print("Processing...")
    print()

    result = reset_password(employee_id)

    if result["success"]:
        print("Password reset successful.")
        print()
        print(f"Employee ID: {result['employee_id']}")
        print(f"Username: {result['username']}")
        print(f"Email: {result['email']}")
        print()
        print("Temporary password:")
        print(result["temporary_password"])
        print()
        print("Notification written to:")
        print("data\\notifications.txt")
        print()
        print("Audit event written to:")
        print("data\\audit.log")

    else:
        print("Password reset was not completed.")
        print()
        print(f"Employee ID: {result['employee_id']}")
        print(f"Reason: {result['reason']}")

        if "detail" in result:
            print(f"Detail: {result['detail']}")


if __name__ == "__main__":
    main()