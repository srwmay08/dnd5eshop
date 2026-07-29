import gspread
from tabulate import tabulate

class Shop:
    """Manage a gspread Worksheet object representing a shop."""

    def __init__(self, worksheet):
        self.worksheet = worksheet

    def initialize(self):
        headers = [header.strip().lower() for header in self.worksheet.row_values(1)]
        if headers != ['name', 'price', 'stock', 'description']:
            self.worksheet.clear()
            self.worksheet.append_row(['name', 'price', 'stock', 'description'])

    def get_name(self):
        return self.worksheet.title

    def get_stock(self):
        """Return the stock as a list of dicts."""
        return self.worksheet.get_all_records()

    def get_stock_message(self):
        """Return a string listing the stock."""
        stocklist = []
        for record in self.get_stock():
            if int(record.get('stock', 0)) == 0:
                continue
            stocklist.append({
                'Item': record.get('name', ''),
                'Price': f"{record.get('price', 0)} gp",
                'Stock': record.get('stock', 0)
            })
        if not stocklist:
            return 'This shop is currently out of stock.'
        table = tabulate(stocklist, headers='keys')
        return f"```{table}```"

    def _find_item_row(self, item_name):
        for row_index, record in enumerate(self.get_stock(), start=2):
            if record.get('name', '').strip().lower() == item_name.strip().lower():
                return row_index
        raise ValueError('Item not found.')

    def get_description(self, item_name):
        row = self._find_item_row(item_name)
        values = self.worksheet.row_values(row)
        if len(values) < 4:
            return ''
        return values[3]

    def get_price(self, item_name):
        row = self._find_item_row(item_name)
        value = self.worksheet.row_values(row, value_render_option='UNFORMATTED_VALUE')[1]
        return int(value)

    def buy_item(self, item_name, quantity):
        row = self._find_item_row(item_name)
        in_stock = int(self.worksheet.row_values(row, value_render_option='UNFORMATTED_VALUE')[2])
        if in_stock >= quantity:
            self.worksheet.update_cell(row, 3, in_stock - quantity)
        else:
            raise ValueError('Not enough stock.')

    def add_item(self, item_name, price, stock, description):
        try:
            self._find_item_row(item_name)
            raise ValueError('Item already exists.')
        except ValueError as err:
            if str(err) == 'Item not found.':
                self.worksheet.append_row([item_name, price, stock, description])
            else:
                raise

    def set_price(self, item_name, price):
        row = self._find_item_row(item_name)
        self.worksheet.update_cell(row, 2, price)

    def set_stock(self, item_name, stock):
        row = self._find_item_row(item_name)
        self.worksheet.update_cell(row, 3, stock)

    def set_description(self, item_name, description):
        row = self._find_item_row(item_name)
        self.worksheet.update_cell(row, 4, description)
