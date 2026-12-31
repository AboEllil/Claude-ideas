# Nightly strategy research - protocol

Every night (about 1:36 a.m. Cairo time) a fresh session spends about one hour testing ONE new strategy idea
for US halal stocks, Egyptian (EGX) stocks or halal crypto, and reports honestly whether it is worth anything.
The owner (Mo) asked for this on 31 Dec 2026. Read ../../../CLAUDE.md first: its hard rules apply to every run.

## Which idea tonight
1. Open `IDEAS.md`. Take the first idea marked `[ ]` for tonight's market:
   Saturday and Tuesday = Crypto, Sunday and Wednesday = EGX, Monday and Thursday = US,
   Friday = any market, or a new idea found by research (add it to `IDEAS.md` first).
   If tonight's market has no open idea, take the first open idea of any market.
2. Check `LOG.md` and the "What the tests proved" list in CLAUDE.md: never repeat a tested idea.
3. Marked `[~]` = unfinished on an earlier night: finish it first.
4. Ideas marked (SEC) need SEC EDGAR data, which requires the `SEC_USER_AGENT` environment variable. If it is not
   set, skip that idea tonight and take the next one; never invent a contact or use the owner's email.
   Ideas marked (needs host) need a website the environment does not allow yet: skip them and say so.

## How to test (no exceptions)
- **Halal only**: long-only, no leverage, no shorting, no options or futures. Cash earns 0%.
  Universe from `lab/research_data.py` (`prices("US" | "EGX" | "Crypto")`): Shariah-checked US stocks,
  halal-business-screened EGX stocks, the halal-filtered crypto list. Liquid assets only (`MIN_VALUE`).
- **No look-ahead**: decide at the close, trade at the next close (`portfolio_returns` does this). Use only data
  known on the day (fundamentals by filing date, as `lab/sec_fundamentals.py` does).
- **Costs**: `COST` per side (US 0.05%, EGX 0.25%, crypto 0.10%).
- **Pre-register before running**: write the rule, the baseline and the pass rule in the script's docstring
  first. At most 3 settings may be tried, chosen on 2016-2020 only.
- **Periods**: TRAIN 2016-2020 (choose), TEST 2021-today (judge). Crypto may start in 2018 if data is thin.
- **Default pass rule** (use it unless the idea needs a different, stricter one): in BOTH periods the strategy's
  Sharpe is higher than the baseline's AND its worst drop is no more than 5 points deeper. Baseline = the market's
  current dashboard rule (US 200-day trend, EGX swing stack, crypto arrow + squeeze + weekly) or buy & hold of the
  same universe, whichever is the stronger yardstick for that idea - say which.
- Report trades, win rate, average trade, CAGR, Sharpe, max drawdown, time invested, for both periods.
- Many ideas get tested over time, so one PASS can be luck: a PASS is only a candidate for forward tracking.

## Time box (about 1 hour)
- Data loading takes about 3 minutes for all markets; load only tonight's market.
- Keep the code simple and vectorised. If the test is not finished after about 50 minutes, write what exists,
  mark the idea `[~]` with a note, and stop.

## What to write and save
1. `research/<YYYY-MM-DD>_<short-name>.py` - the test (pre-registered docstring at the top).
2. `reports/research/<YYYY-MM-DD>_<short-name>.md` - results table, verdict (PASS / FAIL / UNFINISHED) and
   3-5 plain-language lines on what it means for the owner.
3. One new row at the top of the table in `LOG.md`.
4. In `IDEAS.md` mark the idea `[x]` (tested) or `[~]` (unfinished), with the date. Add any new idea the
   test suggested at the end of the right market's list.
5. Commit everything with the message "Nightly research: <idea> (<verdict>)" and push to origin
   ccr-d992bbe8-x2j2mh (retry up to 4 times on network errors).

## Never
- Never change the dashboard, the daily scanner's rules, the scheduled tasks or CLAUDE.md's hard rules.
  A PASS is reported to the owner, who decides. (Adding a line to the "What the tests proved" list in CLAUDE.md
  for a PASS is fine.)
- Never present in-sample or hindsight numbers as results. Never tune more than 3 settings.
- Never trade, place orders, or use the owner's broker or account connectors.

## The reply (sent to the owner's phone)
Write it in Egyptian Arabic, short and plain, numbers in Western digits:
the idea in one line, the market, the verdict, the key numbers vs the baseline for 2016-2020 and 2021-today,
and one line on what it means for him. If PASS: say it is a candidate to watch, not a rule yet.
