# Matrix

Use a dedicated Matrix account to read and reply in selected unencrypted rooms.
The package uses the Harness ASP runtime and Python's standard library. Only
outbound HTTPS access to the homeserver is needed.

## Connect

1. Join the rooms with the bot account. Use room IDs such as `!abc:example.org`,
   not aliases. Everyone in each selected room can provide input to the agent.
2. Run `the-harness install ./packages/matrix --link --yes` from the repository.
3. Add Matrix in Channels. Enter the HTTPS homeserver URL, full bot ID
   (`@bot:example.org`), comma-separated room IDs and access token. The token
   is supplied through the credential store as `MATRIX_ACCESS_TOKEN`.
4. Wait for the account to come online and mention the bot with a Matrix
   client that sends structured mentions.

For standalone use, set `MATRIX_HOMESERVER`, `MATRIX_USER_ID`, `MATRIX_ROOMS`
and `MATRIX_ACCESS_TOKEN` in the process environment. Run
`python -m harness.space.serve matrix --data ./data/matrix`. Keep the data folder private
and use one running process per account. Non-secret channel settings take
precedence over environment values.

## Behavior and limits

The initial sync skips history. Later syncs resume from a local checkpoint.
Only joined, allowlisted room text is surfaced. A structured mention addresses
the bot. No Matrix sender receives owner authority. The channel ignores its own
messages, notices and attachments. It refuses plaintext sends to rooms detected
as encrypted. Use unencrypted rooms only.

Replies reference the original event. The last 300 incoming messages are held
in memory for replies. After a restart, use a new message or send directly to
the room. Network retries reuse the same Matrix transaction ID. A manual new
send is a separate action. A limited homeserver timeline can omit messages
during long outages. The channel does not backfill gaps.

## Offline verification

Run `python -m unittest discover -s packages/matrix/tests -v` from the repository
root. The tests use a loopback ASP listener and stub the Matrix HTTPS boundary.
