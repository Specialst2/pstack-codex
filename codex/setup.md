Choose the reasoning budget and optional model overrides for native Codex delegates. Read the [role table](../../CODEX.md#reasoning-budgets). This setup never changes the parent model, Codex configuration or repository instructions.

1. Check the native spawn schema and available model list, including supported reasoning levels. If the client cannot enumerate models, keep the session model or ask for confirmed choices. Never guess a model ID or promise an unsupported effort.
2. Read `$CODEX_HOME/pstack-models.md` (default `~/.codex/pstack-models.md`) if present. Keep existing model choices, aliases, panel sizes and order. Identify obsolete roles and unavailable choices before changing anything.
3. Ask for a budget. Name the current one. The default is large.
   - `large — xhigh reasoning`
   - `medium — high reasoning`
   - `small — medium reasoning`
4. Show every role, its model choices and effective effort from the table. Use the session model by default with the table's effort. Each extra panel seat repeats the final seat's effort. Explicit `auto` and `inherit-parent` choices leave model and effort to Codex. Offer changes and confirm the whole mapping. Mark missing diversity and unavailable cross-vendor judges. A cross-judge pool supplies one judge, never an alias.
5. Validate each selected model and effort against the native choices. Show any lower supported level and get confirmation. If a choice cannot be validated, ask again. Never install a model or add a provider.
6. After confirmation, write the preference file with one line `budget: large` (or the chosen label) and one line per overridden role, e.g. `swarm workers: inherit-parent`. Use exact table labels followed by a colon and one model ID or alias, with comma-separated entries for lists. Omit default rows. Preserve unrelated files and refuse a symlink or unrelated file at this path. Read back the settings and report the path. Future pstack delegations read this file explicitly.
