"""
Vancouver Weekly Events Digest
--------------------------------
Uses Claude + web search to find upcoming dance, music, art, and food events
in Vancouver BC, then emails a formatted digest to amerkur@gmail.com.

Schedule: every Sunday at 9am via cron (see README in .env.example).
"""

import anthropic
import smtplib
import os
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


# ── Config ────────────────────────────────────────────────────────────────────

RECIPIENT_EMAIL = "amerkur@gmail.com"
SENDER_EMAIL    = os.environ["GMAIL_ADDRESS"]     # your Gmail address
GMAIL_APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]  # Gmail App Password


# ── Step 1: Fetch events via Claude + web search ──────────────────────────────

def fetch_events() -> str:
    """Ask Claude to search the web for this week's Vancouver events."""
    client = anthropic.Anthropic()

    today = datetime.now().strftime("%B %d, %Y")

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4096,
        tools=[{"type": "web_search_20260209", "name": "web_search"}],
        messages=[{
            "role": "user",
            "content": f"""Today is {today}. Search for upcoming events in Vancouver, BC
over the next 7 days across these four categories:

1. 💃 Dance — performances, showcases, classes, festivals
2. 🎵 Music — concerts, live music, open mics, festivals
3. 🎨 Art — gallery openings, exhibitions, art walks, installations
4. 🍽️ Food — markets, pop-ups, food festivals, special dining events

For each category find 2–4 highlights. For each event include:
- Name of event
- Date and time
- Venue and neighbourhood
- One sentence description
- Ticket price or "Free" if applicable
- Link if available

Use sources like Vancouver Is Awesome, Georgia Straight, Eventbrite,
Meetup, Tourism Vancouver, and venue websites.

Return only the final formatted digest — no preamble."""
        }]
    )

    for block in response.content:
        if block.type == "text":
            return block.text

    return "No events found this week."


# ── Step 2: Format as HTML email ──────────────────────────────────────────────

def build_email(events_text: str) -> tuple[str, str]:
    """Return (plain_text, html) versions of the email body."""
    week_of = datetime.now().strftime("%B %d, %Y")
    subject = f"🗓️ Vancouver Events — Week of {week_of}"

    # Plain text fallback
    plain = f"Vancouver Events — Week of {week_of}\n\n{events_text}"

    # HTML version
    # Convert markdown-style headers and bullets to basic HTML
    lines = events_text.splitlines()
    html_lines = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            html_lines.append("<br>")
        elif stripped.startswith("## ") or stripped.startswith("# "):
            heading = stripped.lstrip("#").strip()
            html_lines.append(f"<h2 style='color:#2c3e50;margin-top:24px'>{heading}</h2>")
        elif stripped.startswith("### "):
            heading = stripped.lstrip("#").strip()
            html_lines.append(f"<h3 style='color:#34495e'>{heading}</h3>")
        elif stripped.startswith("- ") or stripped.startswith("• "):
            item = stripped[2:]
            html_lines.append(f"<li style='margin-bottom:4px'>{item}</li>")
        elif stripped.startswith("**") and stripped.endswith("**"):
            html_lines.append(f"<strong>{stripped.strip('*')}</strong><br>")
        else:
            html_lines.append(f"{line}<br>")

    body_html = "\n".join(html_lines)

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body {{ font-family: -apple-system, Arial, sans-serif; max-width: 600px;
            margin: 0 auto; padding: 24px; color: #333; line-height: 1.6; }}
    h1   {{ color: #e74c3c; border-bottom: 2px solid #eee; padding-bottom: 8px; }}
    h2   {{ color: #2c3e50; margin-top: 28px; }}
    li   {{ margin-bottom: 6px; }}
    a    {{ color: #3498db; }}
    .footer {{ margin-top: 40px; font-size: 12px; color: #999;
               border-top: 1px solid #eee; padding-top: 12px; }}
  </style>
</head>
<body>
  <h1>🗓️ Vancouver Events<br><small style="font-size:60%;color:#888">Week of {week_of}</small></h1>
  {body_html}
  <div class="footer">
    You're receiving this because you set up the Vancouver Events Agent.<br>
    Events sourced via web search — verify details before attending.
  </div>
</body>
</html>"""

    return subject, plain, html


# ── Step 3: Send via Gmail SMTP ───────────────────────────────────────────────

def send_email(subject: str, plain: str, html: str) -> None:
    """Send the digest email via Gmail SMTP using an App Password."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = SENDER_EMAIL
    msg["To"]      = RECIPIENT_EMAIL

    msg.attach(MIMEText(plain, "plain"))
    msg.attach(MIMEText(html,  "html"))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())

    print(f"✓ Digest sent to {RECIPIENT_EMAIL}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Searching for Vancouver events...")
    events_text = fetch_events()

    print("Building email...")
    subject, plain, html = build_email(events_text)

    print("Sending...")
    send_email(subject, plain, html)


if __name__ == "__main__":
    main()
