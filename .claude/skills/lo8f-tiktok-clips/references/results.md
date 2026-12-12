# Clip results: what works on each platform

The running record for the results review (SKILL.md, step 7). Read it before choosing clips. Add an entry after every batch.

Figures are ranks and multiples of that platform's median views, never raw counts: this repository is public, and Metricool keeps the raw numbers. A note in "What works here" stays a hypothesis until two batches agree; the count of batches behind each note is in brackets.

## What works here

### Instagram Reels
- **Winner takes almost everything.** One Reel did about 90 times the median; the next best, in two batches, reached 4 times. Expect most Reels to sit near the floor and choose for the one that can break out. [2 batches]
- **The viewer's own hidden money problem, with a number from real data in the first line**, is what broke out (see "The reference clip" in SKILL.md). It was shared and saved far more than anything else, and the fewest people skipped it in the first three seconds. [1 batch]
- **A money number alone is not it.** "$3 million in revenue. 3% margin." (clinic owners, episode 69) was the best of its batch at 4 times and was passed on less per view than three of the four episode 68 Reels. (Claude's reading: the reference names a habit the viewer has; this one describes someone else's business.) [1 batch]
- **A first-person story keeps people watching and is not passed on.** David's own story (Nov 18) had the longest watch per view of its month, the guest's 51 % story (Dec 9) the lowest skip rate of its batch, and neither was shared. [2 batches, measured two ways]
- Reels about the product or app had the highest skip rates of November [1 batch, tangled with the change from ten hashtags to five on Dec 1]; the cybersecurity clip had the highest of episode 69's three.
- Not yet tried here as designed: a confession in the first person burned into the title ("I held back my own pay."), on a clip about the owner's own money. On Dec 9 only the caption opened in the first person.

### TikTok
- **A flat floor, then a jump.** Eight of ten clips (episode 68) and all three of episode 69 landed within about a third of the median whatever the hook or subject. [2 batches]
- **Only the hidden habit has left the floor:** the two clips about owners holding back their own pay. A statistic about owners' margins and pay ("$3 million in revenue. 3% margin.") stayed on it, so it is that habit, not money in general. [1 batch each way]
- **The first person beats the statistic.** "I held back my own pay. Told no one." did about 17 times the median against about 5 for "1 in 4 owners delayed their own pay." (different days and hours). On episode 69, at the same hour on consecutive days, the guest's first-person story did 1.3 times against 0.9 for the statistic clip: different subjects, both on the floor, a small difference. [2 batches lean the same way; not yet shown on one subject at one hour]
- Likes and shares are too few to read yet.

### YouTube Shorts
- **Steps at first, then a long tail.** Four days after posting, the best Short is about twice the median and the worst a fifth to a third of it. The good ones keep collecting: the top two of episode 68 doubled their multiple between day 4 and day 9. Look again after two weeks before calling a Short. [2 batches for the spread, 1 for the tail]
- **Two numbers in the title help a subject the audience wants and do not rescue one it does not.** Episode 68's two-number titles took 2.2, 1.8 and 1.4 times; all three of episode 69's had them and took 1.7, 1.1 and 0.2. [2 batches]
- **The owner's own money leads:** the pay confession (2.3) on episode 68; "$3 Million In Revenue. 3% Margin." (1.7) on episode 69, which also kept viewers for a larger share of its length than any Short of the five weeks before. **Technology and the guest's biography are at the bottom:** an AI opinion and the guest's biography about 0.3 each, a cybersecurity warning 0.2. [2 batches]
- Every Short has a designed cover since Dec 8 2026 (SKILL.md, step 3b). The first three ranked 4th, 7th and 12th of the last thirteen Shorts, so the cover has not moved the numbers in a way that shows. [1 batch, with no Short without a cover inside it to compare]

### On all three
- The subject matters more than the wording: the owner's own pay was first on every platform on episode 68, and on episode 69 one title form gave both a top-third Short and a bottom one. [2 batches]
- Technology (AI, cybersecurity) and the guest's career have been at or near the bottom of their batch on Instagram and Shorts both times; on TikTok they sit on the floor with everything else. [2 batches]
- The platforms disagree about the rest: the money statistic led episode 69 on Instagram and Shorts and was last on TikTok, where the guest's first-person story led. [1 batch]

## Log

### Dec 7 2026: episode 68 (guest), ten clips, Nov 30 to Dec 3

Posted: ten Shorts, ten TikToks, four Reels. Reviewed four days after the last post.

| Clip (hook) | Kind of hook | About | Instagram | TikTok | YouTube Shorts |
|---|---|---|---|---|---|
| 1 in 4 owners delayed their own pay | statistic | the viewer, money | 91× | 4.8× | 1.0× |
| I held back my own pay. Told no one. | confession | the viewer, money | not posted | 16.9× | 2.3× |
| 77% say they're good. Only 44% are. | two numbers | the viewer, money | not posted | 1.0× | 2.2× |
| One button. Six loan offers. | two numbers | banking system | not posted | 1.1× | 1.8× |
| One petition. 25 interviews in 5 days. | two numbers | the guest's story | not posted | 0.9× | 1.4× |
| Make the calculation. Then take the risk. | advice | the viewer | 2.9× | 0.9× | 1.0× |
| Who do you tell you lost $30,000? | question | the viewer, isolation | 3.9× | 1.0× | 0.6× |
| Opinions get ignored. Data gets the stage. | claim | marketing | not posted | 0.8× | no row in Metricool |
| AI read your financials. Now what? | question | technology | not posted | 1.0× | 0.3× |
| He turned down Carney's campaign | the guest's biography | the guest | 2.5× | 1.0× | 0.3× |

