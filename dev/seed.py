#!/usr/bin/env python3
"""Fill the GreenMail test server with synthetic mail. Local test server only."""
import imaplib
import smtplib
import time
from email.message import EmailMessage
from email.utils import formatdate

SMTP = ("127.0.0.1", 3025)
IMAP = ("127.0.0.1", 3143)
ALEX = ("alex@example.test", "alex", "secret")

MAILS = [
    ("Maya Lindqvist", "maya@northwind.test", "Q4 roadmap review, slides attached", "Hi Alex, attaching the deck for Thursday. The pricing section still needs your numbers before I send it to the board.", True),
    ("Code Review", "notifications@forge.test", "[materialmail] Pull request #42: Dark mode tokens", "Alex wants to merge 3 commits into main from feature/dark-tokens. All checks have passed.", False),
    ("Daniel Okafor", "daniel.okafor@helios.test", "Re: Contract renewal terms", "Thanks for the quick turnaround. Legal is fine with clause 7, we only need the signature page by Friday.", False),
    ("Rail Tickets", "tickets@rail.test", "Your ticket: Zurich to Geneva, 12 December", "Your booking is confirmed. Departure 08:02, platform 7, coach 5, seat 61. Have a pleasant journey.", False),
    ("Priya Raman", "priya@studio-kite.test", "Brand refresh: three logo directions", "Sharing the three directions we discussed. My favourite is the second, it scales down better on mobile.", True),
    ("Hosting Billing", "billing@hosting.test", "Invoice 2026-11-0412 is available", "Your invoice for November is now available in your account. Total amount: EUR 34.90. Payment is collected automatically.", False),
    ("Tomas Berg", "tomas@bergfamily.test", "Dinner on Saturday?", "We are thinking of 19:30 at the new place by the lake. Anna is bringing dessert. Can you make it?", False),
    ("Weather Station", "alerts@weather.test", "Wind advisory for tonight", "Gusts up to 75 km/h expected between 22:00 and 04:00. Secure loose items on balconies and terraces.", False),
    ("Lena Fischer", "lena.fischer@medica.test", "Meeting notes and next steps", "Summary of today: 1) migrate staging by the 15th, 2) Lena drafts the runbook, 3) review on Monday.", False),
    ("Dependency Bot", "deps@forge.test", "chore(deps): update build tooling", "This pull request contains 2 updates: the build tool and its linter.", False),
    ("Nikos Papadopoulos", "nikos@radio-club.test", "Antenna work next weekend", "The new rotor arrived. If the weather holds we can mount it on Sunday morning. Bring the torque wrench.", False),
    ("Bookshop", "orders@bookshop.test", "Your order has shipped", "Good news: your order #88214 is on its way. Expected delivery Tuesday. Track it with the link in your account.", False),
    ("Sofia Marin", "sofia@atelier.test", "Photos from the workshop", "What a day. Here are my favourites, the full set is on the shared drive. Tell me which ones you want printed.", True),
    ("Security Team", "security@northwind.test", "Action required: rotate your API token", "Your personal access token expires in 7 days. Create a new one and update your deployments before then.", False),
    ("Jonas Weber", "jonas@weber-arch.test", "Floor plan v3", "Moved the kitchen wall by 40 cm as discussed and widened the hallway. Have a look and tell me what you think.", True),
    ("Calendar", "calendar@northwind.test", "Invitation: Design sync, Mon 10:00", "Maya Lindqvist invited you to Design sync. Monday 10:00 to 10:45, Room Aare or video link.", False),
    ("Elena Rossi", "elena@rossi.test", "Recipe you asked for", "Here is nonna's ragu. The secret is three hours on the lowest heat and a splash of milk at the end.", False),
    ("Status Page", "status@cloud.test", "Resolved: elevated API error rates", "The incident affecting API requests in eu-central has been resolved. Error rates returned to normal at 14:12 UTC.", False),
    ("Marc Dubois", "marc@velo.test", "Sunday ride: 80 km loop", "Route is up. Two climbs, coffee stop at km 45. Rolling at 08:30 sharp from the usual spot.", False),
    ("Newsletter", "hello@typeweekly.test", "Type Weekly #214: variable fonts in production", "This week: a field guide to variable fonts, optical sizing done right, and five new releases worth a look.", False),
    ("Anna Keller", "anna.keller@helios.test", "Budget approval", "Approved. Please book it against cost centre 4410 and send me the final quote for the files.", False),
    ("Support", "support@domains.test", "Your domain renews in 30 days", "example.org renews on 3 January. No action is needed if automatic renewal is enabled.", False),
    ("Oskar Nyman", "oskar@nyman.test", "Re: Re: Sauna schedule", "Wednesday works. I will bring birch and you bring the sausages, same as last time.", False),
    ("Monitoring", "noc@monitor.test", "Daily status report", "No critical events. Backups ok on both hosts, 2 package upgrades pending.", False),
]


def message(name, addr, subject, body, attach, to=ALEX[0], minutes_ago=0):
    m = EmailMessage()
    m["From"] = f"{name} <{addr}>"
    m["To"] = to
    m["Subject"] = subject
    m["Date"] = formatdate(time.time() - minutes_ago * 60, localtime=True)
    m.set_content(body + "\n\nBest regards,\n" + name.split()[0])
    m.add_alternative(f"<html><body><p>{body}</p><p>Best regards,<br>{name.split()[0]}</p></body></html>", subtype="html")
    if attach:
        m.add_attachment(b"%PDF-1.4 synthetic test file\n", maintype="application", subtype="pdf", filename="document.pdf")
    return m


def main():
    with smtplib.SMTP(*SMTP) as s:
        for i, (name, addr, subject, body, attach) in enumerate(reversed(MAILS)):
            s.send_message(message(name, addr, subject, body, attach, minutes_ago=(len(MAILS) - i) * 97))
        s.send_message(message("Maya Lindqvist", "maya@northwind.test", "Welcome to the work mailbox", "This is the second account, for testing the account switcher.", False, to="work@work.test"))
    im = imaplib.IMAP4(*IMAP)
    im.login(ALEX[1], ALEX[2])
    for folder in ("Sent", "Drafts", "Archive", "Spam", "Trash", "Projects", "Projects/MaterialMail", "Receipts", "Travel"):
        im.create(folder)
        im.subscribe(folder)
    im.select("INBOX")
    _, data = im.search(None, "ALL")
    ids = data[0].split()
    newest_first = list(reversed(ids))
    for n, msg_id in enumerate(newest_first):
        if n not in (0, 1, 4, 7, 13):
            im.store(msg_id, "+FLAGS", "\\Seen")
        if n in (2, 4, 14):
            im.store(msg_id, "+FLAGS", "\\Flagged")
    im.logout()
    print(f"seeded {len(MAILS)} messages for {ALEX[0]}")


if __name__ == "__main__":
    main()
