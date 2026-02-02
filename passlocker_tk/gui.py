import tkinter as tk
from tkinter import ttk
from tkinter import Menu
from tkinter.ttk import Style
import customtkinter as ctk

from debounce import debounce
from passlocker.passlocker import PassLocker
from passlocker.models.account import Account
from .dialogs import (
    AboutDialog,
    AccountsTable,
    NewOTPAccountDialog,
    NewPasswordAccountDialog,
    NewTOTPAccountDialog,
    PasswordDialog,
)

from datetime import date

ctk.set_window_scaling(1.5)  # UI scale
ctk.set_widget_scaling(2.0)  # font + spacing scale
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class PassLockerGui(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.pl: PassLocker = PassLocker(self.get_master_password)

        self.set_style()
        self.title("PassLocker GUI")
        self.geometry("800x400")
        self.default_font: ctk.CTkFont = ctk.CTkFont("Arial", size=14)

        self.pnl: ctk.CTkFrame = ctk.CTkFrame(self)
        label: ctk.CTkLabel = ctk.CTkLabel(
            self.pnl, text="Search ", font=self.default_font
        )

        self.searchField: ctk.CTkEntry = ctk.CTkEntry(self.pnl, font=self.default_font)
        self.searchField.bind("<KeyRelease>", self.search_changed)

        label.pack(side=tk.LEFT)
        self.searchField.pack(fill=tk.X)
        self.pnl.pack(fill=tk.X)

        self.create_menu()
        self.list_passwords()
        # self.createStatusBar()
        # self.setStatusText("Welcome to PassLocker GUI!")

    def set_style(self) -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        # ui_font = tkfont.Font(family="Verdana", size=13)
        style: Style = ttk.Style()
        style.theme_use("default")
        style.tk.call("tk", "scaling", 2.0)

        style.configure(
            "Treeview",
            background="#242424",
            fieldbackground="#242424",
            foreground="#ffffff",
            bordercolor="#444444",
            borderwidth=0,
            rowheight=32,
            font=("Arial", 12),
        )

        style.configure(
            "Treeview.Heading",
            background="#1f1f1f",
            foreground="#ffffff",
            font=("Arial", 12, "bold"),
        )

        style.map(
            "Treeview",
            background=[("selected", "#1f6aa5")],
            foreground=[("selected", "#ffffff")],
        )

    def get_master_password(
        self, prompt: str
    ) -> bytes:  # pyright: ignore[reportReturnType]
        password: str | None = None
        while password is None:
            dlg: PasswordDialog = PasswordDialog(self, prompt)
            password: str | None = dlg.password
            if password:
                return password.encode("utf-8")

    def create_menu(self) -> None:
        menubar: Menu = tk.Menu(
            self,
            background="#242424",
            foreground="#ffffff",
            activebackground="#1f6aa5",
            activeforeground="#ffffff",
            font=("Verdana", 14),
        )
        file_menu: Menu = tk.Menu(
            menubar,
            tearoff=0,
            background="#242424",
            foreground="#ffffff",
            activebackground="#1f6aa5",
            activeforeground="#ffffff",
            font=("Verdana", 14),
        )
        help_menu: Menu = tk.Menu(
            menubar,
            tearoff=0,
            background="#242424",
            foreground="#ffffff",
            activebackground="#1f6aa5",
            activeforeground="#ffffff",
            font=("Verdana", 14),
        )

        file_menu.add_command(
            label="New Password Entry", command=self.on_new_password_entry
        )
        file_menu.add_command(label="New OTP Entry", command=self.on_new_otp_entry)
        file_menu.add_command(label="New TOTP Entry", command=self.on_new_totp_entry)

        menubar.add_cascade(label="File", menu=file_menu)

        help_menu.add_command(label="About", command=self.on_about)

        menubar.add_cascade(label="Help", menu=help_menu)
        _ = self.config(menu=menubar)

    def on_new_password_entry(self):
        dlg: NewPasswordAccountDialog = NewPasswordAccountDialog(self)
        account_data: dict[str, str] | None = dlg.result
        if account_data:
            created_on: str = date.today().strftime("%Y-%m-%d")
            acc: Account = Account(
                account_data["account"], account_data["username"], created_on
            )
            acc._passlocker = self.pl
            acc.add_password(account_data["password"])
            acc.save()

    def on_new_otp_entry(self):
        dlg: NewOTPAccountDialog = NewOTPAccountDialog(self)
        account_data: dict[str, str] | None = dlg.result
        if account_data:
            created_on: str = date.today().strftime("%Y-%m-%d")
            acc: Account = Account(
                account_data["account"],
                account_data["username"],
                created_on,
                type="otp",
            )
            acc._passlocker = self.pl
            passwords: list[str] = account_data["password"].split("\n")
            for password in passwords:
                acc.add_password(password)
            acc.save()

    def on_new_totp_entry(self):
        dlg: NewTOTPAccountDialog = NewTOTPAccountDialog(self)
        account_data: dict[str, str | int] | None = dlg.result
        created_on: str = date.today().strftime("%Y-%m-%d")
        if account_data:
            acc: Account = Account(
                account=str(account_data["account"]),
                username=str(account_data["username"]),
                created_on=created_on,
                active=0,
                type="totp",
                totp_epoch_start=0,
                totp_time_interval=int(account_data["period"]),
                totp_num_digits=int(account_data["digits"]),
                totp_hash_algorithm=str(
                    account_data["algorithm"]
                ),  # pyright: ignore[reportArgumentType]
            )
            acc._passlocker = self.pl
            acc.add_password(str(account_data["secret"]))
            acc.save()

    def on_about(self):
        _ = AboutDialog(
            parent=self,
            title="Passlocker-Tk",
            version="1.0.0",
            author="© 2026 C L",
            github_url="https://github.com/chrislee35/passlocker-tk",
            description=(
                "Passlocker is a secure, offline-first password and OTP manager "
                "designed for transparency, control, and local ownership of secrets."
            ),
        )

    @debounce(wait=0.3)
    def search_changed(self, event: tk.Event):
        filt: str = self.searchField.get()
        accounts: list[Account] = [
            acc
            for acc in self.pl.accounts()
            if filt in acc.account or filt in acc.username
        ]
        self.table.populate(accounts)

    def list_passwords(self) -> None:
        self.table: AccountsTable = AccountsTable(self)
        self.table.pack(fill="both", expand=True, padx=10, pady=10)
        accounts: list[Account] = [acc for acc in self.pl.accounts()]
        self.table.populate(accounts)
