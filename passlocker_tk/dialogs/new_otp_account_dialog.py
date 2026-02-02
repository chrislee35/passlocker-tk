import customtkinter as ctk


class NewOTPAccountDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.title("New Account")
        self.resizable(False, False)

        self.result = None

        # Modal behavior
        self.transient(parent)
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
        ctk.CTkLabel(frame, text="Passwords").grid(row=2, column=0, sticky="w")
        self.password_entry = ctk.CTkTextbox(frame, width=260, height=112)
        self.password_entry.grid(row=2, column=1, pady=5)

        # Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=3, column=1, pady=(15, 0), sticky="e")

        ctk.CTkButton(btn_frame, text="Cancel", width=100, command=self._cancel).grid(
            row=0, column=0, padx=(0, 10)
        )

        self.ok_btn = ctk.CTkButton(btn_frame, text="OK", width=100, command=self._ok)
        self.ok_btn.grid(row=0, column=1)

        frame.grid_columnconfigure(1, weight=1)

    def _ok(self):
        account = self.account_var.get().strip()
        username = self.username_var.get().strip()
        password = self.password_entry.get("0.0", ctk.END)

        if not account or not password:
            return  # minimal validation; extend as needed

        self.result = {
            "account": account,
            "username": username,
            "password": password,
        }
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()

    # --------------------
    # Helpers
    # --------------------
    def _center(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
