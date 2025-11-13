import json
import random
import nextcord
import aiosqlite

from nextcord.ext import commands

from nextcord import SlashOption, Interaction, slash_command

class facts(commands.Cog):
  def __init__(self, bot):
    self.bot = bot

  @commands.command(name="fact", aliases=['facts'])
  @commands.cooldown(1, 3, commands.BucketType.user)
  async def fact(self, ctx: commands.Context):
      async with aiosqlite.connect('data.db') as db:
          # Count the total number of facts in the database
          async with db.execute('SELECT COUNT(*) FROM facts') as cursor:
              result = await cursor.fetchone()
              total_facts = result[0]

          if total_facts == 0:
              await ctx.reply("No facts are available in the database.")
              return

          # Select a random fact
          random_id = random.randint(1, total_facts)
          async with db.execute('SELECT fact FROM facts WHERE id = ?', (random_id,)) as cursor:
              fact = (await cursor.fetchone())[0]

      # Create and send the embed
      embed = nextcord.Embed(
          title="Fact!",
          description=f"{fact}",
          color=0x242429
      )
      await ctx.reply(embed=embed)
  
  @fact.after_invoke
  async def fact_invoke(self, ctx):
    await self.bot.add_command_count(ctx.author)
    for id in list(self.bot.owner_ids):
      if id == ctx.author.id:
        ctx.command.reset_cooldown(ctx)

  @fact.error
  async def fact_error(self, ctx:commands.Context, error):
    await self.bot.on_cooldown(ctx, error)




  
  @slash_command(
    name="add_fact",
    description="Add a fact to the facts list",
    guild_ids=[944155967011041340]
)
  async def add_fact(self, interaction: Interaction,
                    fact_input: str = SlashOption(
                        name="fact",
                        description="The fact you want to add",
                        required=True
                    )):
      async with aiosqlite.connect('data.db') as db:
          # Insert the new fact into the database
          await db.execute('INSERT INTO facts (fact) VALUES (?)', (fact_input,))
          await db.commit()

      await interaction.response.send_message(content=f"Successfully added:\n{fact_input}")


def setup(bot):
  bot.add_cog(facts(bot))