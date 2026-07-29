# Shopkeeper Updated

This folder contains the modernized Shopkeeper bot implementation using Discord slash commands and Google Sheets as the marketplace backend.

## Setup

1. Place your Google service account JSON file in `secrets/client_secret.json`.
2. If you use a different path, set the environment variable:
   - `GOOGLE_CREDS_PATH` to the full path of your credentials JSON file.
3. Set the Discord bot token:
   - `DISCORD_TOKEN` to your bot token.
4. Open a command prompt in `dnd5eshop2026-updated/shopkeeper`.
5. Install dependencies with your Python environment:
   - `python -m pip install discord.py gspread google-auth tabulate`
6. Start the bot:
   - `python bot.py`
7. In the Discord Developer Portal, enable the bot and invite it with `applications.commands` and `bot` scopes.

## Folder layout

* `shopkeeper/bot.py` - bot entrypoint using Discord app commands.
* `shopkeeper/cogs/shopkeeper.py` - slash command implementation.
* `shopkeeper/cogs/model/utils.py` - Google Sheets OAuth helper.
* `shopkeeper/cogs/model/registry.py` - registry persistence in `data/registry.json`.
* `shopkeeper/cogs/model/market.py` - market sheet abstraction.
* `shopkeeper/cogs/model/shop.py` - shop worksheet abstraction.
* `data/` - local registry storage for guild-to-sheet mapping.

## Admin setup commands

These commands are for server administrators only.

1. Register the server and create a Google Sheet:
   - `/register email:<email>`
   - Example: `/register email:dm@example.com`
   - This creates a marketplace sheet and shares it with the specified email.
2. Share the spreadsheet with another account:
   - `/share email:<email>`
   - Example: `/share email:assistant@example.com`
3. Add a new shop worksheet to the marketplace:
   - `/addshop shop_name:<shop>`
   - Example: `/addshop shop_name:Blacksmith`
4. Add a new item to an existing shop:
   - `/additem shop_name:<shop> item_name:<item> price:<price> stock:<stock> description:<description>`
   - Example: `/additem shop_name:Blacksmith item_name:Longsword price:15 stock:10 description:A finely balanced sword.`
5. Update item price:
   - `/setprice shop_name:<shop> item_name:<item> price:<price>`
   - Example: `/setprice shop_name:Blacksmith item_name:Longsword price:18`
6. Update item stock:
   - `/setstock shop_name:<shop> item_name:<item> stock:<stock>`
   - Example: `/setstock shop_name:Blacksmith item_name:Longsword stock:5`
7. Update item description:
   - `/setdesc shop_name:<shop> item_name:<item> description:<description>`
   - Example: `/setdesc shop_name:Blacksmith item_name:Longsword description:A durable steel blade.`
8. Open or close a shop:
   - `/open shop_name:<shop>`
   - `/close shop_name:<shop>`
   - Example: `/open shop_name:Blacksmith`

## Shopper commands

These commands are available to any user in your guild.

1. See which shops are open:
   - `/market`
2. Start shopping in a shop and receive DM updates:
   - `/shop shop_name:<shop>`
   - Example: `/shop shop_name:Blacksmith`
3. Check your current shopping session in DMs:
   - `/status`
4. Inspect an item in the shop:
   - `/inspect item_name:<item>`
   - Example: `/inspect item_name:Longsword`
5. Buy items from the current shop session:
   - `/buy amount:<quantity> item_name:<item>`
   - Example: `/buy amount:2 item_name:Longsword`
6. End the shopping session:
   - `/end`

## DM workflow example

1. User runs `/shop shop_name:Blacksmith` in a server channel.
2. The bot replies with a confirmation message and sends the user a DM.
3. In DMs, the bot sends the current stock list.
4. User can run `/inspect`, `/buy`, `/status`, or `/end` inside the DM conversation.

## Notes

* Slash commands are registered automatically when the bot starts.
* The bot no longer requires the `message_content` intent.
* Google Sheets remains the authoritative marketplace and ledger store.
