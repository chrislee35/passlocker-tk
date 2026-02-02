import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
from passlocker.models.account import Account
from .account_display_dialog import AccountDisplayDialog


class AccountsTable(ctk.CTkFrame):
    def __init__(self, parent: ctk.CTk) -> None:
        super().__init__(parent)

        columns = ("account", "username", "type")

        self.tree: ttk.Treeview = ttk.Treeview(
            self, columns=columns, show="headings", height=10
        )

        # Column definitions
        self.tree.heading("account", text="Account")
        self.tree.heading("username", text="Username")
        self.tree.heading("type", text="Type")

        self.tree.column("account", anchor="w", width=200)
        self.tree.column("username", anchor="w", width=180)
        self.tree.column("type", anchor="center", width=80)

        # Scrollbar
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", self.on_open_account)
        self._accounts_by_id: dict[int, Account] = {}

    # --------------------
    # Public API
    # --------------------
    def populate(self, accounts: list[Account]) -> None:
        """
        accounts: iterable of objects or dicts
        expected fields: account, username, type
        """
        self.tree.delete(*self.tree.get_children())

        for acc in accounts:
            self.tree.insert(
                "", "end", iid=id(acc), values=(acc.account, acc.username, acc.type)
            )
        self._accounts_by_id: dict[int, Account] = {id(acc): acc for acc in accounts}

    def on_open_account(self, event: tk.Event) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        item_id = int(selected[0])
        account = self._accounts_by_id.get(item_id)
        if account is None:
            return
        _ = AccountDisplayDialog(self, account=account)
