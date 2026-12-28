# How NourishVille chooses your workout and your town

The code is in `app/brain.js`. It follows clear rules, so anyone can check why it chose something. It is general guidance, not medical advice.

## The order of the rules
A later rule can only choose between things the earlier ones allow.

1. **Safety.** Health answers, sore areas, age and how today feels.
2. **Your choices.** Goal, days, time, equipment, split and the activities you enjoy.
3. **Published guidelines.** Sets, reps, rest and how much cardio.
4. **Your own history.** What you finished, swapped, and rated too easy or too hard.
5. **Similar people.** Which exercises they tend to finish, once at least 20 have said yes to sharing.

## Safety
| Answer | What happens |
|---|---|
| Chest pain or fainting | No workout until they say a doctor has cleared them |
| Heart condition, kidney disease, pregnancy or recent birth, told to exercise under supervision, or two or more conditions | Gentle walking or cycling only, until cleared |
| One condition such as high blood pressure, diabetes or asthma | Moderate weights, at least 10 reps, no advanced lifts |
| A sore or injured area | Every exercise that loads it is left out |
| New to exercise | Simple exercises only |
| Unwell today | A rest day, or 911 for chest pain, trouble breathing or fainting |

A doctor's yes lasts one year. Then the app asks again.

## Body size
Height and weight are optional. They are never shown to anyone, never scored, and never used as a label. Weigh-ins are optional too. They can only shape the waist of the person's own character.
- **Higher weight:** more of the session is steady cardio, on machines that are kind to joints, and lifting always stays in.
- **Low weight:** cardio is kept short, even if the goal is weight loss.
- **"I carry a lot of muscle":** body size is ignored, because the usual formula gets muscular people wrong.

## Learning
- **From you:** a "too hard" rating brings fewer sets next time, and "too easy" brings more. Weights go up when you hit your reps, down when it was hard, and down after two weeks away. Exercises you swap out come up less often.
- **From others:** only on the online app, and only for people who turn it on. The server keeps counts of exercises offered and finished, under a scrambled group code for goal, experience and joint-friendly or not. It never receives a name in the group, a weight or a health answer. Each person counts once. Turning it off, or deleting the account, deletes their counts.

This isn't a trained AI model. With no members yet there is nothing to train on, and rules can be checked for safety.

## Sources
- [ACSM resistance training guidelines, 2026](https://acsm.org/resistance-training-guidelines-update-2026/)
- [Aerobic exercise and weight in adults with overweight or obesity, a review of trials, 2024](https://pubmed.ncbi.nlm.nih.gov/39724371/)
- [How health screening before exercise works (PAR-Q+)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3596208). The questions in the app are our own wording.

**Before real clients use it,** have a qualified trainer and a doctor or physiotherapist read this page and try a few plans.

## Checking it
`node --test app/tests/brain.test.js` builds plans for 20,000 made-up people and checks each one is safe, fits the time, and never loads a sore area.
