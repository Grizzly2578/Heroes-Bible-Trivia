import nextcord
import requests
from nextcord.ext import commands

class verse(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="verse", aliases=['vers'])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def verse(self, ctx, *args):
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }

            if not args:
                # Fetch a random verse
                response = requests.get("https://labs.bible.org/api/?passage=random&type=json&formatting=plain", headers=headers)
                if response.status_code == 403:
                    await ctx.reply("Access to the API was forbidden. Please try again later.")
                    return
                elif response.status_code != 200:
                    await ctx.reply("Failed to fetch a random verse. Please try again later.")
                    return

                results = response.json()
                if not results:
                    await ctx.reply("No verse data was returned. Please try again later.")
                    return

                # Extract verse details
                bookname = results[0]['bookname']
                chapter = results[0]['chapter']
                verse = results[0]['verse']
                text = results[0]['text']

                # Create and send the embed
                embed = nextcord.Embed(color=0xF7CA00, title="VERSE GENERATOR")
                embed.description = "[Click Here for More Verses](https://www.biblegateway.com/)"
                embed.add_field(name="----------------------------------", value=f" ***{text}***", inline=False)
                embed.set_footer(text=f"{bookname} {chapter}:{verse}")
                embed.set_author(name="JESUS", icon_url="https://i.imgur.com/TH5oBkC.png")
                embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/944155967011041343/984709410347688036/unknown.png?size=4096")
                await ctx.reply(embed=embed)

            else:
                # Fetch a specific verse or range of verses
                items = " ".join(args)
                response = requests.get(f"https://labs.bible.org/api/?passage={items}&type=json&formatting=plain", headers=headers)
                if response.status_code == 403:
                    await ctx.reply("Access to the API was forbidden. Please try again later.")
                    return
                elif response.status_code != 200:
                    await ctx.reply("Failed to fetch the requested verse(s). Please try again later.")
                    return

                results = response.json()
                if not results:
                    await ctx.reply("No verse data was returned. Please check your input and try again.")
                    return

                # Handle single verse or multiple verses
                if len(results) == 1:
                    bookname = results[0]['bookname']
                    chapter = results[0]['chapter']
                    verse = results[0]['verse']
                    text = results[0]['text']

                    # Create and send the embed
                    embed = nextcord.Embed(color=0xF7CA00, title="VERSE GENERATOR")
                    embed.description = "[Click Here for More Verses](https://www.biblegateway.com/)"
                    embed.add_field(name="----------------------------------", value=f" ***{text}***", inline=False)
                    embed.set_footer(text=f"{bookname} {chapter}:{verse}")
                    embed.set_author(name="JESUS", icon_url="https://i.imgur.com/TH5oBkC.png")
                    embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/944155967011041343/984709410347688036/unknown.png?size=4096")
                    await ctx.reply(embed=embed)

                else:
                    # Handle multiple verses
                    verses = []
                    for result in results:
                        bookname = result['bookname']
                        chapter = result['chapter']
                        verse = result['verse']
                        text = result['text']
                        verses.append(f"**{bookname} {chapter}:{verse}** - {text}")

                    # Create and send the embed
                    embed = nextcord.Embed(color=0xF7CA00, title="VERSE GENERATOR")
                    embed.description = "[Click Here for More Verses](https://www.biblegateway.com/)"
                    embed.add_field(name="----------------------------------", value="\n\n".join(verses), inline=False)
                    embed.set_author(name="JESUS", icon_url="https://i.imgur.com/TH5oBkC.png")
                    embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/944155967011041343/984709410347688036/unknown.png?size=4096")
                    await ctx.reply(embed=embed)

        except Exception as e:
            await ctx.reply(f"An error occurred: {e}")

def setup(bot):
    bot.add_cog(verse(bot))