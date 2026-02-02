import customtkinter as ctk
from .generate_password_dialog import GeneratePasswordDialog


class NewPasswordAccountDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.title("New Account")
        self.resizable(False, False)

        self.result = None

        # Modal behavior
        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        self._build_ui()
        self._center(parent)

        self.bind("<Escape>", lambda _: self._cancel())
        self.bind("<Return>", lambda _: self._ok())

        self.wait_window()

    # --------------------
    # UI
    # --------------------
    def _build_ui(self):
        frame = ctk.CTkFrame(self)
        frame.pack(padx=20, pady=20)

        # Variables
        self.account_var = ctk.StringVar()
        self.username_var = ctk.StringVar()
        self.password_var = ctk.StringVar()

        # Account name
        ctk.CTkLabel(frame, text="Account").grid(row=0, column=0, sticky="w")
        self.account_entry = ctk.CTkEntry(
            frame, textvariable=self.account_var, width=260
        )
        self.account_entry.grid(row=0, column=1, pady=5)
        self.account_entry.focus()

        # Username
        ctk.CTkLabel(frame, text="Username").grid(row=1, column=0, sticky="w")
        ctk.CTkEntry(frame, textvariable=self.username_var, width=260).grid(
            row=1, column=1, pady=5
        )

        # Password
        ctk.CTkLabel(frame, text="Password").grid(row=2, column=0, sticky="w")
        self.password_entry = ctk.CTkEntry(
            frame, textvariable=self.password_var, show="•", width=260
        )
        self.password_entry.grid(row=2, column=1, pady=5)

        self.reveal_btn = ctk.CTkButton(
            frame, text="Reveal", width=80, command=self._toggle_reveal
        )
        self.reveal_btn.grid(row=2, column=2, padx=(5, 0))

        # Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=3, column=1, pady=(15, 0), sticky="e")

        ctk.CTkButton(btn_frame, text="Cancel", width=100, command=self._cancel).grid(
            row=0, column=0, padx=(0, 10)
        )

        self.ok_btn = ctk.CTkButton(btn_frame, text="OK", width=100, command=self._ok)
        self.ok_btn.grid(row=0, column=1)

        self.generate_btn = ctk.CTkButton(
            btn_frame, text="Generate", width=100, command=self._generate
        )
        self.generate_btn.grid(row=0, column=2)

        frame.grid_columnconfigure(1, weight=1)

    # --------------------
    # Actions
    # --------------------
    def _toggle_reveal(self):
        if self.password_entry.cget("show"):
            self.password_entry.configure(show="")
            self.reveal_btn.configure(text="Hide")
        else:
            self.password_entry.configure(show="•")
            self.reveal_btn.configure(text="Reveal")

    def _ok(self):
        account = self.account_var.get().strip()
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not account or not password:
            return  # minimal validation; extend as needed

        self.result = {
            "account": account,
            "username": username,
            "password": password,
        }
        self.destroy()

    def _cancel(self) -> None:
        self.result = None
        self.destroy()

    def _generate(self) -> None:
        dlg = GeneratePasswordDialog(self)
        password: str | None = dlg.result
        if password is not None:
            self.password_var.set(password)

    # --------------------
    # Helpers
    # --------------------
    def _center(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
