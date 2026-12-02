from datetime import date, timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from .models import DailyReward, MenuCategory, MenuItem, Reservation
from .serializers import TERMS_VERSION, RegisterSerializer
from .utils import calculate_cycle_data, get_reward_status

User = get_user_model()

REGISTER_ENDPOINT = '/api/auth/register/'
LOGIN_ENDPOINT = '/api/auth/login/'
REFRESH_ENDPOINT = '/api/auth/refresh/'
ME_ENDPOINT = '/api/auth/me/'
STATUS_ENDPOINT = '/api/rewards/status/'
CLAIM_ENDPOINT = '/api/rewards/claim/'
ADMIN_USERS_ENDPOINT = '/api/admin/users/'
MENU_ENDPOINT = '/api/menu/'
ADMIN_MENU_ITEMS_ENDPOINT = '/api/admin/menu/items/'
ADMIN_MENU_CATEGORIES_ENDPOINT = '/api/admin/menu/categories/'
RESERVATIONS_ENDPOINT = '/api/reservations/'


def make_user(email='cliente@loggia.cl', password='password123', **extra):
    return User.objects.create_user(email=email, password=password, **extra)


class UtilsTests(APITestCase):
    def test_cycle_data_zero_visits(self):
        data = calculate_cycle_data(0)
        self.assertEqual(data['cycle'], 1)
        self.assertEqual(data['points'], 0)
        self.assertFalse(data['unlocked'])
        self.assertEqual(data['total_visits'], 0)

    def test_cycle_data_mid_cycle(self):
        data = calculate_cycle_data(3)
        self.assertEqual(data['cycle'], 1)
        self.assertEqual(data['points'], 3)
        self.assertFalse(data['unlocked'])

    def test_cycle_data_exact_multiple_unlocks(self):
        data = calculate_cycle_data(5)
        self.assertEqual(data['cycle'], 1)
        self.assertEqual(data['points'], 5)
        self.assertTrue(data['unlocked'])

    def test_cycle_data_rolls_to_next_cycle(self):
        data = calculate_cycle_data(6)
        self.assertEqual(data['cycle'], 2)
        self.assertEqual(data['points'], 1)
        self.assertFalse(data['unlocked'])

    def test_cycle_data_caps_at_final_cycle(self):
        data = calculate_cycle_data(25)
        self.assertEqual(data['cycle'], 5)
        self.assertEqual(data['points'], 5)
        self.assertTrue(data['unlocked'])

    def test_cycle_data_beyond_final_cycle(self):
        data = calculate_cycle_data(26)
        self.assertEqual(data['cycle'], 5)
        self.assertEqual(data['points'], 1)
        self.assertFalse(data['unlocked'])

    def test_cycle_data_all_cycles_structure(self):
        data = calculate_cycle_data(3)
        self.assertEqual(len(data['all_cycles']), 5)
        statuses = [c['status'] for c in data['all_cycles']]
        self.assertIn('in_progress', statuses)
        self.assertIn('locked', statuses)

    def test_get_reward_status_includes_staff_flag(self):
        staff = make_user(email='staff@loggia.cl', is_staff=True)
        data = get_reward_status(staff)
        self.assertTrue(data['is_staff'])

        regular = make_user(email='normal@loggia.cl')
        data = get_reward_status(regular)
        self.assertFalse(data['is_staff'])

    def test_get_reward_status_counts_visits(self):
        user = make_user()
        today = date.today()
        DailyReward.objects.create(user=user, date=today)
        DailyReward.objects.create(user=user, date=today - timedelta(days=1))
        data = get_reward_status(user)
        self.assertEqual(data['total_visits'], 2)


class ModelTests(APITestCase):
    def test_create_user_requires_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email='', password='password123')

    def test_create_user_normalizes_email(self):
        user = User.objects.create_user(email='Cliente@Loggia.cl', password='password123')
        self.assertEqual(user.email, 'Cliente@loggia.cl')
        self.assertFalse(user.is_staff)

    def test_create_superuser_sets_flags(self):
        admin = User.objects.create_superuser(email='admin@loggia.cl', password='password123')
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_daily_reward_unique_per_user_and_date(self):
        user = make_user()
        today = date.today()
        DailyReward.objects.create(user=user, date=today)
        with self.assertRaises(IntegrityError):
            DailyReward.objects.create(user=user, date=today)

    def test_daily_reward_allows_different_dates(self):
        user = make_user()
        DailyReward.objects.create(user=user, date=date.today())
        DailyReward.objects.create(user=user, date=date.today() - timedelta(days=1))
        self.assertEqual(user.rewards.count(), 2)

    def test_menu_item_string(self):
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺')
        item = MenuItem.objects.create(category=category, name='IPA', price=4900)
        self.assertIn('IPA', str(item))
        self.assertIn('$4,900', str(item))


