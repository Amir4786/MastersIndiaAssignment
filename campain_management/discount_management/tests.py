from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from datetime import date, timedelta, datetime
from .models import Campaign, Customer, CampaignCustomer

# ---------------- CRUD & Available Campaigns ----------------
class CampaignAPITestCase(APITestCase):

    def setUp(self):
        # Create a customer
        self.customer = Customer.objects.create(name="John Doe")

        # Create a campaign
        self.campaign = Campaign.objects.create(
            name="Cart Discount",
            discount_type="cart",
            discount_mode="percent",
            discount_value=10,
            start_date=date.today() - timedelta(days=1),
            end_date=date.today() + timedelta(days=10),
            budget=1000,
            used_budget=0,
            max_transaction_per_day=2,
            is_active=True
        )

        # Link customer to campaign
        self.campaign_customer = CampaignCustomer.objects.create(
            name="Eligible Campaign",
            campaign_id=self.campaign,
            user_id=self.customer,
            is_eligible=True
        )

    # ---------------- CRUD Tests ----------------

    def test_list_campaigns(self):
        url = reverse('list_campaigns')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_create_campaign(self):
        url = reverse('create_campaign')
        data = {
            "name": "Delivery Discount",
            "discount_type": "delivery",
            "discount_mode": "flat",
            "discount_value": 50,
            "start_date": str(date.today()),
            "end_date": str(date.today() + timedelta(days=5)),
            "budget": 500,
            "max_transaction_per_day": 3,
            "is_active": True
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], "Delivery Discount")

    def test_get_campaign(self):
        url = reverse('get_campaign', args=[self.campaign.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.campaign.name)

    def test_update_campaign(self):
        url = reverse('update_campaign', args=[self.campaign.id])
        data = {
            "name": "Updated Campaign",
            "discount_type": "cart",
            "discount_mode": "flat",
            "discount_value": 20,
            "start_date": str(self.campaign.start_date),
            "end_date": str(self.campaign.end_date),
            "budget": 2000,
            "max_transaction_per_day": 5,
            "is_active": True
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], "Updated Campaign")

    def test_delete_campaign(self):
        url = reverse('delete_campaign', args=[self.campaign.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Campaign.objects.filter(id=self.campaign.id).exists())

    # ---------------- Available Campaigns ----------------

    def test_available_campaigns(self):
        url = reverse('available_campaigns')
        data = {
            "customer_id": self.customer.id,
            "cart_value": 100,
            "delivery_charge": 50
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertIn('calculated_discount', response.data[0])


# ---------------- Edge-Case Tests ----------------
class CampaignEdgeCaseTests(APITestCase):

    def setUp(self):
        # Customer
        self.customer = Customer.objects.create(name="Jane Doe")

        # Campaign already expired
        self.expired_campaign = Campaign.objects.create(
            name="Expired",
            discount_type="cart",
            discount_mode="percent",
            discount_value=15,
            start_date=date.today() - timedelta(days=10),
            end_date=date.today() - timedelta(days=1),
            budget=1000,
            used_budget=0,
            max_transaction_per_day=2,
            is_active=True
        )

        # Campaign budget exhausted
        self.budget_exhausted_campaign = Campaign.objects.create(
            name="BudgetExhausted",
            discount_type="cart",
            discount_mode="flat",
            discount_value=50,
            start_date=date.today() - timedelta(days=1),
            end_date=date.today() + timedelta(days=5),
            budget=100,
            used_budget=100,
            max_transaction_per_day=2,
            is_active=True
        )

        # Campaign max transactions reached
        self.max_tx_campaign = Campaign.objects.create(
            name="MaxTxReached",
            discount_type="cart",
            discount_mode="flat",
            discount_value=20,
            start_date=date.today() - timedelta(days=1),
            end_date=date.today() + timedelta(days=5),
            budget=500,
            used_budget=0,
            max_transaction_per_day=1,
            is_active=True
        )

        # Eligible campaign for customer
        self.eligible_campaign = Campaign.objects.create(
            name="ValidCampaign",
            discount_type="cart",
            discount_mode="percent",
            discount_value=10,
            start_date=date.today() - timedelta(days=1),
            end_date=date.today() + timedelta(days=5),
            budget=500,
            used_budget=0,
            max_transaction_per_day=2,
            is_active=True
        )

        # CampaignCustomer links
        CampaignCustomer.objects.create(
            name="EligibleLink",
            campaign_id=self.eligible_campaign,
            user_id=self.customer,
            is_eligible=True
        )

        # MaxTx already used today
        CampaignCustomer.objects.create(
            name="MaxTxLink",
            campaign_id=self.max_tx_campaign,
            user_id=self.customer,
            is_eligible=True,
            used_at=datetime.today().date()
        )

    def test_expired_campaign_not_available(self):
        url = reverse('available_campaigns')
        data = {"customer_id": self.customer.id, "cart_value": 100, "delivery_charge": 50}
        response = self.client.post(url, data, format='json')
        campaigns_names = [c['name'] for c in response.data]
        self.assertNotIn(self.expired_campaign.name, campaigns_names)

    def test_budget_exhausted_campaign_not_available(self):
        url = reverse('available_campaigns')
        data = {"customer_id": self.customer.id, "cart_value": 100, "delivery_charge": 50}
        response = self.client.post(url, data, format='json')
        campaigns_names = [c['name'] for c in response.data]
        self.assertNotIn(self.budget_exhausted_campaign.name, campaigns_names)

    def test_max_transaction_reached_not_available(self):
        url = reverse('available_campaigns')
        data = {"customer_id": self.customer.id, "cart_value": 100, "delivery_charge": 50}
        response = self.client.post(url, data, format='json')
        campaigns_names = [c['name'] for c in response.data]
        self.assertNotIn(self.max_tx_campaign.name, campaigns_names)

    def test_only_eligible_campaigns_returned(self):
        url = reverse('available_campaigns')
        data = {"customer_id": self.customer.id, "cart_value": 100, "delivery_charge": 50}
        response = self.client.post(url, data, format='json')
        campaigns_names = [c['name'] for c in response.data]
        self.assertIn(self.eligible_campaign.name, campaigns_names)
