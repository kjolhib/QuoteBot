import random
import aiohttp
import discord
from typing import Optional
from interaction_type import QuoteBotInteraction
from helpers.utility_helpers import safe_send, get_env

THEMES = ["lighthouse", "abandoned station", "first snow",
          "night market", "old letters", "deep sea"]

MAX_THEME_LEN = 60
_UTM = "?utm_source=quotebot&utm_medium=referral"

async def run_theme(interaction: QuoteBotInteraction, theme: Optional[str] = None):
  """
  Posts a writing theme with a matching Unsplash photo.

  Args:
    theme: optional user-supplied theme. If empty, picks randomly from THEMES.
  """
  theme = (theme or "").strip()[:MAX_THEME_LEN] or random.choice(THEMES)
  embed = discord.Embed(title=f"Writing theme: {theme.title()}")
  headers = {"Authorization": f"Client-ID {get_env('UNSPLASH_KEY')}"}

  try:
    timeout = aiohttp.ClientTimeout(total=5)
    async with aiohttp.ClientSession(timeout=timeout) as session:
      async with session.get("https://api.unsplash.com/photos/random",
                             params={"query": theme}, headers=headers) as r:
        if r.status == 404:
          embed.set_footer(text="No photos found for that theme, write from the words alone.")
          await safe_send(interaction, embeds=embed)
          return
        r.raise_for_status()
        photo = await r.json()
    embed.set_image(url=photo["urls"]["regular"])
    embed.description = (
      f"Photo by [{photo['user']['name']}]({photo['user']['links']['html']}{_UTM}) "
      f"on [Unsplash](https://unsplash.com/{_UTM})")
  except (aiohttp.ClientError, TimeoutError):
    embed.set_footer(text="Couldn't fetch an image this time, write from the theme alone.")

  await safe_send(interaction, embeds=embed)