class SerializerTests(APITestCase):
    def valid_payload(self, **overrides):
        payload = {
            'email': 'nuevo@loggia.cl',
            'password': 'password123',
            'password2': 'password123',
            'first_name': 'Cliente',
            'phone_number': '+56912345678',
            'birth_date': '2000-01-01',
            'accepted_terms': True,
        }
        payload.update(overrides)
        return payload

    def test_register_serializer_valid(self):
        serializer = RegisterSerializer(data=self.valid_payload())
        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()
        self.assertIsNotNone(user.accepted_terms_at)
        self.assertEqual(user.accepted_terms_version, TERMS_VERSION)
        self.assertTrue(user.check_password('password123'))

    def test_register_serializer_password_mismatch(self):
        serializer = RegisterSerializer(data=self.valid_payload(password2='different'))
        self.assertFalse(serializer.is_valid())
        self.assertIn('password2', serializer.errors)

    def test_register_serializer_underage(self):
        serializer = RegisterSerializer(data=self.valid_payload(birth_date='2015-01-01'))
        self.assertFalse(serializer.is_valid())
        self.assertIn('birth_date', serializer.errors)

    def test_register_serializer_terms_not_accepted(self):
        serializer = RegisterSerializer(data=self.valid_payload(accepted_terms=False))
        self.assertFalse(serializer.is_valid())
        self.assertIn('accepted_terms', serializer.errors)

    def test_register_serializer_duplicate_email(self):
        make_user(email='nuevo@loggia.cl')
        serializer = RegisterSerializer(data=self.valid_payload())
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)


