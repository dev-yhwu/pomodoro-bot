"""Study pomodoro Discord bot. Proper bot token only, read from .env.

Commands (prefix !):
  !pomo [work_minutes] [break_minutes]  start a pomodoro for yourself
  !pomo status                          show your timer
  !pomo pause / !pomo resume / !pomo stop
"""

import asyncio
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from pomodoro import Session, parse_minutes

load_dotenv()
TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

sessions: dict[int, Session] = {}
tasks: dict[int, asyncio.Task] = {}


async def run_timer(ctx, session: Session):
    """Tick once a second; announce each phase change in the channel."""
    try:
        while session.running:
            await asyncio.sleep(1)
            if not session.running:
                break
            session.remaining_seconds -= 1
            if session.remaining_seconds <= 0:
                finished, nxt = session.advance()
                await ctx.send(
                    f"<@{session.user_id}> {finished} done. "
                    f"Next: {nxt} ({session.phase_seconds() // 60} min). "
                    f"Work sessions done: {session.completed_work}."
                )
    except asyncio.CancelledError:
        pass


def stop_task(user_id: int):
    task = tasks.pop(user_id, None)
    if task and not task.done():
        task.cancel()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (id {bot.user.id})")


@bot.command(name="pomo")
async def pomo(ctx, *args):
    user_id = ctx.author.id
    action = args[0].lower() if args else ""

    if action == "status":
        session = sessions.get(user_id)
        await ctx.send(session.status() if session else "No timer. Start one with `!pomo`.")
        return
    if action in ("pause", "resume", "stop"):
        session = sessions.get(user_id)
        if not session:
            await ctx.send("No timer. Start one with `!pomo`.")
            return
        if action == "pause":
            session.pause()
            stop_task(user_id)
        elif action == "resume":
            session.start()
            stop_task(user_id)
            tasks[user_id] = asyncio.create_task(run_timer(ctx, session))
        else:
            stop_task(user_id)
            sessions.pop(user_id, None)
            await ctx.send("Timer stopped.")
            return
        await ctx.send(session.status())
        return

    try:
        work = parse_minutes(args[0] if len(args) > 0 else None, 25)
        short_break = parse_minutes(args[1] if len(args) > 1 else None, 5)
    except ValueError as exc:
        await ctx.send(str(exc))
        return

    stop_task(user_id)
    session = Session(user_id=user_id, work_minutes=work, short_break_minutes=short_break)
    session.start()
    sessions[user_id] = session
    tasks[user_id] = asyncio.create_task(run_timer(ctx, session))
    await ctx.send(
        f"<@{user_id}> pomodoro started: {work} min work, {short_break} min break, "
        f"long break after {session.cycles_before_long_break} sessions. "
        f"`!pomo status`, `!pomo pause`, `!pomo stop`."
    )


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set DISCORD_TOKEN in .env first (see .env.example).")
    bot.run(TOKEN)
