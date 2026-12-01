import json
from pathlib import Path

from django.core.management.base import BaseCommand

from core.models import MenuCategory, MenuItem

ICONS = {
    'PIZZA': '🍕',
    'SANDWICH': '🥪',
    'PICOTEOS': '🍟',
    'SANDWICH DE TEMPORADA': '🌮',
    'BAR - MOCKTAIL': '🍹',
    'BAR - DE AUTOR': '🍸',
    'BAR - SCHOP 500': '🍺',
    'BAR - SCHOP 1L': '🍺',
    'BAR - CLASICOS': '🍸',
    'BEBIDAS': '🥤',
    'BAR - CAFETERIA': '☕',
    'BAR - PROMO SHOP': '🎉',
    'DESTILADOS - PISCOS': '🥃',
    'DESTILADOS - GIN': '🍸',
    'DESTILADOS - RON': '🥃',
    'DESTILADOS - VODKA': '🥃',
    'DESTILADOS - WHISKY Y BOURBON': '🥃',
    'VINOS - VINOS TINTOS': '🍷',
    'VINOS - VINOS BLANCOS': '🥂',
    'VINOS - COPA ESPUMANTE': '🥂',
    'VINOS - BOTELLA ESPUMANTE': '🍾',
    'CORTESÍA': '🎁',
}

_JSON_PATH = Path(__file__).parent / 'menu_real.json'


def _load_menu_data():
    with open(_JSON_PATH, encoding='utf-8') as f:
        raw = json.load(f)

    data = []
    for cat_index, cat in enumerate(raw['categories'], start=1):
        data.append({
            'name': cat['name'],
            'icon': ICONS.get(cat['name'], '🍽️'),
            'order': cat_index,
            'items': [
                {
                    'name': item['name'],
                    'description': item.get('description', ''),
                    'price': item.get('price'),
                    'badge': item.get('badge', ''),
                    'order': item_index,
                }
                for item_index, item in enumerate(cat['items'], start=1)
            ],
        })
    return data


MENU_DATA = _load_menu_data()


class Command(BaseCommand):
    help = 'Carga o reinicia la carta real de Bar Loggia desde menu_real.json'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Elimina categorías y productos existentes antes de sembrar',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write(self.style.WARNING('Eliminando menú existente...'))
            MenuItem.objects.all().delete()
            MenuCategory.objects.all().delete()

        created_cats = 0
        created_items = 0

        for cat_data in MENU_DATA:
            items_data = cat_data.get('items', [])
            category, cat_created = MenuCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'icon': cat_data['icon'],
                    'order': cat_data['order'],
                    'is_active': True,
                },
            )
            if cat_created:
                created_cats += 1

            for item_data in items_data:
                item, item_created = MenuItem.objects.get_or_create(
                    category=category,
                    name=item_data['name'],
                    defaults={
                        'description': item_data['description'],
                        'price': item_data['price'],
                        'badge': item_data.get('badge', ''),
                        'is_available': True,
                        'order': item_data.get('order', 0),
                    },
                )
                if item_created:
                    created_items += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Listo! Menú actualizado con éxito. Categorías creadas: {created_cats}, '
                f'Productos creados: {created_items}. '
                f'Total actual: {MenuCategory.objects.count()} categorías y '
                f'{MenuItem.objects.count()} productos.'
            )
        )
