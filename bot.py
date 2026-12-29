import os
import re
import random
import logging
from dataclasses import dataclass

import discord
from discord.ext import commands

logging.basicConfig(level=logging.INFO)
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=commands.when_mentioned, intents=intents, help_command=None)

# Examples: 3d6, d20, 2d10+5, 4d6kh3, 2d20kl1, 1d100-2
ROLL_RE = re.compile(
    r"^\s*(?P<count>\d{0,3})d(?P<sides>\d{1,6})"
    r"(?P<keep>k[hl]\d{1,3})?"
    r"(?P<mod>[+-]\s*\d{1,7})?\s*$",
    re.IGNORECASE,
)
MAX_DICE = 100
MAX_SIDES = 1_000_000

@dataclass
class Roll:
    expression: str
    values: list[int]
    kept: list[int]
    modifier: int
    total: int
    note: str = ""

def parse_roll(text: str) -> Roll | None:
    match = ROLL_RE.fullmatch(text)
    if not match:
        return None

    count = int(match.group("count") or 1)
    sides = int(match.group("sides"))
    keep = match.group("keep")
    mod_text = (match.group("mod") or "0").replace(" ", "")
    modifier = int(mod_text)

    if not 1 <= count <= MAX_DICE or not 2 <= sides <= MAX_SIDES:
        raise ValueError(f"주사위 개수는 1~{MAX_DICE}개, 면 수는 2~{MAX_SIDES:,} 사이여야 해.")

    values = [random.randint(1, sides) for _ in range(count)]
    kept = values[:]
    note = ""

    if keep:
        mode = keep[1].lower()
        amount = int(keep[2:])
        if not 1 <= amount <= count:
            raise ValueError("남길 주사위 개수는 전체 주사위 개수 이하여야 해.")
        ordered = sorted(values, reverse=(mode == "h"))
        kept = ordered[:amount]
        note = f" · {'높은' if mode == 'h' else '낮은'} 값 {amount}개 유지"

    total = sum(kept) + modifier
    return Roll(text.strip(), values, kept, modifier, total, note)

def make_embed(user: discord.abc.User, result: Roll) -> discord.Embed:
    embed = discord.Embed(
        title="🎲 주사위 판정",
        color=discord.Color.blurple()
    )
    embed.description = f"**{discord.utils.escape_markdown(result.expression)}**"
    embed.add_field(name="개별 결과", value=" · ".join(f"`{v}`" for v in result.values), inline=False)

    if len(result.kept) != len(result.values):
        embed.add_field(name="적용 결과", value=" · ".join(f"`{v}`" for v in result.kept), inline=False)

    if result.modifier:
        sign = "+" if result.modifier > 0 else "−"
        embed.add_field(name="보정치", value=f"{sign} {abs(result.modifier)}", inline=True)

    embed.add_field(name="합계", value=f"## **{result.total:,}**", inline=True)
    if result.note:
        embed.set_footer(text=result.note.strip(" ·"))
    else:
        embed.set_footer(text=f"굴림: {user.display_name}")
    return embed

@bot.event
async def on_ready():
    logging.info("Logged in as %s (%s)", bot.user, bot.user.id)

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or message.webhook_id:
        return

    content = message.content.strip()
    if not content:
        return

    # Only process a message that consists solely of a dice expression.
    try:
        result = parse_roll(content)
    except ValueError as exc:
        await message.reply(f"⚠️ {exc}", mention_author=False)
        return

    if result is not None:
        await message.reply(embed=make_embed(message.author, result), mention_author=False)

    await bot.process_commands(message)

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN 환경 변수가 설정되지 않았습니다.")

bot.run(TOKEN)
