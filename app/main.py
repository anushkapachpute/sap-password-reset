from app.config import SAP_BASE_URL


def main():
    print("=" * 50)
    print("SAP PASSWORD RESET POC")
    print("=" * 50)
    print()
    print(f"Mock SAP URL: {SAP_BASE_URL}")
    print("Environment configuration loaded successfully.")


if __name__ == "__main__":
    main()