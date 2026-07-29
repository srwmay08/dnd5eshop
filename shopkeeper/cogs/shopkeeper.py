import discord
from discord import app_commands
from discord.ext import commands
from .model.registry import Registry

class Shopkeeper(commands.Cog):
    """Manage Shopkeeper commands and shopping sessions."""

    def __init__(self, bot):
        self.bot = bot
        self.registry = Registry()
        self.shoppers = {}

    @commands.Cog.listener('on_reaction_add')
    async def trigger_stock_update(self, reaction, user):
        if (
            user.id in self.shoppers and
            reaction.message.id == self.shoppers[user.id]['stock_message'].id and
            reaction.emoji == '🔄'
        ):
            await self.update_stock_list(user)

    async def update_stock_list(self, user):
        shop = self.shoppers[user.id]['shop']
        message = self.shoppers[user.id]['stock_message']
        await message.edit(content=shop.get_stock_message())

    def _ensure_guild(self, interaction: discord.Interaction):
        if interaction.guild is None:
            raise app_commands.AppCommandError('This command must be used in a server.')

    def _ensure_admin(self, interaction: discord.Interaction):
        if interaction.guild is None or not interaction.user.guild_permissions.administrator:
            raise app_commands.AppCommandError('You must be a server administrator to use this command.')

    def _ensure_dm(self, interaction: discord.Interaction):
        if interaction.guild is not None:
            raise app_commands.AppCommandError('This command must be used in DMs.')

    @app_commands.command(
        name='register',
        description='Create a guild market spreadsheet and share it with a user.',
    )
    @app_commands.describe(email='Email address to share the sheet with')
    async def register(self, interaction: discord.Interaction, email: str):
        await interaction.response.defer(thinking=True)
        try:
            self._ensure_admin(interaction)
            if self.registry.get_market(interaction.guild):
                await interaction.followup.send(
                    'This server is already registered with Shopkeeper.',
                    ephemeral=True,
                )
                return
            
            print("DEBUG: Creating market spreadsheet...")
            self.registry.create_market(interaction.guild)
            
            print(f"DEBUG: Sharing market with {email}...")
            self.registry.share_market(interaction.guild, email)
            
            await interaction.followup.send(
                'Created a new Market spreadsheet. Check your email', ephemeral=True
            )
        except Exception as e:
            import traceback
            traceback.print_exc()  # This will print the full error in your terminal console
            await interaction.followup.send(
                f'An error occurred: {e}', ephemeral=True
            )

    @app_commands.command(name='share', description='Share the guild market spreadsheet with another email.')
    @app_commands.describe(email='Email address to share the sheet with')
    async def share(self, interaction: discord.Interaction, email: str):
        self._ensure_admin(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        self.registry.share_market(interaction.guild, email)
        await interaction.response.send_message(f'Shared the spreadsheet with {email}.', ephemeral=True)

    @app_commands.command(name='addshop', description='Add a new shop to the market spreadsheet.')
    @app_commands.describe(shop_name='Name of the new shop')
    async def addshop(self, interaction: discord.Interaction, shop_name: str):
        await interaction.response.defer(thinking=True)
        
        try:
            self._ensure_admin(interaction)
            market = self.registry.get_market(interaction.guild)
            if not market:
                await interaction.followup.send('This server is not registered with Shopkeeper.', ephemeral=True)
                return
            
            market.create_shop(shop_name)
            await interaction.followup.send(f'Successfully created shop: {shop_name}', ephemeral=True)
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            await interaction.followup.send(f'An error occurred: {e}', ephemeral=True)

    @app_commands.command(name='additem', description='Add a new item to a shop.')
    @app_commands.describe(
        shop_name='Shop name',
        item_name='Item name',
        price='Price in GP',
        stock='Stock quantity',
        description='Item description'
    )
    async def add_item(
        self,
        interaction: discord.Interaction,
        shop_name: str,
        item_name: str,
        price: int,
        stock: int,
        description: str
    ):
        self._ensure_admin(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        shop = market.get_shop(shop_name)
        if not shop:
            await interaction.response.send_message(f'Shop {shop_name} does not exist.', ephemeral=True)
            return
        shop.add_item(item_name, price, stock, description)
        await interaction.response.send_message(f'Added {item_name} to {shop_name} at {price} gp.', ephemeral=True)

    @app_commands.command(name='setprice', description='Set an existing item price.')
    @app_commands.describe(shop_name='Shop name', item_name='Item name', price='New price in GP')
    async def set_price(
        self,
        interaction: discord.Interaction,
        shop_name: str,
        item_name: str,
        price: int
    ):
        self._ensure_admin(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        shop = market.get_shop(shop_name)
        if not shop:
            await interaction.response.send_message(f'Shop {shop_name} does not exist.', ephemeral=True)
            return
        shop.set_price(item_name, price)
        await interaction.response.send_message(f'Set {item_name} price to {price} gp in {shop_name}.', ephemeral=True)

    @app_commands.command(name='setstock', description='Set an existing item stock.')
    @app_commands.describe(shop_name='Shop name', item_name='Item name', stock='New stock count')
    async def set_stock(
        self,
        interaction: discord.Interaction,
        shop_name: str,
        item_name: str,
        stock: int
    ):
        self._ensure_admin(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        shop = market.get_shop(shop_name)
        if not shop:
            await interaction.response.send_message(f'Shop {shop_name} does not exist.', ephemeral=True)
            return
        shop.set_stock(item_name, stock)
        await interaction.response.send_message(f'Set {item_name} stock to {stock} in {shop_name}.', ephemeral=True)

    @app_commands.command(name='setdesc', description='Set an existing item description.')
    @app_commands.describe(shop_name='Shop name', item_name='Item name', description='New description')
    async def set_description(
        self,
        interaction: discord.Interaction,
        shop_name: str,
        item_name: str,
        description: str
    ):
        self._ensure_admin(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        shop = market.get_shop(shop_name)
        if not shop:
            await interaction.response.send_message(f'Shop {shop_name} does not exist.', ephemeral=True)
            return
        shop.set_description(item_name, description)
        await interaction.response.send_message(f'Updated description for {item_name} in {shop_name}.', ephemeral=True)

    @app_commands.command(name='open', description='Open a shop for customers.')
    @app_commands.describe(shop_name='Shop name')
    async def open_shop(self, interaction: discord.Interaction, shop_name: str):
        self._ensure_admin(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        try:
            market.open_shop(shop_name)
            await interaction.response.send_message(f'Successfully opened {shop_name}.', ephemeral=True)
        except Exception:
            await interaction.response.send_message(f'Could not open {shop_name}.', ephemeral=True)

    @app_commands.command(name='close', description='Close a shop for customers.')
    @app_commands.describe(shop_name='Shop name')
    async def close_shop(self, interaction: discord.Interaction, shop_name: str):
        self._ensure_admin(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        try:
            market.close_shop(shop_name)
            await interaction.response.send_message(f'Successfully closed {shop_name}.', ephemeral=True)
        except Exception:
            await interaction.response.send_message(f'Could not close {shop_name}.', ephemeral=True)

    @app_commands.command(name='market', description='List open shops.')
    async def market(self, interaction: discord.Interaction):
        self._ensure_guild(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        open_shops = market.get_open_shops()
        if not open_shops:
            await interaction.response.send_message('No shops are currently open.', ephemeral=True)
            return
        shop_list = '\n'.join(open_shops)
        await interaction.response.send_message(f"These shops are open today:\n{shop_list}")

    @app_commands.command(name='shop', description='Start a DM shopping session at the specified shop.')
    @app_commands.describe(shop_name='Shop name')
    async def shop(self, interaction: discord.Interaction, shop_name: str):
        self._ensure_guild(interaction)
        market = self.registry.get_market(interaction.guild)
        if not market:
            await interaction.response.send_message('This server is not registered with Shopkeeper.', ephemeral=True)
            return
        if shop_name not in market.get_shops():
            await interaction.response.send_message('That shop is not in the market.', ephemeral=True)
            return
        if shop_name not in market.get_open_shops():
            await interaction.response.send_message('That shop is not currently open.', ephemeral=True)
            return
        shop = market.get_shop(shop_name)
        dm = await interaction.user.create_dm()
        stock_message = await dm.send(shop.get_stock_message())
        await stock_message.add_reaction('🔄')
        await stock_message.pin()
        self.shoppers[interaction.user.id] = {
            'shop': shop,
            'stock_message': stock_message,
            'ledger': market.get_ledger(),
        }
        await interaction.response.send_message(f'Started a shopping session at {shop_name}. Check your DMs!', ephemeral=True)

    @app_commands.command(name='status', description='Show your current shopping session.')
    async def status(self, interaction: discord.Interaction):
        self._ensure_dm(interaction)
        if interaction.user.id not in self.shoppers:
            await interaction.response.send_message('You are not currently shopping anywhere.', ephemeral=True)
            return
        shop_name = self.shoppers[interaction.user.id]['shop'].get_name()
        await interaction.response.send_message(f'You are shopping at {shop_name}.', ephemeral=True)

    @app_commands.command(name='inspect', description='Inspect an item in the current shop.')
    @app_commands.describe(item_name='Item name')
    async def inspect(self, interaction: discord.Interaction, item_name: str):
        self._ensure_dm(interaction)
        if interaction.user.id not in self.shoppers:
            await interaction.response.send_message('You are not currently shopping anywhere.', ephemeral=True)
            return
        try:
            await interaction.response.send_message(self.shoppers[interaction.user.id]['shop'].get_description(item_name), ephemeral=True)
        except ValueError:
            await interaction.response.send_message('Sorry, I do not carry that item.', ephemeral=True)

    @app_commands.command(name='buy', description='Buy an item from the current shop.')
    @app_commands.describe(amount='Quantity to purchase', item_name='Item name')
    async def buy(self, interaction: discord.Interaction, amount: int, item_name: str):
        self._ensure_dm(interaction)
        if interaction.user.id not in self.shoppers:
            await interaction.response.send_message('You are not currently shopping anywhere.', ephemeral=True)
            return
        try:
            shop = self.shoppers[interaction.user.id]['shop']
            ledger = self.shoppers[interaction.user.id]['ledger']
            price = amount * shop.get_price(item_name)
            shop.buy_item(item_name, amount)
            ledger.append_row([interaction.user.name, shop.get_name(), item_name, amount, price])
            await interaction.response.send_message(f'Purchased {amount} {item_name}(s) for {price} gp.', ephemeral=True)
            await self.update_stock_list(interaction.user)
        except ValueError:
            await interaction.response.send_message('Could not complete purchase.', ephemeral=True)

    @app_commands.command(name='end', description='End the current shopping session.')
    async def end(self, interaction: discord.Interaction):
        self._ensure_dm(interaction)
        if interaction.user.id in self.shoppers:
            del self.shoppers[interaction.user.id]
        await interaction.response.send_message('Ended your shopping session.', ephemeral=True)


async def setup(bot):
    await bot.add_cog(Shopkeeper(bot))
