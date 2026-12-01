from django.core.management.base import BaseCommand
from core.models import MenuCategory, MenuItem

MENU_DATA = [
    {
        'name': 'Cervezas de Barril (On Tap)',
        'icon': '🍺',
        'order': 1,
        'items': [
            {
                'name': 'Schop IPA Loggia (500cc)',
                'description': 'Amargor pronunciado y balanceado (55 IBU). Lúpulos Citra y Mosaic con explosivas notas a maracuyá, pomelo y resina fresca. 6.2% ABV.',
                'price': 4900,
                'badge': 'De la Casa',
                'order': 1,
            },
            {
                'name': 'Schop Golden Ale Loggia (500cc)',
                'description': 'Cerveza rubia cristalina y ligera, suave base de malta con sutil aroma floral y final limpio y refrescante. 4.8% ABV.',
                'price': 4500,
                'badge': 'Popular',
                'order': 2,
            },
            {
                'name': 'Schop Red Amber Ale (500cc)',
                'description': 'Color cobrizo profundo, notas a caramelo tostado, galleta horneada y toque de toffee con amargor suave. 5.5% ABV.',
                'price': 4700,
                'badge': 'Favorito',
                'order': 3,
            },
            {
                'name': 'Schop Hazy NEIPA Tropical (500cc)',
                'description': 'Turbia, sedosa y jugosa. Doble dry-hopping que aporta intensas notas a mango maduro, piña colada y durazno. 6.5% ABV.',
                'price': 5400,
                'badge': 'Especial',
                'order': 4,
            },
            {
                'name': 'Schop Imperial Stout Chocolate & Café (500cc)',
                'description': 'Cerveza negra de gran cuerpo y espuma marrón cremosa, con granos de cacao orgánico y café tostado. 7.2% ABV.',
                'price': 5200,
                'badge': 'Intensa',
                'order': 5,
            },
            {
                'name': 'Flight de Degustación (4 x 150cc)',
                'description': 'Pizarra degustación con 4 estilos a elección de la barra para catar y descubrir nuevos perfiles cerveceros.',
                'price': 6900,
                'badge': 'Recomendado',
                'order': 6,
            },
        ],
    },
    {
        'name': 'Pizzas al Horno de Masa Madre',
        'icon': '🍕',
        'order': 2,
        'items': [
            {
                'name': 'Pizza Margherita Di Bufala',
                'description': 'Masa madre con 48 hrs de fermentación, salsa pomodoro San Marzano casera, mozzarella fior di latte, albahaca fresca del huerto y aceite de oliva virgen extra.',
                'price': 10900,
                'badge': 'Clásica',
                'order': 1,
            },
            {
                'name': 'Pizza Pepperoni & Hot Honey Loggia',
                'description': 'Mozzarella fundida, doble pepperoni crocante al horno de piedra y un hilo de miel picante infusionada con ajíes ahumados de la casa.',
                'price': 12500,
                'badge': 'Más Pedida',
                'order': 2,
            },
            {
                'name': 'Pizza Serrano & Rúcula Silvestre',
                'description': 'Base pomodoro, mozzarella, jamón serrano reserva en finas láminas, rúcula hidropónica fresca y reducción balsámica de Módena.',
                'price': 13500,
                'badge': 'Premium',
                'order': 3,
            },
            {
                'name': 'Pizza Mechada BBQ & Cebolla Caramelizada',
                'description': 'Carne mechada deshilachada braseada por 6 horas en cerveza negra, mozzarella, cebolla caramelizada y salsa barbacoa artesanal.',
                'price': 13900,
                'badge': 'De la Casa',
                'order': 4,
            },
            {
                'name': 'Pizza Cuatro Quesos & Miel de Palma',
                'description': 'Mozzarella, queso azul gorgonzola, queso de cabra madurado regional de Ovalle y parmesano gratinado con toque de nueces.',
                'price': 12900,
                'badge': 'Veggie',
                'order': 5,
            },
            {
                'name': 'Pizza Fugazza Rellena al Horno',
                'description': 'Doble queso mozzarella fundido, abundante cebolla marinada con orégano silvestre, aceite de oliva virgen y toque de parmesano dorado.',
                'price': 11900,
                'badge': 'Favorita',
                'order': 6,
            },
        ],
    },
    {
        'name': 'Tablas & Picoteo Cervecero',
        'icon': '🧀',
        'order': 3,
        'items': [
            {
                'name': 'Gran Tabla Loggia (Para 3-4)',
                'description': 'Jamón serrano reserva, salame ahumado artesanal, queso de cabra maduro, queso brie, aceitunas sevillanas marinadas, frutos secos tostados y panes masa madre.',
                'price': 16900,
                'badge': 'Para Compartir',
                'order': 1,
            },
            {
                'name': 'Papas Rústicas Loggia al Horno',
                'description': 'Papas rústicas con piel crujientes, bañadas en salsa de queso cheddar fundido artesanal, tocino crocante picado y cebollín fresco.',
                'price': 7900,
                'badge': 'Imperdible',
                'order': 2,
            },
            {
                'name': 'Tabla Quesos del Valle & Mieles',
                'description': 'Selección de quesos de cabra regionales de la IV región, queso azul, mermelada de pimientos ahumados casera, nueces y tostadas crujientes.',
                'price': 13900,
                'badge': 'Veggie',
                'order': 3,
            },
            {
                'name': 'Tequeños Artesanales de Queso (8 un.)',
                'description': 'Bastones dorados y crujientes rellenos de abundante queso fundido, servidos con salsa cremosa de palta, lima y cilantro fresco.',
                'price': 6900,
                'badge': 'Para Picar',
                'order': 4,
            },
            {
                'name': 'Empanaditas Cóctel Loggia (6 un.)',
                'description': 'Masa hojaldrada rellenas de carne mechada especiada a la cerveza o caprese (mozzarella, tomate y albahaca).',
                'price': 6500,
                'badge': 'Crocantes',
                'order': 5,
            },
        ],
    },
    {
        'name': 'Coctelería de Autor & Clásicos',
        'icon': '🍸',
        'order': 4,
        'items': [
            {
                'name': 'Pisco Sour Loggia 40° Especial',
                'description': 'Pisco transparente doble destilado de la zona, jugo de limón de pica fresco, sirope artesanal y gotas de amargo de angostura.',
                'price': 6500,
                'badge': 'De la Casa',
                'order': 1,
            },
            {
                'name': 'Gin Tonic Patagónico & Frutos Rojos',
                'description': 'Gin premium chileno con botánicos nativos, agua tónica británica, bayas de enebro, pomelo deshidratado y ramita de romero ahumado en vivo.',
                'price': 6900,
                'badge': 'Autor',
                'order': 2,
            },
            {
                'name': 'Aperol Spritz Veneciano',
                'description': 'Aperol italiano, espumante brut reserva bien frío, golpe de soda burbujeante y rodaja de naranja fresca.',
                'price': 6200,
                'badge': 'Fresco',
                'order': 3,
            },
            {
                'name': 'Ramazzotti Violetto Spritz',
                'description': 'Licor Ramazzotti flor de sauco y lavanda, espumante brut, agua con gas y arándanos silvestres.',
                'price': 6200,
                'badge': 'Favorito',
                'order': 4,
            },
            {
                'name': 'Mojito Silvestre en Copa Cervecera',
                'description': 'Ron blanco carta blanca, frambuesas y moras maceradas, menta fresca del huerto, lima fresca y soda.',
                'price': 6500,
                'badge': 'Frutal',
                'order': 5,
            },
        ],
    },
    {
        'name': 'Bebidas & Sin Alcohol',
        'icon': '🥤',
        'order': 5,
        'items': [
            {
                'name': 'Cerveza Artesanal 0.0% Sin Alcohol',
                'description': 'Cerveza rubia sin alcohol elaborada artesanalmente conservando todo el aroma de lúpulos frescos y cuerpo maltoso.',
                'price': 3900,
                'badge': '0% Alcohol',
                'order': 1,
            },
            {
                'name': 'Limonada Menta & Jengibre Natural',
                'description': 'Limonada casera recién exprimida con menta fresca y un toque vigorizante de jengibre natural.',
                'price': 3500,
                'badge': 'Natural',
                'order': 2,
            },
            {
                'name': 'Jugo de Frambuesa Silvestre',
                'description': '100% pulpa de frambuesas naturales batidas al instante, endulzadas a tu elección.',
                'price': 3500,
                'badge': 'Natural',
                'order': 3,
            },
            {
                'name': 'Bebida en Lata (350cc)',
                'description': 'Coca-Cola original, Zero, Sprite o Fanta bien helada.',
                'price': 2200,
                'badge': '',
                'order': 4,
            },
            {
                'name': 'Agua Mineral Puyehue (350cc)',
                'description': 'Agua mineral de vertiente en botella de vidrio, con gas o sin gas.',
                'price': 2000,
                'badge': '',
                'order': 5,
            },
        ],
    },
]


class Command(BaseCommand):
    help = 'Carga o reinicia la carta de ejemplo de Club Loggia (cervezas, pizzas y bar)'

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
                f'Listo! Menú actualizado con éxito. Categorías creadas: {created_cats}, Productos creados: {created_items}. '
                f'Total actual: {MenuCategory.objects.count()} categorías y {MenuItem.objects.count()} productos.'
            )
        )