Medians: Instagram over the eleven Reels since Nov 11, TikTok and Shorts over the episode's own clips.

What it showed:
- The owner-pay subject was first everywhere. On Instagram the gap is enormous; on Shorts it is a narrow lead.
- The Instagram pick for Dec 3 was made without numbers, and avoided the pay subject so as not to repeat the first Reel. It did under a twentieth of the reference. Repeating a winning subject is the better bet.
- All four episode 68 Reels beat every earlier Reel in the window except one. The earlier ones were solo and product clips with ten hashtags, so the cause is not separable yet.

Tests for the next batch (one per platform):
- **Instagram:** give the slot to the clip closest to the reference and write its hook as a confession in the first person. The Instagram file carries the same title lines as the YouTube file (`hookstyle.py` draws both from its second argument), so that clip's YouTube title is the confession too, and the Reel caption opens the body with it. Confirmed if it passes 5 times the median.
- **TikTok:** take two clips about money in the owner's own pocket, open one with a first-person confession and the other with a statistic, and post them at the same hour on consecutive days (say so in the proposed times: it is the one exception to spreading clips across the day). The remaining clips are free. With five clips or more, two of each. Confirmed if the confession leads again.
- **YouTube Shorts:** title every Short with two numbers set against each other where the clip has them. Confirmed if those titles take the top half again.

### Dec 12 2026: episode 69 (guest, two guests), three clips, Dec 8 to Dec 10

Posted: three Shorts, three TikToks, three Reels. The plan had one Reel; David added the second on Dec 9 and the third on Dec 10. Reviewed three days after the last Short and TikTok; the third Reel was two days old, so its figure is early.

| Clip (hook) | Kind of hook | About | Instagram | TikTok | YouTube Shorts |
|---|---|---|---|---|---|
| $3 million in revenue. 3% margin. | statistic, two numbers | the viewer, money (owners' margin and pay) | 4.0× | 0.9× | 1.7× |
| He owned 51%. It sold for $10 million. | the guest's own story; the TikTok hook and the Reel caption open in the first person | a partnership gone wrong, with a rule for the viewer | 1.8× | 1.3× | 1.1× |
| 6 months in your inbox. Then one wire. | two numbers | a threat to the viewer's money (email fraud) | 1.3× (two days old) | 1.0× | 0.2× |

Medians: Instagram over the same eleven Reels as the last entry (Nov 11 to Dec 4), TikTok over the ten episode 68 TikToks, Shorts over the ten Shorts before this batch. The Shorts column is read from the public view counters, because Metricool had no row for the second clip's Short (it had none for one episode 68 Short either); for the two it does list, Metricool's own figures give 1.5× and 0.2×. The older clips had nine days or more to collect views and these had three or four, which works against this batch, most of all on Shorts.

What it showed:
- **The money statistic was the batch's best on Instagram and Shorts and its worst on TikTok.** On Instagram it drew level with the second-best episode 68 Reel and stayed under a twentieth of the reference; it was shared and saved less per view than three of the four episode 68 Reels. On Shorts viewers stayed for a larger share of it than of any Short in the five weeks before.
- **The guest's first-person story led on TikTok and was middling elsewhere.** On Instagram it had the lowest skip rate of the three and was not shared.
- **The cybersecurity warning missed.** Bottom of the batch on Instagram (the highest skip rate) and on Shorts, where the average view lasted about a fifth of the clip; on TikTok it sat on the floor like the others. A threat to the viewer's money, framed with two numbers, did not make a technology subject travel. That pick was Claude's.
- Nothing came near the reference clip. What this batch did not have is a moment where someone admits to a private habit with their own money.

How the three tests came out:
- **Instagram** (confession on the clip closest to the reference, 5 times the median to confirm): not run as designed. The closest clip opened on a statistic and reached 4.0×. The first person appeared only in the second Reel's caption, on a clip that is not about the owner's own money, with the third-person title burned into the picture: 1.8×. Still open.
- **TikTok** (confession against statistic, same hour, consecutive days): the first-person clip led, 1.3× against 0.9×. Both are on the floor and the subjects differ, so it leans the same way as episode 68 without settling it.
- **YouTube Shorts** (two numbers in every title, top half to confirm): two of three finished above the median and one far below. The title form helps; the subject decides.

Also new in this batch, and not separable from the rest: every Short had a designed cover (the first one's was uploaded some hours after it went out), and the clips were cut in the sandbox without Studio Sound. The statistic clip held viewers better than any earlier Short, so there is no sign the sound cost anything.

Tests for the next batch (one per platform):
- **Instagram:** when mapping the episode, look first for a moment where the guest or David admits, in the first person, to something done in private with the owner's own money (pay, debt, a loss, a bill left unpaid). That clip gets the Reel slot and the admission itself is the title burned into the picture and the first line of the caption. If the episode has no such moment, say so in the plan. Confirmed if it passes 5 times the median.
- **TikTok:** write every TikTok hook in the speaker's own first person where the clip allows it (the TikTok hook is drawn separately from the YouTube title, so the Short keeps its two numbers). Confirmed if at least one clip leaves the floor, twice the median or more.
- **YouTube Shorts:** every Short is about the owner's own money; none about technology, security or the guest's career. Keep the two-number titles. Confirmed if no Short of the batch finishes under half the median. Read this batch's Shorts again at two weeks, with the next review, to see what the tail did.
