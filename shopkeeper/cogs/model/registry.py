import json
from pathlib import Path
from .utils import get_sheets_client
from .market import Market

class Registry:
    TEMPLATE_ID = '1ChYwp6c1gD1XG54VERZ6wxnz7Bi5NIQPdnRuaKww_04'
    REGISTRY_FILE = Path(__file__).resolve().parents[3] / 'data' / 'registry.json'

    def __init__(self):
        self.client = get_sheets_client()
        self.REGISTRY_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.registry = self._load_registry()

    def _load_registry(self):
        if self.REGISTRY_FILE.is_file():
            with self.REGISTRY_FILE.open('r', encoding='utf-8') as handle:
                return json.load(handle)
        return {}

    def _save_registry(self):
        with self.REGISTRY_FILE.open('w', encoding='utf-8') as handle:
            json.dump(self.registry, handle, indent=2)

    def create_market(self, guild):
        spreadsheet = self.client.copy(self.TEMPLATE_ID, title=f'{guild.name} Market')
        self.registry[str(guild.id)] = spreadsheet.id
        self._save_registry()

    def share_market(self, guild, email):
        market = self.get_market(guild)
        if not market:
            raise ValueError('Market not found.')
        market.spreadsheet.share(email, perm_type='user', role='writer')

    def get_market(self, guild):
        sheet_id = self.registry.get(str(guild.id))
        if sheet_id:
            return Market(self.client.open_by_key(sheet_id))
        return None
