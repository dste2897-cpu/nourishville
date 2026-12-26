# Invest In You: the agents

Members are the stock. Showing up moves their share price, and turning up for a 12-week term pays a dividend. Seven agents run it. The app in `../app` plugs into them.

## The agents

| Agent | Who sees it | Job |
|---|---|---|
| Broker | New people | Welcomes them, asks the health questions, opens their listing |
| Coach | Members | Answers messages, builds plans, logs workouts, handles pauses and cancellations |
| Analyst | Members | Writes a weekly market report |
| Host | Community | Reviews every post before it shows |
| Watch | Members | Notices who has gone quiet and offers an easy way back |
| Treasurer | Owner | Tracks profit, queues dividends for approval |
| Manager | Owner | Checks the other agents, writes the daily brief |

## How a share price moves

| What happens | Price |
|---|---|
| Workout done | +0.6% |
| Check-in | +0.1% |
| Personal best | +0.4% |
| Hit the week's plan | +0.6% |
| Each planned workout missed | -0.6% |
| More than one extra workout in a week | 0 |

Body weight never counts. Pauses and safety holds freeze the price. A sector's numbers stay hidden until it has 5 members, and members appear to others only if they choose to, by ticker.

## What only the owner can do

Approve dividends, refunds and health reviews, clear safety holds, and switch the agents off. No agent can move money. When you approve a refund or dividend, it is sent through Stripe.

## Run it

```bash
pip install -r requirements.txt
python -m pytest
python -m iiy demo        # a made-up market to explore
python -m iiy             # every command
```

Live conversations need Claude API access, billed by use: `ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart`

Run `python -m iiy nightly` once a day, late in the evening. Prices, dividends, plans and limits are all in `iiy/config.py`.

## The app

`app/index.html` is the whole app: member, new visitor and owner screens. `app/server.py` runs it on these agents.

```bash
cd ../app
pip install -r requirements.txt
uvicorn server:app --port 8000        # then open http://localhost:8000
python make_preview.py                # rebuild the clickable demo in app/preview
```

To try it with made-up members, start it with `IIY_DEMO=1`. It prints an owner and a member sign-in.

### Sign-in

Members sign up with an email and password. Passwords are stored only as salted scrypt hashes. Make the owner's sign-in once with `python -m iiy make-owner you@example.com`, run from `agents/` with the same `IIY_DB` file, and open the link it prints. With email set up, new members confirm their address before paying and reset their own passwords. You can also make a one-time link on the Members screen.

### Payments (Stripe)

Start with Stripe's test mode, where no real money moves.

1. In Stripe, copy the secret key and set it as `STRIPE_SECRET_KEY`.
2. In Stripe, add a webhook to `https://YOUR-ADDRESS/stripe/webhook` with these events: `invoice.paid`, `invoice.payment_failed`, `customer.subscription.deleted`. Set its signing secret as `STRIPE_WEBHOOK_SECRET`.
3. In Stripe, switch on the customer portal, for card changes and receipts only. Leave cancelling off there, because the app handles it.
4. Set `IIY_URL` to the public `https://` address.

Keep both keys out of the code and out of chats. A member's stock opens only when Stripe's signed message confirms the payment. Approving a refund or dividend on the Today screen sends that money through Stripe straight away.

Behind a hosting company's proxy, run uvicorn with `--proxy-headers` and `--forwarded-allow-ips` set to that proxy, so sign-in limits see each visitor's own address. Run one copy of the server only.

### Email

Works with any provider that offers SMTP. Set `SMTP_HOST`, `SMTP_PORT` (587 or 465), `SMTP_USER`, `SMTP_PASSWORD` and `MAIL_FROM`. The connection is always encrypted.

### Alerts on your phone (ntfy)

1. Install the free ntfy app and subscribe to a long, random topic name that nobody could guess.
2. Set `NTFY_URL=https://ntfy.sh/YOUR-TOPIC`. If you protect the topic with an account, also set `NTFY_TOKEN`.
3. On Android, turn on "Instant delivery" for the topic and let it override Do Not Disturb, or alerts can arrive late or silently. On iPhone, allow notifications for ntfy, including in any Focus mode you use at night.
4. In the app, open Account as the owner and press "Send me a test".

Urgent alerts repeat every 15 minutes until marked handled, 12 times at most. If the phone alert fails, email is used. They never contain a name or a reason.

### Encryption

`python -m iiy new-key` prints a key. Set it as `IIY_KEY`. It locks members' messages, health answers, goals, alerts, agent memory and logs before they reach the disk. The server won't start on a public address without it, and no command opens an encrypted database without the right key.

**Keep a copy of the key somewhere safe, away from the database and its backups. If it is lost, that text can't be recovered.** To change keys, set `IIY_KEY=newkey,oldkey`. Names, emails, tickers, prices, workout dates and payments are not encrypted by this, so choose hosting with disk encryption too.

## Not built yet

Hosting, rejoining after cancelling, data export and deletion, and Apple or Google store versions. Don't put real members in before hosting and a legal check are done.
