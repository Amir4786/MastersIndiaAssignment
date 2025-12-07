from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import date
from .models import Campaign, Customer, CampaignCustomer
from .serializers import CampaignSerializer, CustomerSerializer, CampaignCustomerSerializer

# ----------------- CAMPAIGN CRUD -----------------

@api_view(['GET'])
def list_campaigns(request):
    """
    List all campaigns.

    Returns:
        200 OK: List of all campaigns
        Example Response:
        [
            {
                "id": 1,
                "name": "Cart Discount",
                "discount_type": "cart",
                "discount_mode": "percent",
                "discount_value": 10,
                "start_date": "2025-01-01",
                "end_date": "2025-12-31",
                "budget": 10000,
                "used_budget": 5000,
                "max_transaction_per_day": 2,
                "is_active": true
            }
        ]
    """
    campaigns = Campaign.objects.all()
    serializer = CampaignSerializer(campaigns, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def create_campaign(request):
    """
    Create a new campaign.

    Request Body:
        {
            "name": "Delivery Discount",
            "discount_type": "delivery",
            "discount_mode": "flat",
            "discount_value": 50,
            "start_date": "2025-01-01",
            "end_date": "2025-12-31",
            "budget": 5000,
            "max_transaction_per_day": 3,
            "is_active": true
        }

    Returns:
        201 Created: Campaign created successfully
        400 Bad Request: Validation errors
    """
    serializer = CampaignSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_campaign(request, pk):
    """
    Get details of a campaign by ID.

    Path Parameters:
        pk (int): Campaign ID

    Returns:
        200 OK: Campaign details
        404 Not Found: Campaign does not exist
    """
    try:
        campaign = Campaign.objects.get(pk=pk)
    except Campaign.DoesNotExist:
        return Response({"error": "Campaign not found"}, status=status.HTTP_404_NOT_FOUND)
    serializer = CampaignSerializer(campaign)
    return Response(serializer.data)


@api_view(['PUT'])
def update_campaign(request, pk):
    """
    Update a campaign by ID.

    Path Parameters:
        pk (int): Campaign ID

    Request Body: Same as create_campaign

    Returns:
        200 OK: Updated campaign
        400 Bad Request: Validation errors
        404 Not Found: Campaign does not exist
    """
    try:
        campaign = Campaign.objects.get(pk=pk)
    except Campaign.DoesNotExist:
        return Response({"error": "Campaign not found"}, status=status.HTTP_404_NOT_FOUND)
    serializer = CampaignSerializer(campaign, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def delete_campaign(request, pk):
    """
    Delete a campaign by ID.

    Path Parameters:
        pk (int): Campaign ID

    Returns:
        204 No Content: Campaign deleted successfully
        404 Not Found: Campaign does not exist
    """
    try:
        campaign = Campaign.objects.get(pk=pk)
    except Campaign.DoesNotExist:
        return Response({"error": "Campaign not found"}, status=status.HTTP_404_NOT_FOUND)
    campaign.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ----------------- AVAILABLE CAMPAIGNS -----------------

@api_view(['POST'])
def available_campaigns(request):
    """
    Fetch available campaigns for a customer based on cart parameters.

    Request Body:
        {
            "customer_id": 1,
            "cart_value": 1000,
            "delivery_charge": 50
        }

    Logic:
        - Only campaigns targeting this customer and marked eligible
        - Campaign is active by date
        - Budget not exceeded
        - Max transactions per day not exceeded
        - Discount type: cart/delivery
        - Discount mode: flat/percent

    Returns:
        200 OK: List of campaigns with calculated discount
        Example Response:
        [
            {
                "campaign_id": 1,
                "name": "Cart Discount",
                "discount_type": "cart",
                "discount_mode": "percent",
                "discount_value": 10,
                "calculated_discount": 100
            }
        ]
    """
    customer_id = request.data.get("customer_id")
    customer = Customer.objects.get(id=customer_id)
    cart_value = float(request.data.get("cart_value", 0))
    delivery_charge = float(request.data.get("delivery_charge", 0))

    today = date.today()

    # Step 1: get campaigns targeting this customer
    eligible_rows = CampaignCustomer.objects.filter(user_id_id=customer_id, is_eligible=True)
    result = []

    for row in eligible_rows:
        campaign = row.campaign_id

        # Check if campaign is active by date
        if not (campaign.start_date <= today <= campaign.end_date):
            continue

        # Check if budget is not exhausted
        if campaign.used_budget >= campaign.budget:
            continue
        used_count = CampaignCustomer.objects.filter(
            campaign_id=campaign,
            user_id=customer,
            used_at__date=today  # make sure to compare only date part
        ).count()
        if used_count >= campaign.max_transaction_per_day:
            continue

        # Check max transactions per day for this customer
        usage_today = CampaignCustomer.objects.filter(
            campaign_id=campaign,
            user_id_id=customer_id,
            used_at__date=today,
            discount_applied__isnull=False
        ).count()
        if usage_today >= campaign.max_transaction_per_day:
            continue

        # Calculate discount value
        base = cart_value if campaign.discount_type == "cart" else delivery_charge
        if campaign.discount_mode == "flat":
            discount = campaign.discount_value
        else:  # percent
            discount = base * (campaign.discount_value / 100)

        result.append({
            "campaign_id": campaign.id,
            "name": campaign.name,
            "discount_type": campaign.discount_type,
            "discount_mode": campaign.discount_mode,
            "discount_value": campaign.discount_value,
            "calculated_discount": discount
        })

    return Response(result)
