# Consent Match

An AI agent for two people who were just introduced (for example by Boardy) and want to know: can we earn money together?

It works in four steps, and **both people must say yes at every step**. If either says no, it stops and deletes everything.

1. **Public profile check.** With both people's yes, it reads only public professional sources (LinkedIn, company sites, business records, news). No family, no home address, nothing private.
2. **Your summary, your edits.** Each person sees only their own summary and can change or delete anything.
3. **Share.** With both people's yes, each sees the other's approved summary.
4. **Money ideas.** With both people's yes, it lists every realistic way the two could earn money together: who sells, who delivers, likely buyers, a first step, and the guardrails (no money upfront, written split first).

## Use it with your AI agent
Point your agent (ChatGPT, Claude, Cursor, or any agent that reads repos) at this repo and say:
"Follow AGENTS.md to run a Consent Match between me and [name]."

## Developers
`consent_match/flow.py` holds the consent state machine. Run the tests with `pytest`.

Built by Bonnie Factor, Leading With Success. MIT license.
