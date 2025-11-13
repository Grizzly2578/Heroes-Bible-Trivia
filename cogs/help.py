import nextcord

from nextcord import Interaction
from nextcord.ui import Button, View
from nextcord.ext import commands

class help_buttons(View):
    def __init__(self):
        super().__init__(timeout=600)
        self.current_page = 0

    async def on_timeout(self):
        self.back_button.disabled = True
        self.next_button.disabled = True
        await self.message.edit(view=self)

    @nextcord.ui.button(emoji="<:ArrowLeft:980082242955132948>")
    async def back_button(self, button: Button, interaction: Interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("This Button is not for you.", ephemeral=True)
            return
        self.current_page -= 1
        await interaction.response.edit_message(
            embed=await self.cog.create_embed(self.ctx, self.current_page)
        )

    @nextcord.ui.button(emoji="<:arrowright:958961607554248735>")
    async def next_button(self, button: Button, interaction: Interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("This Button is not for you.", ephemeral=True)
            return
        self.current_page += 1
        await interaction.response.edit_message(
            embed=await self.cog.create_embed(self.ctx, self.current_page)
        )


class help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
    async def create_embed(self, ctx, page=0, inline=False):
        # Fetch all commands
        commands = []
        for command in self.bot.commands:
            # Check if the user has permission to run the command
            try:
                if await command.can_run(ctx):
                    commands.append({
                        "name": command.name,
                        "description": command.help or "No description provided.",
                        "aliases": ", ".join(command.aliases) if hasattr(command, "aliases") else "None"
                    })
            except nextcord.ext.commands.errors.NotOwner:
                # Skip commands the user cannot run
                continue

        # Sort commands alphabetically by name
        commands.sort(key=lambda cmd: cmd["name"])

        # Paginate commands (5 per page)
        commands_per_page = 5
        total_pages = (len(commands) + commands_per_page - 1) // commands_per_page
        page = page % total_pages  # Ensure the page number wraps around
        start = page * commands_per_page
        end = start + commands_per_page
        commands_on_page = commands[start:end]

        # Create the embed
        embed = nextcord.Embed(
            title=f"THE COMMANDS (Page {page + 1}/{total_pages})",
            description="These are the commands you can use to activate the features of this Discord bot.",
            color=0xFFD500
        )
        embed.set_thumbnail(url="https://i.imgur.com/n2Fba9e.png")
        embed.set_footer(text="PHILIPPIANS 4:13")

        # Add commands to the embed
        for command in commands_on_page:
            value = f"-# {command['description']}"
            if command['aliases']:  # Only add aliases if they exist
                value += f"\n-# Aliases: {command['aliases']}"
            embed.add_field(
                name=f"**{command['name']}**",
                value=value,
                inline=inline
            )

        return embed

    @commands.command(name="help")
    async def help(self, ctx: commands.Context):
        view = help_buttons()
        view.ctx = ctx
        view.cog = self
        view.bot = self.bot
        view.message = await ctx.reply(embed=await self.create_embed(ctx), view=view)

    @help.after_invoke
    async def reset_cooldown(self, ctx):
        await self.bot.add_command_count(ctx.author)
        for id in list(self.bot.owner_ids):
            if id == ctx.author.id:
                ctx.command.reset_cooldown(ctx)

    # @help.error
    # async def help_error(self, ctx: commands.Context, error):
    #     await self.bot.on_cooldown(ctx, error)


def setup(bot):
    bot.add_cog(help(bot))
