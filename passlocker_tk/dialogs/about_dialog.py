import customtkinter as ctk
import webbrowser


class AboutDialog(ctk.CTkToplevel):
    def __init__(
        self,
        parent,
        *,
        title,
        version,
        author,
        github_url,
        description,
    ):
        super().__init__(parent)

        self.title("About")
        self.resizable(False, False)

        # Modal
        self.transient(parent)
        self.grab_set()

        self._build_ui(
            title=title,
            version=version,
            author=author,
            github_url=github_url,
            description=description,
        )
        self._center(parent)

        self.bind("<Escape>", lambda _: self.destroy())
        self.wait_window()

    # --------------------
    # UI
    # --------------------
    def _build_ui(self, *, title, version, author, github_url, description):
        frame = ctk.CTkFrame(self)
        frame.pack(padx=24, pady=24)

        # Title
        ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=20, weight="bold")).pack(
            anchor="w"
        )

        # Version / Author
        ctk.CTkLabel(frame, text=f"Version {version}\n{author}", justify="left").pack(
            anchor="w", pady=(4, 12)
        )

        # Description
        ctk.CTkLabel(frame, text=description, justify="left", wraplength=420).pack(
            anchor="w", pady=(0, 12)
        )

        # GitHub link
        self._link(frame, text="Source code on GitHub", url=github_url).pack(
            anchor="w", pady=(0, 6)
        )

        # License link
        self._link(
            frame,
            text="Licensed under CC-BY-NC-SA-4.0",
            url="https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode",
        ).pack(anchor="w", pady=(0, 16))

        # Close button
        ctk.CTkButton(frame, text="Close", width=120, command=self.destroy).pack(
            anchor="e"
        )

    # --------------------
    # Helpers
    # --------------------
    def _link(self, parent, *, text, url):
        lbl = ctk.CTkLabel(parent, text=text, text_color="#4ea1ff", cursor="hand2")
        lbl.bind("<Button-1>", lambda _: webbrowser.open(url))
        return lbl

    def _center(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
