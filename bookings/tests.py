from datetime import time, timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from courts.models import Court
from .models import Booking


class BookingTests(TestCase):
    def setUp(self):
        self.owner = self.make_user('owner')
        self.other = self.make_user('other')
        self.court = Court.objects.create(name='Court 1', rate_per_hour=Decimal('200'))
        self.day = timezone.localdate() + timedelta(days=3)

    def make_user(self, name):
        return User.objects.create_user(
            username=name, email=f'{name}@example.com', password='TestPass!234')

    def data(self, **changes):
        values = {'court': self.court.pk, 'booking_date': self.day,
                  'start_time': '10:00', 'end_time': '11:00'}
        values.update(changes)
        return values

    def make_booking(self):
        return Booking.objects.create(
            user=self.owner, court=self.court, booking_date=self.day,
            start_time=time(10), end_time=time(11), total_price=200)

    def post_create(self, **changes):
        self.client.force_login(self.owner)
        return self.client.post(reverse('bookings:booking_create'), self.data(**changes))

    def test_valid_booking_is_saved(self):
        response = self.post_create()
        self.assertRedirects(response, reverse('bookings:booking_list'))
        self.assertEqual(Booking.objects.get().total_price, Decimal('200.00'))

    def test_past_date_rejected(self):
        self.post_create(booking_date=timezone.localdate() - timedelta(days=1))
        self.assertEqual(Booking.objects.count(), 0)

    def test_end_before_start_rejected(self):
        self.post_create(end_time='09:00')
        self.assertEqual(Booking.objects.count(), 0)

    def test_double_booking_rejected(self):
        self.make_booking()
        self.post_create(start_time='10:30', end_time='11:30')
        self.assertEqual(Booking.objects.count(), 1)

    def test_login_required(self):
        response = self.client.get(reverse('bookings:booking_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)

    def test_cannot_view_another_users_booking(self):
        booking = self.make_booking()
        self.client.force_login(self.other)
        response = self.client.get(reverse('bookings:booking_detail', args=[booking.pk]))
        self.assertRedirects(response, reverse('bookings:booking_list'))

    def test_cannot_edit_another_users_booking(self):
        booking = self.make_booking()
        self.client.force_login(self.other)
        self.client.post(reverse('bookings:booking_update', args=[booking.pk]),
                         self.data(start_time='14:00', end_time='15:00'))
        booking.refresh_from_db()
        self.assertEqual(booking.start_time, time(10))

    def test_cannot_cancel_another_users_booking(self):
        booking = self.make_booking()
        self.client.force_login(self.other)
        self.client.post(reverse('bookings:booking_cancel', args=[booking.pk]))
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.PENDING)

    def test_cancel_rejects_get(self):
        booking = self.make_booking()
        self.client.force_login(self.owner)
        response = self.client.get(reverse('bookings:booking_cancel', args=[booking.pk]))
        self.assertEqual(response.status_code, 405)

    def test_invalid_id_returns_404(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse('bookings:booking_detail', args=[9999]))
        self.assertEqual(response.status_code, 404)
