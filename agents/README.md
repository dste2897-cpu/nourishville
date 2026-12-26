# Invest In You: the agents

A fitness membership set in a cozy town. Members work out beside each other in its rooms, and turning up for a 12-week term earns part of their fee back. Seven agents run it. The app in `../app` plugs into them.

## The agents

| Agent | Who sees it | Job |
|---|---|---|
| Greeter (`broker`) | New people | Welcomes them, asks the health questions, signs them up |
| Coach | Members | Answers messages, builds plans, logs workouts, handles pauses and cancellations |
| Analyst | Members | Writes a weekly report |
| Host | Community | Reviews every post before it shows |
| Watch | Members | Notices who has gone quiet and offers an easy way back |
| Treasurer | Owner | Tracks profit, queues show-up rewards for approval |
| Manager | Owner | Checks the other agents, writes the daily brief |

## How the town works

- **Rooms:** gym, yoga studio, dance hall, lakeside path. A member picks a spot and a length, and the server keeps the clock.
- **Coins:** one a minute up to 60 a day, 20 for a rest day (2 a week), 5 for each small habit. They buy clothes and furniture, are never sold and have no cash value.
- **Pool:** every minute anyone moves adds one. It opens at 1,500.
- **Workouts:** 10 minutes or more in a day counts as one workout towards the show-up reward.
- **Neighbours:** members are hidden until they choose to be seen. Others then get their town name, character and minutes left, nothing else.
- **"I don't feel right":** stops the session and puts it on the owner's list. Chest pain, trouble breathing or faintness also puts training on hold and sends an urgent alert. Only a person can lift a hold. If no alert can go out, the member is told so and is not left waiting.
- **Warning words:** `iiy/safety_patterns.json`. The server and the page both read this one file.

The rules are in `iiy/town.py` and the numbers in `iiy/config.py`. The code still says "ticker" for town name and "dividend" for the show-up reward. The nightly share price from the earlier stock idea is still worked out but shown to nobody. That whole version is kept in `../stock-version`.

## What only the owner can do

Approve show-up rewards, refunds and health reviews, clear safety holds, and switch the agents off. No agent can move money. When you approve a refund or reward, it is sent through Stripe. If the connection drops half way, press the same button again: it checks Stripe first and can't pay twice.

## Run it

```bash
pip install -r requirements.txt
python -m pytest
python -m iiy demo        # made-up members to explore
python -m iiy             # every command
```

Live conversations need Claude API access, billed by use. Set `ANTHROPIC_API_KEY`. Daily spending limits for members, new people and the nightly work are kept apart, in `iiy/config.py`.

The server runs the nightly work by itself at 4am in `IIY_TZ`, makes up missed nights, and keeps 7 backups (the last 5 nights and 2 earlier Sundays) in a `backups` folder next to the database. `python -m iiy nightly` does any missed nights by hand. `python -m iiy restore FILE` puts a backup back, saving what was there first. Prices, show-up rewards, plans and limits are all in `iiy/config.py`.

## The app

`app/index.html` is the town, for visitors and members. `app/owner.html` is the owner's side, at `/owner`. `app/server.py` runs it on these agents.

```bash
cd ../app
pip install -r requirements.txt
uvicorn server:app --port 8000        # then open http://localhost:8000
python make_preview.py                # rebuild the clickable demo in app/preview
```

To try it with made-up members, start it with `IIY_DEMO=1`. It prints an owner and a member sign-in, and a minute passes every second.

### Sign-in

Members sign up with an email and password. Passwords are stored only as salted scrypt hashes. Make the owner's sign-in once with `python -m iiy make-owner you@example.com`, run from `agents/` with the same `IIY_DB` file, and open the link it prints. With email set up, new members confirm their address before paying and reset their own passwords. You can also make a one-time link on the Members screen. If you forget the owner's password, run `make-owner` again with the same email.

### Payments (Stripe)

Start with Stripe's test mode, where no real money moves.

1. In Stripe, copy the secret key and set it as `STRIPE_SECRET_KEY`.
2. In Stripe, add a webhook to `https://YOUR-ADDRESS/stripe/webhook` with these events: `invoice.paid`, `invoice.payment_failed`, `customer.subscription.deleted`, `charge.refunded`, `charge.dispute.created`. Set its signing secret as `STRIPE_WEBHOOK_SECRET`.
3. In Stripe, switch on the customer portal, for card changes and receipts only. Leave cancelling off there, because the app handles it.
4. Set `IIY_URL` to the public `https://` address.

Keep both keys out of the code and out of chats. The town opens for a member only when Stripe's signed message confirms the payment. On a public address, payments stay closed until one alert has reached the owner. Approving a refund or reward on the Today screen sends that money through Stripe straight away.

Behind a hosting company's proxy, run uvicorn with `--proxy-headers` and `--forwarded-allow-ips` set to that proxy, so sign-in limits see each visitor's own address. Run one copy of the server only.

### Email

Works with any provider that offers SMTP. Set `SMTP_HOST`, `SMTP_PORT` (587 or 465), `SMTP_USER`, `SMTP_PASSWORD` and `MAIL_FROM`. The connection is always encrypted.

### Alerts on your phone (ntfy)

1. Install the free ntfy app and subscribe to a long, random topic name that nobody could guess.
2. Set `NTFY_URL=https://ntfy.sh/YOUR-TOPIC`. If you protect the topic with an account, also set `NTFY_TOKEN`.
3. On Android, turn on "Instant delivery" for the topic and let it override Do Not Disturb, or alerts can arrive late or silently. On iPhone, allow notifications for ntfy, including in any Focus mode you use at night.
4. In the app, open Account as the owner and press "Send me a test".

Urgent alerts repeat every 15 minutes for 3 hours, then every hour, until marked handled. If the phone alert fails, email is used. They never contain a name or a reason.

### Encryption

`python -m iiy new-key` prints a key. Set it as `IIY_KEY`. It locks members' messages, health answers, goals, goal area, equipment, alerts, agent memory and logs before they reach the disk. The server won't start on a public address without it, and no command opens an encrypted database without the right key.

**Keep a copy of the key somewhere safe, away from the database and its backups. If it is lost, that text can't be recovered.** To change keys, set `IIY_KEY=newkey,oldkey`, run `python -m iiy rekey`, then set `IIY_KEY=newkey`. Keep the old key as long as you keep backups made with it. Names, emails, town names, plans, memberships and holds, workout dates, habits, coins and payments are not encrypted by this, so choose hosting with disk encryption too.

## Not built yet

The food side runs in the browser only: nothing in it reaches this server yet. Also missing: community posts in the town (the Host agent and server support them, the page has no screen for them), rejoining after cancelling, data export and deletion, and Apple or Google store versions. Don't put real members in before the practice run and a legal check are done. To put it online, follow `../RENDER.md`.
