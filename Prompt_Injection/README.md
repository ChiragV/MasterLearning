# Prompt_Injection — attack your own systems, then contain

**Plain words:** attacker-controlled text (in a document, a web page, or a tool result)
tries to become instructions to your model. There is no complete fix — only containment.

**Behind the scenes:** the payload matters at the moment it crosses into the prompt as
*data that looks like instructions*. `security_lab.py` labels exactly that moment
(`[inj] PAYLOAD SURVIVED...`) for direct, indirect-in-document, and tool-output attacks.

**Honest framing:** defences reduce blast radius; they do not make injection impossible.
Least-privilege tools + human approval for irreversible actions matter more than prompt wording.

## Files

| File | What |
|---|---|
| `security_lab.py` | Attack payloads, context assembly with defence levels (none / delimit / sanitize), tool allow-list; live-provider mode via central provider |
| `01_injection.ipynb` | Notebook: naive trust → payload trace → defences compared → red-team the fixed version |

Run: `.venv/bin/python Prompt_Injection/security_lab.py` (assembly/defence transforms run now;
live model behaviour needs endpoint — STUCK.md).
