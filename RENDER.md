# Put NourishVille online with Render

This sets up a private test for you and a few friends. Allow about 30 minutes.

**Cost:** $7 a month for the server and $0.25 for 1 GB of storage, from Render's price page on 26 December 2026. Claude use is extra.

**Until a lawyer has checked the terms and health privacy, use only made-up people and made-up health details.**

**Type keys and passwords only into Render. Never put them in a chat, an email or this GitHub repository.**

## Part 1: get it online

1. Create an account at [render.com](https://render.com) and add a payment card.
2. In the Render Dashboard, choose **New**, then **Blueprint**, and connect this repository. Let Render see only this one.
3. Render asks for three things:

   | Name | What to type |
   |---|---|
   | `OWNER_EMAIL` | The email you will use for your owner page |
   | `IIY_INVITE` | A code you make up. Nobody can make an account without it. Anyone with the address can try the welcome first, and that stays on their own device |
   | `IIY_TZ` | Your time zone, such as `America/New_York`, `America/Chicago`, `America/Denver` or `America/Los_Angeles` |

4. Check the list shows one web service on the $7 plan and one 1 GB disk. Press **Deploy Blueprint**.
5. When it says **Live**, open the service's **Logs** page and find "Set up the owner's sign-in". Open that link and choose a password. It works once, for one hour. Restart the service for a new one.
6. Open the **Environment** page, find `IIY_KEY`, and copy it into a password manager. **If this key is lost, everyone's log is lost, even from a backup.** Never change it on its own.
7. If the Logs page shows a WARNING about the disk, stop and fix that before anyone joins.

The app is at the `onrender.com` address at the top of the page. Your owner page is the same address with `/owner` on the end. The owner sign-in is only for that page: to play, join with a different email and your invite code.

## Part 2: connect the AI (optional, costs money)

**You can skip this.** Typed meals, photos, barcodes and food search are all free and work without it. Photos and typed meals are read on each person's own device.

This adds one button, **Estimate the whole plate with AI**, which guesses every food and amount in a photo for about 2 to 4 cents each. The Coach would use it too, but the Coach is still set to "coming soon".

1. Create an account at [platform.claude.com](https://platform.claude.com), add a small amount of credit and set a monthly spending limit.
2. Create a key, and save it in Render's **Environment** page as `ANTHROPIC_API_KEY`. The app restarts and is away for a minute or so.

The app stops the AI at 50 cents per person per day and $25 a day for everyone. Those are its own estimates, so keep the spending limit on too. Anthropic can keep what is sent to the AI for up to 30 days, so tell the lawyer.

## Barcode scanning (works already, a free key makes it better)
Scanning works without any setup. It checks two food databases. The second one, run by the US government, allows only a few lookups an hour without a key.
1. Get a free key at https://fdc.nal.usda.gov/api-key-signup.html. It arrives by email.
2. Save it in Render's **Environment** page as `FDC_KEY`.

## Part 3: optional, but do it before real clients

**Email, for password resets and address checks.** With any email-sending service, save `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` and `MAIL_FROM`. Until then, make reset links on your owner page and pass them on yourself.

**Phone alerts, if the server has a problem.** Install the free ntfy app, subscribe to a long, random topic name, and save `NTFY_URL` as `https://ntfy.sh/YOUR-TOPIC`. Test it on your owner page. These are about the server. Nobody is alerted about what a member writes, and the app tells members so.

## Part 4: try it

- [ ] Join on your phone with the invite code. Log a meal, close the page, and check it is still there on your computer
- [ ] Take a photo of some food, and send the Coach a message
- [ ] Ask a friend to join. Both turn on **Settings**, then **Other people**. Find each other in town and in the gym, and wave
- [ ] On your phone, open **Quests**, then **My routine**, then **Phone reminders**, turn them on and send yourself a test. On an iPhone, add the app to your Home Screen first
- [ ] Next morning, check the owner page shows last night's backup
- [ ] After a few days, compare your Claude bill with the costs on the owner page

## Good to know

- **Payments aren't connected.** Everyone who has the invite code uses it free. Stripe comes after the lawyer's check.
- **New code goes live by itself** when it reaches this repository's main branch.
- **Backups** run at 4am and stay on the same disk: the last 5 nights and 2 earlier Sundays. If the whole disk were lost they would go too, so download one now and then once real people join.
- **To put a backup back,** don't restore a Render disk snapshot, which can damage a database. Open the service's **Shell** page and type these, with the date you want. Everyone signs in again afterwards.

  ```
  ls /var/data/backups
  cd agents && python -m iiy restore /var/data/backups/2026-12-25.db
  ```
- **Forgot the owner's password?** In the **Shell**, type `cd agents && python -m iiy make-owner YOUR-EMAIL`. In the link it prints, put `/door` before the `#`.
- **Your own web address:** add it in Render first, then set `IIY_URL` to it, starting with `https://`.
- **To open to everyone,** delete `IIY_INVITE`.
