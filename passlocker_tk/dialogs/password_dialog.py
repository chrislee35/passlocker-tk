import customtkinter as ctk


class PasswordDialog(ctk.CTkToplevel):
    def __init__(self, parent, title="Enter Password"):
        super().__init__(parent)

        self.title(title)
        self.resizable(False, False)

        self.password = None

        # Make dialog modal
        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        # Layout
        self.label = ctk.CTkLabel(self, text="Password:")
        self.label.pack(padx=20, pady=(20, 5))

        self.var = ctk.StringVar()
        self.entry = ctk.CTkEntry(self, textvariable=self.var, show="•", width=220)
        self.entry.pack(padx=20, pady=5)
        self.entry.focus()

        self.button = ctk.CTkButton(self, text="OK", command=self.on_ok)
        self.button.pack(padx=20, pady=(10, 20))

        # Keyboard bindings
        self.bind("<Return>", lambda _: self.on_ok())
        self.bind("<Escape>", lambda _: self.destroy())

        # Center on parent
        self._center(parent)

        # Wait until dialog is closed
        self.wait_window()

    def on_ok(self):
        self.password = self.var.get()
        self.destroy()

    def _center(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
