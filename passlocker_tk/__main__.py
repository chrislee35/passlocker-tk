from .gui import PassLockerGui

def main() -> None:
    app: PassLockerGui = PassLockerGui()
    app.mainloop()

if __name__ == "__main__":
    main()