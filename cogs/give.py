import aiosqlite
import nextcord
from nextcord.ext import commands
from nextcord.ui import button, View
from nextcord import Interaction, ButtonStyle

class give_view(View):
    def __init__(self):
        super().__init__()

    async def on_timeout(self):
        self.confirm.disabled = True
        self.cancel.disabled = True
        await self.message.edit(view=self)

    @button(label="Confirm", style=ButtonStyle.green)
    async def confirm(self, button: button, interaction: Interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("This Button is not for you.", ephemeral=True)
            return

        async with aiosqlite.connect('data.db') as db:
            if self.item == "🌾":
                # Update manna for both users
                await db.execute('UPDATE users SET manna = manna - ? WHERE user_id = ?', (self.count, str(self.ctx.author.id)))
                await db.execute('UPDATE users SET manna = manna + ? WHERE user_id = ?', (self.count, str(self.reciever.id)))
                await db.commit()

                # Update the embed
                embed = nextcord.Embed(
                    title="Give",
                    description=f"Successfully gave `{self.count}` 🌾 to {self.reciever.mention}",
                    color=0x2F3136
                )
                self.confirm.disabled = True
                self.cancel.disabled = True
                await self.message.edit(embed=embed, view=self)
                return

            # Update item counts in the bag table
            await db.execute('UPDATE bag SET count = count - ? WHERE user_id = ? AND item_name = ?', (self.count, str(self.ctx.author.id), self.item))
            await db.execute('INSERT INTO bag (user_id, item_name, count) VALUES (?, ?, ?) ON CONFLICT(user_id, item_name) DO UPDATE SET count = count + ?',
                             (str(self.reciever.id), self.item, self.count, self.count))
            await db.commit()

            # Update the embed
            embed = nextcord.Embed(
                title="Give",
                description=f"Successfully gave `{self.count}` {self.item} to {self.reciever.mention}",
                color=0x2F3136
            )
            self.confirm.disabled = True
            self.cancel.disabled = True
            await self.message.edit(embed=embed, view=self)

    @button(label="Cancel", style=ButtonStyle.red)
    async def cancel(self, button: button, interaction: Interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("This Button is not for you.", ephemeral=True)
            return

        self.confirm.disabled = True
        self.cancel.disabled = True
        await self.message.edit(view=self)

class give_cog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="give")
    async def give(self, ctx: commands.Context, user: nextcord.Member = None, count: int = 1, item: str = None):
        if not user:
            await ctx.reply("You must specify a user to give to.")
            return

        if user.id == ctx.author.id:
            await ctx.reply("You cannot give items to yourself.")
            return

        if count < 1:
            await ctx.reply("The quantity must be at least 1.")
            return

        async with aiosqlite.connect('data.db') as db:
            # Ensure both users exist in the database
            if not await self.bot.ensure_user_in_db(ctx.author.id):
                await ctx.reply("You are not registered in the database.")
                return
            if not await self.bot.ensure_user_in_db(user.id):
                await ctx.reply("They are not registered in the database.")
                return

            if not item:
                # Handle manna transfer
                async with db.execute('SELECT manna FROM users WHERE user_id = ?', (str(ctx.author.id),)) as cursor:
                    result = await cursor.fetchone()
                    if not result or result[0] < count:
                        await ctx.reply("You don't have enough manna to give.")
                        return

                embed = nextcord.Embed(
                    title="Give",
                    description=f"You are about to give `{count}` 🌾 to {user.mention}",
                    color=0x2F3136
                )
                embed.set_footer(text="Click the Button to Confirm")
                view = give_view()
                view.bot = self.bot
                view.ctx = ctx
                view.item = "🌾"
                view.count = count
                view.reciever = user
                view.message = await ctx.reply(embed=embed, view=view)
                return

            # Handle item transfer
            item = item.upper()
            async with db.execute('SELECT transferable FROM shop WHERE item_id = ?', (item,)) as cursor:
                shop_result = await cursor.fetchone()
                if not shop_result:
                    await ctx.reply(f"The item `{item}` does not exist in the shop.")
                    return
                if not shop_result[0]:  # If transferable is False
                    await ctx.reply(f"The item `{item}` is not transferable.")
                    return

            # Check if the user has enough of the item in their bag
            async with db.execute('SELECT count FROM bag WHERE user_id = ? AND item_name = ?', (str(ctx.author.id), item)) as cursor:
                result = await cursor.fetchone()
                if not result or result[0] < count:
                    await ctx.reply("You don't have enough of this item to give.")
                    return

            embed = nextcord.Embed(
                title="Give",
                description=f"You are about to give `{count}` {item} to {user.mention}",
                color=0x2F3136
            )
            embed.set_footer(text="Click the Button to Confirm")
            view = give_view()
            view.bot = self.bot
            view.ctx = ctx
            view.item = item
            view.count = count
            view.reciever = user
            view.message = await ctx.reply(embed=embed, view=view)

def setup(bot):
    bot.add_cog(give_cog(bot))