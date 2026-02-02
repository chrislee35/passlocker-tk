import customtkinter as ctk
from tkinter import ttk
import secrets


class GeneratePasswordDialog(ctk.CTkToplevel):
    def __init__(self, parent) -> None:
        super().__init__(parent)

        self.title("Generate Password")
        self.resizable(False, False)

        self.result: str | None = None

        # Modal behavior
        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        self._build_ui()
        self._center(parent)

        self.bind("<Escape>", lambda _: self._cancel())

        self.wait_window()

    # --------------------
    # UI
    # --------------------
    def _build_ui(self) -> None:
        root = ctk.CTkFrame(self)
        root.pack(padx=20, pady=20)

        # ---- Controls ----
        controls = ctk.CTkFrame(root)
        controls.pack(fill="x")

        # Algorithm selector
        ctk.CTkLabel(controls, text="Algorithm").grid(row=0, column=0, sticky="w")

        self.algorithm_var = ctk.StringVar(value="random")
        self.algorithm_menu = ctk.CTkOptionMenu(
            controls,
            variable=self.algorithm_var,
            values=["random", "memorable", "numeric"],
            width=140,
        )
        self.algorithm_menu.grid(row=0, column=1, padx=(10, 20))

        # Length selector
        ctk.CTkLabel(controls, text="Length").grid(row=0, column=2, sticky="w")

        self.length_var = ctk.IntVar(value=16)
        self.length_slider = ctk.CTkSlider(
            controls, from_=8, to=64, number_of_steps=56, command=self._on_length_change
        )
        self.length_slider.set(16)
        self.length_slider.grid(row=0, column=3, padx=(10, 10))

        self.length_label = ctk.CTkLabel(controls, text="16", width=32, anchor="e")
        self.length_label.grid(row=0, column=4)

        controls.grid_columnconfigure(3, weight=1)

        # Generate button
        self.generate_btn = ctk.CTkButton(root, text="Generate", command=self._generate)
        self.generate_btn.pack(pady=(10, 10))

        # ---- Table ----
        table_frame = ctk.CTkFrame(root)
        table_frame.pack()

        self.tree = ttk.Treeview(
            table_frame, columns=("password",), show="headings", height=10
        )
        self.tree.heading("password", text="Generated Password")
        self.tree.column("password", anchor="w", width=320)

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Double-click selection
        self.tree.bind("<Double-1>", self._on_select)

    # --------------------
    # Actions
    # --------------------
    def _on_length_change(self, value):
        self.length_label.configure(text=str(int(value)))

    def _generate(self):
        algorithm = self.algorithm_var.get()
        length = self.length_var.get()

        passwords = self.generate_passwords(algorithm, length, count=10)
        self.tree.delete(*self.tree.get_children())

        for pw in passwords:
            self.tree.insert("", "end", values=(pw,))

    def _on_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return

        self.result = self.tree.item(selection[0], "values")[0]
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

    def generate_passwords(
        self, algorithm: str, length: int, count: int = 10
    ) -> list[str]:
        if algorithm == "memorable":
            return [self.generate_memorable(length) for _ in range(count)]
        elif algorithm == "random":
            return [self.generate_random(length) for _ in range(count)]
        elif algorithm == "numeric":
            return [self.generate_numbers(length) for _ in range(count)]
        else:
            raise Exception(f"Unknown generation algorithm: {algorithm}")

    def generate_memorable(self, length: int) -> str:
        if length <= 8:
            maxnum = 100
            special = 0
        elif length <= 16:
            maxnum = 1000
            special = 1
        elif length <= 24:
            maxnum = 10000
            special = 2
        else:
            maxnum = 100000
            special = 3

        random_int: int = secrets.randbelow(maxnum)
        random_special: str = "".join(
            secrets.choice(
                [
                    "!",
                    "@",
                    "#",
                    "$",
                    "%",
                    "^",
                    "&",
                    "*",
                    "(",
                    ")",
                    "-",
                    "_",
                    "+",
                    "=",
                    "{",
                    "}",
                    "[",
                    "]",
                    ":",
                    ";",
                    "<",
                    ">",
                    ".",
                    ",",
                    "?",
                    "/",
                    "~",
                    "`",
                ]
            )
            for i in range(special)
        )

        secret_sauce = f"{random_int}{random_special}"
        password: str = ""

        with open("/usr/share/dict/words") as f:
            words: list[str] = [word.strip() for word in f]
            genlen: int = 0
            while genlen != length:
                password = secret_sauce.join(secrets.choice(words) for _ in range(2))
                genlen = len(password)

        return password

    def generate_random(self, length: int) -> str:
        return secrets.token_urlsafe(32)[0:length]

    def generate_numbers(self, length: int) -> str:
        return "".join([str(secrets.choice(range(10))) for i in range(length)])
