# pomodoro-bot

A small Discord study-timer bot. Each person gets their own pomodoro
timer: work sessions, short breaks, and a long break after every four
work sessions. The bot pings you in the channel when a phase ends.

Built as Day 17 of a daily-project rotation on
[dev-yhwu](https://github.com/dev-yhwu). The timer logic
(`pomodoro.py`) has no Discord dependency, so it is unit-tested offline;
`bot.py` is the thin Discord layer on top.

## Commands

- `!pomo` — start a 25 min work / 5 min break timer for yourself
- `!pomo 50 10` — custom work and break lengths, in minutes
- `!pomo status` — time left in your current phase
- `!pomo pause`, `!pomo resume`, `!pomo stop`

## Run it

You need your own Discord application and bot token from the
[Discord Developer Portal](https://discord.com/developers/applications)
(create an application, add a bot, enable the Message Content intent,
then invite the bot to your server with the `bot` scope and
Send Messages permission).

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # put your bot token in .env
.venv/bin/python bot.py
```

The token is read from `.env` and is never committed — `.env` is in
`.gitignore`. Do not share your bot token with anyone.

## Tests

```sh
python3 -m unittest discover -s test -v
```

No Discord connection or token needed for the tests.

## License

MIT — see [LICENSE](LICENSE).
