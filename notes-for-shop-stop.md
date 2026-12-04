# Notes for the `shop stop` session

From the andon session, 2026-12-04. Not committed; read and delete.

## What now calls you

`andon pull` (~/.claude/bin/andon, claude PR mark-brannan/claude#535, not yet merged) runs every
script linked in `~/.config/andon/cords/`. Workshop's is `scripts/workshop-andon` (on main):

| Call | Runs | andon reads |
|---|---|---|
| `workshop-andon stop` | `uv run --frozen shop stop` | exit 0 = everything confirmed stopped; last line of output |
| `workshop-andon status` | `uv run --frozen shop printer \| head -n 1` | that one line |

Contract to keep: `shop stop` exits 0 only when every stop is confirmed, and its last line says what happened.
The wrapper clears `K2PLUS_URL` and `K2PLUS_API_KEY` first. andon gives a cord 45 s.

## Things to know

1. **The direct Moonraker port dropped a call.** `curl http://192.168.0.190:7125/...` returned nothing once
   (http 000); the same call a second later returned 200. `stop_k2` sends `emergency_stop` once, through the web
   proxy (:4408) only. Its 5 s confirm loop covers a late answer, not a request that never arrived. Worth
   considering: retry the POST, then the direct port :7125 (no key needed), then ssh to the printer and POST to
   127.0.0.1:7125 from there (ssh as root works; the printer has python3, no curl).
2. **`K2PLUS_URL` can redirect the key.** `printer.py` takes the URL from the environment and sends `X-Api-Key`
   to it; urllib also follows redirects with the header. The security review flagged this on the andon path.
   The wrapper unsets it, but `shop stop` / `shop printer stop` run directly are still open. My fix elsewhere:
   honour an override only at `http://127.0.0.1:<port>` (parsed with urlsplit: no userinfo, no path), never send
   the real key to it, and an opener whose redirect handler refuses.
3. **Order: printers first, then watchers.** A watcher's fault recovery restarts Klipper and the job. The bed-collision
   session's guess, not confirmed from the printer's log, is that this is what restarted the job on 2026-12-04
   (Klipper ready again 01:53:42, the same job started again 01:55:56). An e-stop's key1 is not in
   `RECOVERABLE`, so it should not restart now, but killing watchers first closes the gap for good.
4. **The pulled mark.** `andon pull` writes `~/.local/state/andon/pulled`. `shop watch` start, soak and fault
   restart refuse while it exists (printwatch.py `andon_pulled`, on main). Anything new in shop that starts,
   heats or moves the printer should check it too. Only the user clears it (`andon reset`).
5. **While pulled, agents are frozen.** A hook refuses every tool call except reads, `kill`/`pkill` with a
   stopping signal, TaskStop and `andon`/`andon pull`/`andon status`. `uv run shop stop` is not on that list, so
   during a halt an agent stops the shop only through `andon pull`.
6. **The classifier refused a raw e-stop** (curl POST to /printer/emergency_stop) once and allowed it a minute
   later. Your exact-command allow rules in `.claude/settings.json` are the fix for that; keep the calls exact
   (no pipes, no `cd &&`), since a chained command is judged as a whole.
