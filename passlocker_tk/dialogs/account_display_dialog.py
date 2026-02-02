import customtkinter as ctk
import tkinter as tk
from hashlib import sha256
from secrets import token_bytes

from passlocker.models.account import Account


class AccountDisplayDialog(ctk.CTkToplevel):
    def __init__(self, parent, *, account: Account):
        super().__init__(parent)

        self.title("Password Record")
        self.resizable(False, False)

        self.account: Account = account

        self._revealed = False
        self.iv: bytes = b""
        self.passhash: str = ""

        # Modal behavior
        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        self._build_ui()
        self._center(parent)

        self.bind("<Escape>", lambda _: self.destroy())
        self.wait_window()

    # --------------------
    # UI
    # --------------------
    def _build_ui(self):
        container: ctk.CTkFrame = ctk.CTkFrame(self)
        container.pack(padx=10, pady=10)

        # Account
        ctk.CTkLabel(container, text="Account").grid(
            row=0, column=0, sticky="w", padx=5
        )
        ctk.CTkLabel(
            container, text=self.account.account, font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=1, sticky="w")

        # Username
        ctk.CTkLabel(container, text="Username").grid(
            row=1, column=0, sticky="w", padx=5
        )
        ctk.CTkLabel(container, text=self.account.username).grid(
            row=1, column=1, sticky="w"
        )

        # Created on
        ctk.CTkLabel(container, text="Created").grid(
            row=2, column=0, sticky="w", padx=5
        )
        ctk.CTkLabel(container, text=self.account.created_on).grid(
            row=2, column=1, sticky="w"
        )

        # Password
        ctk.CTkLabel(container, text="Password").grid(
            row=3, column=0, sticky="w", padx=5
        )

        self.password_var: ctk.StringVar = ctk.StringVar(value="••••••••")
        self.password_label: ctk.CTkLabel = ctk.CTkLabel(
            container, textvariable=self.password_var, font=ctk.CTkFont(size=14)
        )
        self.password_label.grid(row=3, column=1, sticky="w")

        # Buttons
        btn_frame: ctk.CTkFrame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.grid(row=4, column=1, sticky="w", pady=(10, 0))

        self.reveal_btn: ctk.CTkButton = ctk.CTkButton(
            btn_frame, text="Show Password", width=100, command=self.toggle_reveal
        )
        self.reveal_btn.grid(row=0, column=0, padx=(0, 10))

        self.copy_btn: ctk.CTkButton = ctk.CTkButton(
            btn_frame, text="Copy to Clipboard", width=100, command=self.copy_password
        )
        self.copy_btn.grid(row=0, column=1)

        container.grid_columnconfigure(1, weight=1)

    # --------------------
    # Actions
    # --------------------
    def toggle_reveal(self):
        self._revealed = not self._revealed

        if self._revealed:
            password: bytes = self.account.get_active_password()
            self.password_var.set(password.decode("utf-8"))
            self.reveal_btn.configure(text="Hide")
        else:
            self.password_var.set("••••••••")
            self.reveal_btn.configure(text="Reveal")

    def copy_password(self):
        self.clipboard_clear()
        password: bytes = self.account.get_active_password()
        self.iv: bytes = token_bytes(16)
        self.passhash: str = sha256(self.iv + password).hexdigest()
        self.clipboard_append(password.decode("utf-8"))
        self.update()  # ensure clipboard is updated
        self._schedule_clipboard_clear()

    def _schedule_clipboard_clear(self, delay_ms=15000):
        self.after(delay_ms, self._clear_clipboard)

    def _clear_clipboard(self):
        try:
            checkhash: str = sha256(
                self.iv + self.clipboard_get().encode("utf-8")
            ).hexdigest()
            if checkhash == self.passhash:
                self.clipboard_clear()
        except tk.TclError:
            pass

    # --------------------
    # Helpers
    # --------------------
    def _center(self, parent):
        self.update_idletasks()
        x: int = (
            parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        )
        y: int = (
            parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        )
        self.geometry(f"+{x}+{y}")
