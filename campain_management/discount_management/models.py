from django.db import models

# Create your models here.
class Campaign(models.Model):
    DISCOUNT_TYPE = [('cart','Cart'),('delivery','Delivery')]
    DISCOUNT_MODE = [('flat','Flat'),('percent','Percent')]
    name = models.CharField(max_length=20)
    discount_type = models.CharField(max_length=20,choices=DISCOUNT_TYPE)
    discount_mode = models.CharField(max_length=20,choices=DISCOUNT_MODE)
    discount_value = models.FloatField()
    start_date = models.DateField()
    end_date = models.DateField()
    budget = models.FloatField()
    used_budget = models.FloatField(default=0)
    max_transaction_per_day = models.IntegerField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Customer(models.Model):
    name = models.CharField(max_length=20,)

    def __str__(self):
        return self.name

class CampaignCustomer(models.Model):
    name = models.CharField(max_length=20,)
    campaign_id = models.ForeignKey(Campaign, null=True, on_delete=models.SET_NULL, related_name="cc_campaign")
    user_id = models.ForeignKey(Customer, null=True, on_delete=models.SET_NULL, related_name="cc_customer")
    is_eligible = models.BooleanField(default=False)
    discount_applied = models.FloatField(null=True, blank=True)
    used_at = models.DateTimeField(null=True, blank=True)


    def __str__(self):
        return self.name

