import aiosqlite
import random

import nextcord
import nextcord as discord

from nextcord.ui import button

from nextcord import Interaction, ButtonStyle, SlashOption, slash_command

from nextcord.ui import Button, View

from nextcord.ext import commands

class InventoryView(View):
    def __init__(self, ctx, embed_pages):
        super().__init__(timeout=600)
        self.ctx = ctx
        self.embed_pages = embed_pages
        self.current_page = 0

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True
        await self.message.edit(view=self)

    @nextcord.ui.button(label="Previous", style=ButtonStyle.blurple)
    async def previous_button(self, button: Button, interaction: Interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("This button is not for you.", ephemeral=True)
            return
        self.current_page = (self.current_page - 1) % len(self.embed_pages)
        await interaction.response.edit_message(embed=self.embed_pages[self.current_page])

    @nextcord.ui.button(label="Next", style=ButtonStyle.blurple)
    async def next_button(self, button: Button, interaction: Interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("This button is not for you.", ephemeral=True)
            return
        self.current_page = (self.current_page + 1) % len(self.embed_pages)
        await interaction.response.edit_message(embed=self.embed_pages[self.current_page])


class bank(commands.Cog):
  def __init__(self, bot):
    self.bot = bot

  #Manna Command
  @commands.group(name="manna", aliases=['m'], invoke_without_command=True)
  @commands.cooldown(1, 3, commands.BucketType.user)
  async def manna(self, ctx):
    
    async with aiosqlite.connect('data.db') as db:
        # Query to get the user's manna from the database
        async with db.execute('SELECT manna FROM users WHERE user_id = ?', (str(ctx.author.id),)) as cursor:
            result = await cursor.fetchone()
            manna = result[0] if result else 0  # Default to 0 if the user is not found

    elijah = discord.Embed(
        title="YOU GOT THAT MANNA",
        description=f"Just Like Moses And The Israelites Back Then,\nYou Can Also Earn Manna In The Game\n You Have 🌾`{manna}`."
    )
    await ctx.reply(embed=elijah)
    
  #Harvest Sub-Command
  @manna.command(name="harvest", pass_context=True)
  @commands.cooldown(1, 2400, commands.BucketType.user)
  async def _harvest(self, ctx):
    randomnum = random.randint(150, 500)
    async with aiosqlite.connect('data.db') as db:
      # Check if the user exists in the database
      async with db.execute('SELECT manna FROM users WHERE user_id = ?', (str(ctx.author.id),)) as cursor:
        result = await cursor.fetchone()
        if result is None:
          # If the user doesn't exist, create a new entry
          await db.execute('INSERT INTO users (user_id, manna) VALUES (?, ?)', (str(ctx.author.id), randomnum))
          await db.commit()
          manna = randomnum
        else:
          # If the user exists, update their manna
          manna = result[0] + randomnum
          await db.execute('UPDATE users SET manna = ? WHERE user_id = ?', (manna, str(ctx.author.id)))
          await db.commit()

      # Create and send the embed
      moses_embed = discord.Embed(
        title="WOW, WHAT IS IT?",
        description=f"You Harvested 🌾**{randomnum}** From The Ground",
        color=0xDA37A1
      )
      await ctx.reply(embed=moses_embed)
    
  @commands.command(name="inventory", aliases=["inv"])
  @commands.cooldown(1, 3, commands.BucketType.user)
  async def inv(self, ctx, user: discord.Member = None):
    user = user or ctx.author
    async with aiosqlite.connect('data.db') as db:
      # Ensure the user exists in the database
      if not await self.bot.ensure_user_in_db(user.id):
          await ctx.reply(f"User {user.mention} is not in the database.")
          return

      # Fetch inventory and shop data
      async with db.execute('SELECT item_name, count FROM bag WHERE user_id = ?', (str(user.id),)) as cursor:
          bag = {row[0]: {"count": row[1]} for row in await cursor.fetchall()}

      async with db.execute('SELECT item_id, name, description, icon, image, price, sell_price, rarity, transferable FROM shop') as cursor:
          shop = {row[0]: {
              "item_id": row[0],
              "name": row[1],
              "description": row[2],
              "icon": row[3],
              "image": row[4],
              "price": row[5],
              "sell_price": row[6],
              "rarity": row[7],
              "transferable": row[8]
          } for row in await cursor.fetchall()}

      if not bag:
          embed = discord.Embed(
              title=f"{'YOUR' if user == ctx.author else 'THEIR'} PERSONAL INVENTORY",
              description="This inventory is empty.",
              color=0xF78400
          )
          await ctx.reply(embed=embed)
          return

      # Create embed pages
      embed_pages = []
      items = list(bag.items())
      for i in range(0, len(items), 6):  # 6 items per page
          embed = discord.Embed(
              title=f"{'YOUR' if user == ctx.author else 'THEIR'} PERSONAL INVENTORY",
              description="\u200b",
              color=0xF78400
          )
          for item_name, item_data in items[i:i + 6]:
              shop_item = shop.get(item_name, {})
              embed.add_field(
                  name=f"`{item_data['count']}` {shop_item.get('icon', '')} - {shop_item.get('name', 'Unknown')}",
                  value=f"<:GUI:953128943974776913> *ID* `{shop_item.get('item_id', 'Unknown')}`\n"
                        f">>> -# **Rarity**: {shop_item.get('rarity', 'Unknown')}\n"
                        f"-# **Description**: {shop_item.get('description', 'No description available.')}\n"
                        f"-# **Transferable**: {'Yes' if shop_item.get('transferable', 1) else 'No'}",
                  inline=False
              )
          embed_pages.append(embed)

      if len(embed_pages) == 1:
        await ctx.reply(embed=embed_pages[0])
      else:
        # Send the first page with pagination buttons
        view = InventoryView(ctx, embed_pages)
        view.message = await ctx.reply(embed=embed_pages[0], view=view)

  

  @manna.after_invoke
  async def mana_cooldown(self, ctx):
    await self.bot.add_command_count(ctx.author)
    for id in self.bot.owner_ids:
      if id == ctx.author.id:
        ctx.command.reset_cooldown(ctx)

  @manna.error
  async def manna_error(self, ctx:commands.Context, error):
    await self.bot.on_cooldown(ctx, error)
    
  @_harvest.after_invoke
  async def _harvest_cooldown(self, ctx):
    await self.bot.add_command_count(ctx.author)
    for id in self.bot.owner_ids:
      if id == ctx.author.id:
        ctx.command.reset_cooldown(ctx)

  @_harvest.error
  async def harvest_error(self, ctx:commands.context, error):
    if isinstance(error, commands.CommandOnCooldown):
      mins = error.retry_after / 60
      famine = discord.Embed(
        title = "THERE'S A FAMINE! WAIT!",
        description = f"If Joseph And The Egyptians Can Wait For 7 Years, \nWe Believe You Can Wait For {mins:.1f} Minutes.",
        color = 0xF79400
      )
      await ctx.reply(embed=famine)

  @inv.after_invoke
  async def inv_cooldown(self, ctx):
    await self.bot.add_command_count(ctx.author)
    for id in self.bot.owner_ids:
      if id == ctx.author.id:
        ctx.command.reset_cooldown(ctx)

  # @inv.error
  # async def inv_error(self, ctx:commands.Context, error):
  #   await self.bot.on_cooldown(ctx, error)









  



  








  




  
  @slash_command(name="add_item", description="Adds An Item To The Shop", guild_ids=[944155967011041340])
  async def add_item(self, interaction: Interaction,
                    name: str = SlashOption(
                        name="item_name",
                        description="The Name Of The Item You Want To Add",
                        required=True
                    ),
                    id: str = SlashOption(
                        name="item_id",
                        description="The ID Of The Item You Want To Add",
                        required=True
                    ),
                    icon: str = SlashOption(
                        name="icon",
                        description="The Emoji/Icon Of The Item You Want To Add",
                        required=True
                    ),
                    image: str = SlashOption(
                        name="image",
                        description="The Image Of The Item You Want To Add (MUST be an imgur link)",
                        required=True
                    ),
                    description: str = SlashOption(
                        name="description",
                        description="The Description Of The Item You Want To Add",
                        required=True
                    ),
                    rarity: str = SlashOption(
                        name="rarity",
                        description="The Rarity Of The Item You Want To Add",
                        required=True
                    ),
                    transferable: bool = SlashOption(
                        name="transferable",
                        description="If The Item is Transferable or Not",
                        required=True
                    ),
                    price: int = SlashOption(
                        name="price",
                        description="The Price Of The Item You Want To Add",
                        required=False
                    ),
                    sell_price: int = SlashOption(
                        name="sell_price",
                        description="The Sell Price Of The Item You Want To Add",
                        required=False
                    )):
      async with aiosqlite.connect('data.db') as db:
          # Insert or update the item in the shop table
          await db.execute('''
              INSERT INTO shop (item_id, name, description, icon, image, price, sell_price, rarity, transferable)
              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
              ON CONFLICT(item_id) DO UPDATE SET
                  name = excluded.name,
                  description = excluded.description,
                  icon = excluded.icon,
                  image = excluded.image,
                  price = excluded.price,
                  sell_price = excluded.sell_price,
                  rarity = excluded.rarity,
                  transferable = excluded.transferable
          ''', (id.upper(), name.upper(), description, icon, image, price, sell_price, rarity, transferable))
          await db.commit()

      # Create a success embed
      success_embed = discord.Embed(
          title="SUCCESSFUL TRADE",
          description="The Item You Added Was Successfully Added To The Shop!",
          color=0xF7AD00
      )
      await interaction.response.send_message(embed=success_embed)

def setup(bot):
  bot.add_cog(bank(bot))