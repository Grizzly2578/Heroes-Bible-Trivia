import aiosqlite
import nextcord
from nextcord.ext import commands

class leaderboard_cog(commands.Cog):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    async def generate_leaderboard(self, column):
        async with aiosqlite.connect('data.db') as db:
            # Query the top 10 users sorted by the specified column
            async with db.execute(f'''
                SELECT name, {column} FROM users
                ORDER BY {column} DESC
                LIMIT 10
            ''') as cursor:
                rows = await cursor.fetchall()

        # Format the leaderboard
        formatted_leaderboard = []
        for place, (name, amount) in enumerate(rows, start=1):
            formatted_leaderboard.append(f"{place}. `{amount}` - {name}")
        return "\n".join(formatted_leaderboard)

    @commands.group(
        name="top",
        description="A command that shows you the players that are on top of their league",
        invoke_without_command=True
    )
    async def top(self, ctx: commands.Context):
        await ctx.reply(
            f"The top command, commands: \n{await self.bot.get_msg_prefix(self.bot, ctx)}top manna\n{await self.bot.get_msg_prefix(self.bot, ctx)}top xp"
        )

    @top.command(
        name="manna",
        aliases=["m"]
    )
    async def top_manna(self, ctx: commands.Context):
        leaderboard = await self.generate_leaderboard("manna")
        embed = nextcord.Embed()
        embed.add_field(name="Top 10 Manna Leaderboard", value=leaderboard, inline=True)
        await ctx.reply(embed=embed, mention_author=False)

    @top.command(
        name="experience",
        aliases=["xp", "exp"]
    )
    async def top_xp(self, ctx: commands.Context):
        leaderboard = await self.generate_leaderboard("points")
        embed = nextcord.Embed()
        embed.add_field(name="Top 10 Experience Leaderboard", value=leaderboard, inline=True)
        await ctx.reply(embed=embed, mention_author=False)

    @top.command(
        name="correctanswers",
        aliases=["correct", "answers"]
    )
    async def top_correct_answers(self, ctx: commands.Context):
        leaderboard = await self.generate_leaderboard("correct_answers")
        embed = nextcord.Embed()
        embed.add_field(name="Top 10 Correct Answers Leaderboard", value=leaderboard, inline=True)
        await ctx.reply(embed=embed, mention_author=False)

    @top.command(
        name="streaks",
        aliases=["streak", "combo"]
    )
    async def streak(self, ctx: commands.Context):
        leaderboard = await self.generate_leaderboard("streak")
        embed = nextcord.Embed()
        embed.add_field(name="Top 10 Answer Streak Leaderboard", value=leaderboard, inline=True)
        await ctx.reply(embed=embed, mention_author=False)

def setup(bot):
    bot.add_cog(leaderboard_cog(bot))