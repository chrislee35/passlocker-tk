# otpauth://totp/ACME%20Co:john.doe@email.com?secret=HXDMVJECJJWSRB3HWIZR4IFUGFTMXBOZ&issuer=ACME%20Co&algorithm=SHA1&digits=6&period=30
import customtkinter as ctk
from urllib.parse import urlparse, parse_qs, unquote


class NewTOTPAccountDialog(ctk.CTkToplevel):
    DEFAULTS = {
        "algorithm": "SHA1",
        "period": 30,
        "digits": 6,
    }

    def __init__(self, parent):
        super().__init__(parent)

        self.title("New TOTP Account")
        self.resizable(False, False)

        self.result = None

        # Modal
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self._center(parent)

        self.bind("<Return>", lambda _: self._ok())
        self.bind("<Escape>", lambda _: self._cancel())

        self.wait_window()

    # --------------------
    # UI
    # --------------------
    def _build_ui(self):
        frame = ctk.CTkFrame(self)
        frame.pack(padx=20, pady=20)

        ctk.CTkLabel(frame, text="otpauth:// URL", anchor="w").grid(
            row=0, column=0, sticky="w"
        )

        self.url_var = ctk.StringVar()

        self.entry = ctk.CTkEntry(frame, textvariable=self.url_var, width=420)
        self.entry.grid(row=1, column=0, columnspan=2, pady=(5, 0))
        self.entry.focus()

        self.error_label = ctk.CTkLabel(frame, text="", text_color="red")
        self.error_label.grid(row=2, column=0, columnspan=2, pady=(5, 0), sticky="w")

        # Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=3, column=1, pady=(15, 0), sticky="e")

        ctk.CTkButton(btn_frame, text="Cancel", width=100, command=self._cancel).grid(
            row=0, column=0, padx=(0, 10)
        )

        ctk.CTkButton(btn_frame, text="OK", width=100, command=self._ok).grid(
            row=0, column=1
        )

        frame.grid_columnconfigure(0, weight=1)

    # --------------------
    # Actions
    # --------------------
    def _ok(self):
        url = self.url_var.get().strip()

        try:
            self.result = self._parse_otpauth_url(url)
        except ValueError as e:
            self.error_label.configure(text=str(e))
            return

        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()

    # --------------------
    # Parsing / Validation
    # --------------------
    def _parse_otpauth_url(self, url: str) -> dict[str, str | int]:
        parsed = urlparse(url)

        if parsed.scheme != "otpauth":
            raise ValueError("URL must start with otpauth://")

        if parsed.netloc.lower() != "totp":
            raise ValueError("Only otpauth://totp/ URLs are supported")

        # Path: /AccountName:Username
        label = unquote(parsed.path.lstrip("/"))
        if ":" not in label:
            raise ValueError("URL must include account name and username")

        account_name, username = label.split(":", 1)
        if not account_name or not username:
            raise ValueError("Account name and username must be non-empty")

        params: dict[str, list[str]] = parse_qs(parsed.query)

        if "secret" not in params:
            raise ValueError("URL is missing secret parameter")

        secret = params["secret"][0]
        if not secret:
            raise ValueError("Secret must be non-empty")

        # Optional parameters
        algorithm: str = params.get("algorithm", [self.DEFAULTS["algorithm"]])[
            0
        ].upper()  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        period: int = int(params.get("period", [self.DEFAULTS["period"]])[0])
        digits: int = int(params.get("digits", [self.DEFAULTS["digits"]])[0])

        if algorithm not in {"SHA1", "SHA256", "SHA512"}:
            raise ValueError(f"Unsupported algorithm: {algorithm}")

        if period <= 0:
            raise ValueError("Period must be a positive integer")

        if digits not in {6, 8}:
            raise ValueError("Digits must be 6 or 8")

        return {
            "account": account_name,
            "username": username,
            "secret": secret.upper(),
            "algorithm": algorithm.lower(),
            "period": period,
            "digits": digits,
        }

    # --------------------
    # Helpers
    # --------------------
    def _center(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
