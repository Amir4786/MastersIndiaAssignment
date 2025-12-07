from rest_framework import serializers
from .models import Campaign, Customer, CampaignCustomer

class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = "__all__"

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"

class CampaignCustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CampaignCustomer
        fields = "__all__"
