---
name: ig-account
description: >-
  Run more than one Instagram account with the pack - a personal page and a
  business page, or several clients - each with its own voice, swipe file,
  plan and posting log. Use when the user says "add my business account",
  "switch to my personal account", "which account am I on", "I run two
  accounts", "set up a second account", names an account the pack does not
  know yet, or asks to move their existing setup into a named account.
---

# ig-account

Every other skill in this pack writes in one voice from one swipe file and logs
to one history. That is right for one account and wrong for two. A personal
page and a business page have different audiences, different proof, different
things they are allowed to say and different asks, and a business reel written
in the personal voice, or logged to the personal history, poisons both.

This skill gives each account its own folder and keeps track of which one is
active. One tool lives in this folder and it runs:

```bash
python3 account.py                              # which account, which files
python3 account.py list                         # all accounts, * = active
python3 account.py new business --type business # create from a template
python3 account.py use personal                 # switch the active account
python3 account.py path                         # print the active folder
python3 account.py migrate personal             # adopt a single-account setup
```

## The layout

```
~/.claude/instagram/
    active                one line: the name of the active account
    accounts/
        personal/         voice.md  swipe.md  plan.md  log.md
        business/         voice.md  swipe.md  plan.md  log.md
```

Account names are lowercase letters, digits, `-` and `_`: `personal`,
`business`, `acme-roofing`. The handle goes inside `voice.md`, not in the name,
so a handle change does not move any files.

## Which account a skill writes for

Every skill in the pack resolves its account folder the same way, in this
order, and calls it the **account folder**:

1. **Named in the request.** "for business", "on my personal", "as
   @acmeroofing", "--account business". Match against the account names and
   the handles in each `voice.md`. This applies to that request only. It does
   not switch the active account.
2. **The active account.** The name in `~/.claude/instagram/active`.
3. **The only account.** If `accounts/` holds exactly one, use it.
4. **Several accounts and none active.** Ask which one. Do not guess.
5. **Single-account mode.** No `accounts/` folder at all: use
   `~/.claude/instagram/` itself, exactly as the pack worked before this skill
   existed.

`python3 account.py path` prints the result of 2 to 5, and
`python3 account.py path business` the result of 1.

Every draft, plan or report in a multi-account setup starts with one line
naming the account, `ACCOUNT  business (@acmeroofing)`, so a wrong voice is
caught before it is shot rather than after it is posted.

## Setting up a second account

The common case: the user has been running the pack for one account and adds
another.

1. Run `python3 account.py list`. If it says single-account mode, ask what
   the existing account is (usually `personal`) and run
   `python3 account.py migrate personal`. That moves `voice.md`, `swipe.md`,
   `plan.md` and `log.md` into `accounts/personal/` and makes it active.
   Nothing is deleted.
2. Run `python3 account.py new business --type business`. It writes
   `accounts/business/voice.md` from `voice-business.md` in this folder.
3. Fill that voice file in with the user. Faster: ask for **three of the
   business account's own reels or captions**, infer the voice, and write it.
   The business template asks for things the personal one does not: who buys,
   what they buy, who is on camera, claims the business cannot make, and what
   counts as a lead.
4. Fill in **This account** on both voice files so each one names the other.
   That is what lets `/ig-plan` keep them from posting the same idea on the
   same day.
5. Ask which one should be active, and run `use`.

Starting from nothing with two accounts is the same, minus step 1.

## Switching

"Switch to business" runs `python3 account.py use business` and says so in one
line. For a one-off ("write a caption for the business account") do not
switch: name the account in that request and leave the active one alone.

## Between the two accounts

These are the only places the accounts are allowed to touch, and only when the
request asks for it:

- **`/ig-plan`** reads the other accounts' `plan.md` and `log.md` so the same
  idea does not go out on both on the same day, and can offer a cross-post
  where **Cross-promotion** in `voice.md` allows one.
- **`/ig-repurpose`** can take a post from one account and rewrite it for the
  other: "repurpose this business reel for personal". It reads the target
  account's voice, and rewrites rather than reposting, because the two
  audiences want different things from the same idea.
- **`/ig-viral`** runs per account. A swipe file is evidence about one niche;
  the business and personal niches are rarely the same.

Never copy proof between accounts. A client result in the business voice file
is not automatically something the personal account can claim, and the
reverse.

## Never

Do not log into either account, link them, or post from either. This skill
manages folders on the user's own machine. Everything it touches is a text file
they can open.
