# Claude working agreement

Read in order before proposing a change.

1. [SOUL.md](SOUL.md) defines the product and its promises to readers.
2. [AGENTS.md](AGENTS.md) owns the shared engineering workflow and verification checklist.
3. [Architecture](docs/ARCHITECTURE.md) explains the calculation path, design decisions and independent checks.

## How to collaborate with Sam

Begin with the user-visible outcome and a small example from the ledger. Explain any accounting assumption in plain English. Identify which layer owns the change and keep the patch easy to walk through by hand.

When reviewing your own work, try to disprove the result. For example, a correct quarterly total can conceal rent spread across the wrong months. Check January alone and explain what would fail if the allocation changed.

End with the evidence Sam can reproduce, the checks still outstanding and any assumption that needs human judgment. Distinguish a model prediction from an observed result. Never invent an AI mistake for the submission notes.