class AuthApiTests(APITestCase):
    def test_register_returns_tokens_and_user(self):
        response = self.client.post(REGISTER_ENDPOINT, {
            'email': 'nuevo@loggia.cl',
            'password': 'password123',
            'password2': 'password123',
            'first_name': 'Cliente',
            'phone_number': '+56912345678',
            'birth_date': '2000-01-01',
            'accepted_terms': True,
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'], 'nuevo@loggia.cl')

    def test_register_underage_rejected(self):
        response = self.client.post(REGISTER_ENDPOINT, {
            'email': 'joven@loggia.cl',
            'password': 'password123',
            'password2': 'password123',
            'first_name': 'Cliente',
            'phone_number': '+56912345678',
            'birth_date': '2015-01-01',
            'accepted_terms': True,
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_valid(self):
        make_user()
        response = self.client.post(LOGIN_ENDPOINT, {
            'email': 'cliente@loggia.cl',
            'password': 'password123',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_login_invalid(self):
        make_user()
        response = self.client.post(LOGIN_ENDPOINT, {
            'email': 'cliente@loggia.cl',
            'password': 'wrong',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_me_requires_auth(self):
        response = self.client.get(ME_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_user(self):
        user = make_user()
        self.client.force_authenticate(user=user)
        response = self.client.get(ME_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'cliente@loggia.cl')

    def test_me_patch_updates_profile(self):
        user = make_user()
        self.client.force_authenticate(user=user)
        response = self.client.patch(ME_ENDPOINT, {
            'first_name': 'Nombre Editado',
            'phone_number': '+56987654321',
            'birth_date': '1995-06-15',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_name'], 'Nombre Editado')
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Nombre Editado')
        self.assertEqual(user.phone_number, '+56987654321')

    def test_me_patch_requires_auth(self):
        response = self.client.patch(ME_ENDPOINT, {'first_name': 'X'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_patch_rejects_underage(self):
        user = make_user()
        self.client.force_authenticate(user=user)
        response = self.client.patch(ME_ENDPOINT, {'birth_date': '2015-01-01'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_refresh_valid_token_returns_new_access(self):
        make_user()
        login = self.client.post(LOGIN_ENDPOINT, {
            'email': 'cliente@loggia.cl',
            'password': 'password123',
        }, format='json')
        refresh = login.data['refresh']
        response = self.client.post(REFRESH_ENDPOINT, {'refresh': refresh}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_refresh_invalid_token_rejected(self):
        response = self.client.post(REFRESH_ENDPOINT, {'refresh': 'invalid'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class RewardsApiTests(APITestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_authenticate(user=self.user)

    def test_status_requires_auth(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(STATUS_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_status_default(self):
        response = self.client.get(STATUS_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['points'], 0)
        self.assertEqual(response.data['total_visits'], 0)

    def test_claim_blocked_when_not_enabled(self):
        response = self.client.post(CLAIM_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.user.rewards.count(), 0)

    def test_claim_creates_reward(self):
        self.user.registration_enabled = True
        self.user.save(update_fields=['registration_enabled'])
        response = self.client.post(CLAIM_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['total_visits'], 1)
        self.assertEqual(self.user.rewards.count(), 1)

    def test_claim_auto_disables_registration(self):
        self.user.registration_enabled = True
        self.user.save(update_fields=['registration_enabled'])
        self.client.post(CLAIM_ENDPOINT)
        self.user.refresh_from_db()
        self.assertFalse(self.user.registration_enabled)

    def test_claim_duplicate_rejected(self):
        self.user.registration_enabled = True
        self.user.save(update_fields=['registration_enabled'])
        self.client.post(CLAIM_ENDPOINT)
        self.user.refresh_from_db()
        self.user.registration_enabled = True
        self.user.save(update_fields=['registration_enabled'])
        response = self.client.post(CLAIM_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.user.rewards.count(), 1)


class AdminUsersApiTests(APITestCase):
    def setUp(self):
        self.admin = make_user(email='admin@loggia.cl', is_staff=True)
        self.client.force_authenticate(user=self.admin)

    def test_admin_users_requires_staff(self):
        regular = make_user(email='regular@loggia.cl')
        self.client.force_authenticate(user=regular)
        response = self.client.get(ADMIN_USERS_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_users_lists_non_staff(self):
        make_user(email='cliente1@loggia.cl')
        make_user(email='cliente2@loggia.cl')
        response = self.client.get(ADMIN_USERS_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        emails = {u['email'] for u in response.data}
        self.assertIn('cliente1@loggia.cl', emails)
        self.assertIn('cliente2@loggia.cl', emails)
        self.assertNotIn('admin@loggia.cl', emails)

    def test_admin_registration_toggle_enables_client(self):
        client_user = make_user(email='cliente@loggia.cl')
        url = f'{ADMIN_USERS_ENDPOINT}{client_user.pk}/registration/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['registration_enabled'])
        client_user.refresh_from_db()
        self.assertTrue(client_user.registration_enabled)

    def test_admin_registration_toggle_disables_client(self):
        client_user = make_user(email='cliente@loggia.cl', registration_enabled=True)
        url = f'{ADMIN_USERS_ENDPOINT}{client_user.pk}/registration/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['registration_enabled'])
        client_user.refresh_from_db()
        self.assertFalse(client_user.registration_enabled)

    def test_admin_registration_missing_user(self):
        response = self.client.post(f'{ADMIN_USERS_ENDPOINT}99999/registration/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_admin_registration_requires_staff(self):
        regular = make_user(email='regular@loggia.cl')
        self.client.force_authenticate(user=regular)
        client_user = make_user(email='cliente@loggia.cl')
        response = self.client.post(f'{ADMIN_USERS_ENDPOINT}{client_user.pk}/registration/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class MenuApiTests(APITestCase):
    def test_public_menu_seeds_and_returns_categories(self):
        response = self.client.get(MENU_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('categories', response.data)
        self.assertGreater(len(response.data['categories']), 0)
        self.assertTrue(MenuCategory.objects.exists())

    def test_public_menu_items_are_available_only(self):
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺')
        MenuItem.objects.create(category=category, name='Disponible', price=1000, is_available=True)
        MenuItem.objects.create(category=category, name='Agotado', price=1000, is_available=False)
        response = self.client.get(MENU_ENDPOINT)
        items = response.data['categories'][0]['items']
        names = {i['name'] for i in items}
        self.assertIn('Disponible', names)
        self.assertNotIn('Agotado', names)


class AdminMenuApiTests(APITestCase):
    def setUp(self):
        self.admin = make_user(email='admin@loggia.cl', is_staff=True)
        self.client.force_authenticate(user=self.admin)

    def test_menu_items_requires_staff(self):
        regular = make_user(email='regular@loggia.cl')
        self.client.force_authenticate(user=regular)
        response = self.client.get(ADMIN_MENU_ITEMS_ENDPOINT)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_menu_item(self):
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺')
        response = self.client.post(ADMIN_MENU_ITEMS_ENDPOINT, {
            'category': category.pk,
            'name': 'Schop IPA',
            'description': 'Amarga',
            'price': 4900,
            'is_available': True,
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MenuItem.objects.count(), 1)

    def test_patch_availability(self):
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺')
        item = MenuItem.objects.create(category=category, name='IPA', price=4900)
        response = self.client.patch(
            f'{ADMIN_MENU_ITEMS_ENDPOINT}{item.pk}/',
            {'is_available': False},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        item.refresh_from_db()
        self.assertFalse(item.is_available)

    def test_delete_menu_item(self):
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺')
        item = MenuItem.objects.create(category=category, name='IPA', price=4900)
        response = self.client.delete(f'{ADMIN_MENU_ITEMS_ENDPOINT}{item.pk}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(MenuItem.objects.filter(pk=item.pk).exists())

    def test_create_category(self):
        response = self.client.post(ADMIN_MENU_CATEGORIES_ENDPOINT, {
            'name': 'Pizzas',
            'icon': '🍕',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MenuCategory.objects.filter(name='Pizzas').count(), 1)

    def test_patch_category(self):
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺', order=1)
        response = self.client.patch(
            f'{ADMIN_MENU_CATEGORIES_ENDPOINT}{category.pk}/',
            {'name': 'Cervezas de Barril', 'order': 2},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        category.refresh_from_db()
        self.assertEqual(category.name, 'Cervezas de Barril')
        self.assertEqual(category.order, 2)

    def test_delete_category_cascades_items(self):
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺')
        MenuItem.objects.create(category=category, name='IPA', price=4900)
        response = self.client.delete(f'{ADMIN_MENU_CATEGORIES_ENDPOINT}{category.pk}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(MenuCategory.objects.filter(pk=category.pk).exists())
        self.assertFalse(MenuItem.objects.filter(category=category).exists())

    def test_category_detail_missing_returns_404(self):
        response = self.client.get(f'{ADMIN_MENU_CATEGORIES_ENDPOINT}99999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_category_detail_requires_staff(self):
        regular = make_user(email='regular@loggia.cl')
        self.client.force_authenticate(user=regular)
        category = MenuCategory.objects.create(name='Cervezas', icon='🍺')
        response = self.client.patch(
            f'{ADMIN_MENU_CATEGORIES_ENDPOINT}{category.pk}/',
            {'name': 'X'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class ReservationApiTests(APITestCase):
    def reservation_payload(self, **overrides):
        payload = {
            'name': 'Cliente',
            'email': 'cliente@loggia.cl',
            'phone': '+56912345678',
            'date': str(date.today() + timedelta(days=1)),
            'time': '20:30',
            'comments': '',
        }
        payload.update(overrides)
        return payload

    def test_create_reservation(self):
        response = self.client.post(
            RESERVATIONS_ENDPOINT, self.reservation_payload(), format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_reservation_past_date_rejected(self):
        response = self.client.post(
            RESERVATIONS_ENDPOINT,
            self.reservation_payload(date=str(date.today() - timedelta(days=1))),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_reservation_missing_required_fields(self):
        response = self.client.post(RESERVATIONS_ENDPOINT, {
            'name': '',
            'email': 'no-email',
            'phone': '',
            'date': '',
            'time': '',
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_reservation_honeypot_filled_discards(self):
        payload = self.reservation_payload(website='spam-bot')
        response = self.client.post(RESERVATIONS_ENDPOINT, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Reservation.objects.count(), 0)


class NotificationTests(APITestCase):
    def setUp(self):
        self.reservation = Reservation.objects.create(
            name='Cliente',
            email='cliente@loggia.cl',
            phone='+56912345678',
            date=date.today(),
            time='20:30',
        )

    def test_to_whatsapp_adds_prefix(self):
        from .notifications import _to_whatsapp

        self.assertEqual(_to_whatsapp('+56912345678'), 'whatsapp:+56912345678')
        self.assertEqual(_to_whatsapp('whatsapp:+56912345678'), 'whatsapp:+56912345678')
        self.assertEqual(_to_whatsapp('  '), '')
        self.assertEqual(_to_whatsapp(None), '')

    @override_settings(RESERVATION_NOTIFY_EMAIL='')
    def test_send_email_skips_when_no_recipient(self):
        from .notifications import send_email_notification

        self.assertFalse(send_email_notification('subject', 'body'))

    @override_settings(
        RESERVATION_NOTIFY_EMAIL='reservas@loggia.cl',
        DEFAULT_FROM_EMAIL='from@loggia.cl',
    )
    @mock.patch('core.notifications.send_mail')
    def test_send_email_calls_send_mail(self, mock_send_mail):
        from .notifications import send_email_notification

        mock_send_mail.return_value = 1
        self.assertTrue(send_email_notification('subject', 'body'))
        mock_send_mail.assert_called_once_with(
            'subject', 'body', 'from@loggia.cl', ['reservas@loggia.cl'], fail_silently=False
        )

    @override_settings(
        RESERVATION_NOTIFY_EMAIL='reservas@loggia.cl',
        DEFAULT_FROM_EMAIL='from@loggia.cl',
    )
    @mock.patch('core.notifications.send_mail', side_effect=Exception('smtp down'))
    def test_send_email_returns_false_on_error(self, mock_send_mail):
        from .notifications import send_email_notification

        self.assertFalse(send_email_notification('subject', 'body'))

    @override_settings(TWILIO_ACCOUNT_SID='', TWILIO_AUTH_TOKEN='', TWILIO_WHATSAPP_FROM='')
    def test_send_whatsapp_skips_when_not_configured(self):
        from .notifications import send_whatsapp_message

        self.assertFalse(send_whatsapp_message('+56912345678', 'body'))

    @override_settings(
        TWILIO_ACCOUNT_SID='sid',
        TWILIO_AUTH_TOKEN='token',
        TWILIO_WHATSAPP_FROM='+14155238886',
    )
    def test_send_whatsapp_normalizes_and_calls_client(self):
        from .notifications import send_whatsapp_message

        fake_client = mock.MagicMock()
        with mock.patch.dict('sys.modules', {'twilio.rest': mock.MagicMock(Client=fake_client)}):
            result = send_whatsapp_message('+56912345678', 'body')

        self.assertTrue(result)
        fake_client.assert_called_once_with('sid', 'token')
        fake_client.return_value.messages.create.assert_called_once_with(
            from_='whatsapp:+14155238886',
            to='whatsapp:+56912345678',
            body='body',
        )

    @override_settings(ENABLE_RESERVATION_NOTIFICATIONS=False)
    def test_notify_disabled_does_nothing(self):
        from .notifications import notify_new_reservation

        with mock.patch('core.notifications.send_email_notification') as mock_email, \
                mock.patch('core.notifications.send_whatsapp_message') as mock_wa:
            notify_new_reservation(self.reservation)
            mock_email.assert_not_called()
            mock_wa.assert_not_called()

    @override_settings(
        ENABLE_RESERVATION_NOTIFICATIONS=True,
        RESERVATION_NOTIFY_EMAIL='reservas@loggia.cl',
        RESERVATION_NOTIFY_WHATSAPP='+5699999999',
    )
    @mock.patch('core.notifications.send_email_notification')
    @mock.patch('core.notifications.send_whatsapp_message')
    def test_send_reservation_notifications_calls_both(self, mock_wa, mock_email):
        from .notifications import _build_reservation_message, _send_reservation_notifications

        subject, body = _build_reservation_message(self.reservation)
        _send_reservation_notifications(subject, body, '+5699999999')

        mock_email.assert_called_once_with(subject, body)
        mock_wa.assert_called_once_with('+5699999999', body)
