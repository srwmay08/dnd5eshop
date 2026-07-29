from .shop import Shop

class Market:
    """Manage a gspread Spreadsheet object representing a market."""

    def __init__(self, spreadsheet):
        self.spreadsheet = spreadsheet

    def get_shop(self, shop_name):
        try:
            return Shop(self.spreadsheet.worksheet(shop_name))
        except Exception:
            return None

    def create_shop(self, shop_name, open_by_default=True):
        if shop_name in self.get_shops():
            raise ValueError('A shop with that name already exists.')

        self.spreadsheet.add_worksheet(title=shop_name, rows=100, cols=4)
        shop = Shop(self.spreadsheet.worksheet(shop_name))
        shop.initialize()
        self.spreadsheet.worksheet('Shop List').append_row([
            shop_name,
            'TRUE' if open_by_default else 'FALSE'
        ])
        return shop

    def get_ledger(self):
        return self.spreadsheet.worksheet('Ledger')

    def get_shops(self):
        return [record['shop'] for record in self.spreadsheet.worksheet('Shop List').get_all_records()]

    def get_open_shops(self):
        open_shops = filter(
            lambda x: str(x.get('open', '')).upper() == 'TRUE',
            self.spreadsheet.worksheet('Shop List').get_all_records()
        )
        return [record['shop'] for record in open_shops]

    def open_shop(self, shop_name):
        row = self.spreadsheet.worksheet('Shop List').find(shop_name).row
        self.spreadsheet.worksheet('Shop List').update_cell(row, 2, 'TRUE')

    def close_shop(self, shop_name):
        row = self.spreadsheet.worksheet('Shop List').find(shop_name).row
        self.spreadsheet.worksheet('Shop List').update_cell(row, 2, 'FALSE')
