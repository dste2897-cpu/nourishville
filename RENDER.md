# Put the town online with Render

This sets up a private practice run. Allow about 30 minutes, plus time to open the accounts.

**Cost:** $7 a month for the server and $0.25 for 1 GB of storage, from Render's price page on 26 December 2026. Claude use and Stripe fees are separate.

**Until a lawyer has checked the terms and health privacy, use only made-up people and made-up health answers.**

## Part 1: get the town online

1. The code needs to be in a private GitHub repository, with `render.yaml` at the top level.
2. Create an account at [render.com](https://render.com) and add a payment card.
3. In the Render Dashboard, choose **New**, then **Blueprint**, and connect that repository. Let Render see only that one repository.
4. Render asks for three things:

   | Name | What to type |
   |---|---|
   | `OWNER_EMAIL` | The email you will sign in with |
   | `IIY_INVITE` | A code you make up. Nobody can sign up without it |
   | `IIY_TZ` | Your time zone, such as `America/New_York`, `America/Chicago`, `America/Denver` or `America/Los_Angeles` |

5. Check the list shows one web service on the $7 plan and one 1 GB disk. Press **Deploy Blueprint**.
6. When it says **Live**, open the service's **Logs** page and find "Set up the owner's sign-in". Open that link and choose a password. It works once, for one hour. If it runs out, restart the service for a new one. If it says `OWNER_EMAIL` can't be used, that address already belongs to a member: use another.
7. Open the **Environment** page, find `IIY_KEY`, and copy it into a password manager. **If this key is lost, members' messages and health answers can't be read again, even from a backup.** Never change it on its own.
8. If the Logs page shows a WARNING about the disk, stop and fix that before anyone joins.

Your town is at the `onrender.com` address at the top of the page. Your owner page is the same address with `/owner` on the end.

## Part 2: connect the services

Add each one on the **Environment** page and save. The town restarts and is away for a minute or so. **Type keys only into Render, never into a chat or email.**

**Claude, so the agents can answer**
- Create an account at [platform.claude.com](https://platform.claude.com), add a small amount of credit and set a monthly spending limit.
- Create a key and save it as `ANTHROPIC_API_KEY`.

**Phone alerts, so you hear about urgent things**
- Install the free ntfy app and subscribe to a long, random topic name nobody could guess.
- Save `NTFY_URL` as `https://ntfy.sh/YOUR-TOPIC`.
- On your owner page, open Account and press **Send me a test**. The town can't take payments until one alert has reached you, because until then nobody would hear about an emergency.

**Stripe, in test mode, so no real money moves**
- Save the test secret key, which starts with `sk_test_`, as `STRIPE_SECRET_KEY`.
- Add a webhook to `https://YOUR-ADDRESS/stripe/webhook` with `invoice.paid`, `invoice.payment_failed`, `customer.subscription.deleted`, `charge.refunded` and `charge.dispute.created`. Save its signing secret as `STRIPE_WEBHOOK_SECRET`.
- Switch on the customer portal for card changes and receipts only, with cancelling off.

**Email, for address checks and password resets**
- With any email-sending service, save `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` and `MAIL_FROM`.

## Part 3: the practice run

- [ ] Join as a made-up person with the invite code, and pay with Stripe's test card `4242 4242 4242 4242`
- [ ] Talk to the Coach, and check the replies make sense
- [ ] Join as a second person on another device. Make both visible, and wave
- [ ] Press **I don't feel right**, then **Yes, one of those**. Check your phone buzzes
- [ ] On the owner page, refund the test payment
- [ ] Next morning, check the owner's Account page shows last night's backup
- [ ] After a few days, compare your Claude bill with the number of messages sent

## Good to know

- **Every night at 4am** the town backs itself up, closes the day and runs the agents.
- **Backups** are kept on the same disk: the last 5 nights and 2 earlier Sundays. If the whole disk were lost they would go too, so download one now and then once real members join.
- **Don't restore a Render disk snapshot** over the town. Render warns that this can damage a database. Put back one of the town's own backups instead. Open the service's **Shell** page and type these, with the date you want:

  ```
  ls /var/data/backups
  cd agents && python -m iiy restore /var/data/backups/2026-12-25.db
  ```

  What was there before is saved first. Everyone signs in again. Then check Stripe for payments, refunds and cancellations made since that date: the backup doesn't know about them. Refunds that were waiting in the backup can't be paid from the app, in case they were already paid.
- **Forgot the owner's password?** In the **Shell**, type `cd agents && python -m iiy make-owner YOUR-EMAIL` and open the link it prints.
- **Your own web address:** add it in Render first, then set `IIY_URL` to it, starting with `https://`, and change the address of the Stripe webhook. Until then the town refuses visitors at that address.
- **If the disk fills up,** you get a warning when less than a fifth is free. Make it bigger in Render.
- **To go from test to real payments,** start with an empty town: test payments and real ones must not mix. Set `IIY_DB` to `/var/data/live.db`, put in the live Stripe key and a new live webhook secret in the same save, and set up your owner sign-in again from the Logs page.
- **To open to everyone,** delete `IIY_INVITE`.
