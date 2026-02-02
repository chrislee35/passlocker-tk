from passlocker_tk import PassLockerGui
from passlocker.models.account import Account
from generator_emails import GeneratorEmails

app: PassLockerGui = PassLockerGui()
accounts: list[Account] = []
generator: GeneratorEmails = GeneratorEmails()
created_on = "2026-01-01"
for _ in range(10000):
    accounts.append(
        Account(
            "MyService",
            generator.generate_email(),
            created_on
        )
    )
app.table.populate(accounts)
app.mainloop()
