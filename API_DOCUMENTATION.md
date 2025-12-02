# API Documentation

Complete REST API documentation for TikTok Shop Profit Tracker backend.

Base URL: `http://localhost:5000/api` (development) or `https://your-app.railway.app/api` (production)

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

Token is obtained after successful TikTok OAuth flow.

## Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy"
}
```

---

## Authentication Endpoints

### Create Session

#### POST /api/auth/session

Create a user session after TikTok OAuth. Returns JWT token.

**Request Body:**
```json
{
  "tiktok_user_id": "string"
}
```

**Response:**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": null,
    "tiktok_user_id": "123456",
    "created_at": "2024-01-01T00:00:00",
    "has_active_subscription": false
  }
}
```

### Get Current User

#### GET /api/auth/me

Get authenticated user information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": null,
    "tiktok_user_id": "123456",
    "created_at": "2024-01-01T00:00:00",
    "has_active_subscription": true
  }
}
```

---

## TikTok Shop Endpoints

### Get Authorization URL

#### GET /api/tiktok/auth-url

Generate TikTok OAuth authorization URL.

**Query Parameters:**
- `state` (optional): OAuth state parameter

**Response:**
```json
{
  "auth_url": "https://services.tiktokshop.com/open/authorize?app_key=...&state=..."
}
```

### OAuth Callback

#### POST /api/tiktok/callback

Handle TikTok OAuth callback and exchange auth code for access token.

**Request Body:**
```json
{
  "code": "authorization_code_from_tiktok",
  "user_id": 1
}
```

**Response:**
```json
{
  "success": true,
  "shop": {
    "id": 1,
    "shop_id": "shop_123456",
    "shop_name": "My TikTok Shop",
    "region": "US",
    "is_connected": true,
    "last_synced_at": null,
    "created_at": "2024-01-01T00:00:00"
  },
  "tiktok_user_id": "user_123456"
}
```

### Get Connected Shops

#### GET /api/tiktok/shops

Get all connected TikTok shops for current user.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "shops": [
    {
      "id": 1,
      "shop_id": "shop_123456",
      "shop_name": "My TikTok Shop",
      "region": "US",
      "is_connected": true,
      "last_synced_at": "2024-01-01T12:00:00",
      "created_at": "2024-01-01T00:00:00"
    }
  ]
}
```

### Sync Shop Data

#### POST /api/tiktok/sync/{shop_id}

Sync order data from TikTok Shop API.

**Headers:**
```
Authorization: Bearer <token>
```

**Path Parameters:**
- `shop_id`: Integer ID of the shop

**Response:**
```json
{
  "success": true,
  "message": "Synced 25 orders",
  "synced_count": 25
}
```

### Disconnect Shop

#### POST /api/tiktok/disconnect/{shop_id}

Disconnect a TikTok shop.

**Headers:**
```
Authorization: Bearer <token>
```

**Path Parameters:**
- `shop_id`: Integer ID of the shop

**Response:**
```json
{
  "success": true,
  "message": "Shop disconnected"
}
```

---

## Dashboard Endpoints

### Get Metrics

#### GET /api/dashboard/metrics/{shop_id}

Get aggregate profit metrics for a shop. **Requires active subscription.**

**Headers:**
```
Authorization: Bearer <token>
```

**Path Parameters:**
- `shop_id`: Integer ID of the shop

**Query Parameters:**
- `days` (optional): Number of days to include (default: 30)

**Response:**
```json
{
  "metrics": {
    "gross_revenue": 5000.00,
    "total_fees": 1250.00,
    "platform_fees": 500.00,
    "payment_fees": 150.00,
    "shipping_fees": 300.00,
    "creator_commissions": 250.00,
    "refunds": 50.00,
    "other_fees": 0.00,
    "net_profit": 3750.00,
    "profit_margin": 75.00,
    "order_count": 100
  },
  "date_range": {
    "start": "2024-01-01T00:00:00",
    "end": "2024-01-31T00:00:00",
    "days": 30
  }
}
```

### Get Product Profitability

#### GET /api/dashboard/products/{shop_id}

Get profitability breakdown by product. **Requires active subscription.**

**Headers:**
```
Authorization: Bearer <token>
```

**Path Parameters:**
- `shop_id`: Integer ID of the shop

**Response:**
```json
{
  "products": [
    {
      "product_id": "prod_123",
      "product_name": "Wireless Earbuds",
      "order_count": 25,
      "total_quantity": 30,
      "gross_revenue": 1500.00,
      "total_fees": 375.00,
      "net_profit": 1125.00,
      "profit_margin": 75.00
    },
    {
      "product_id": "prod_456",
      "product_name": "Phone Case",
      "order_count": 50,
      "total_quantity": 75,
      "gross_revenue": 750.00,
      "total_fees": 250.00,
      "net_profit": 500.00,
      "profit_margin": 66.67
    }
  ]
}
```

### Get Overview

#### GET /api/dashboard/overview

Get overview of all connected shops. **No subscription required.**

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "shops": [
    {
      "shop": {
        "id": 1,
        "shop_id": "shop_123456",
        "shop_name": "My TikTok Shop",
        "region": "US",
        "is_connected": true,
        "last_synced_at": "2024-01-01T12:00:00",
        "created_at": "2024-01-01T00:00:00"
      },
      "metrics": {
        "gross_revenue": 5000.00,
        "total_fees": 1250.00,
        "net_profit": 3750.00,
        "profit_margin": 75.00,
        "order_count": 100
      }
    }
  ]
}
```

---

## Stripe Endpoints

### Create Checkout Session

#### POST /api/stripe/create-checkout-session

Create a Stripe Checkout session for subscription.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "success_url": "https://yourapp.com/dashboard?session_id={CHECKOUT_SESSION_ID}",
  "cancel_url": "https://yourapp.com/pricing"
}
```

**Response:**
```json
{
  "checkout_url": "https://checkout.stripe.com/pay/cs_test_...",
  "session_id": "cs_test_..."
}
```

### Create Customer Portal Session

#### POST /api/stripe/create-portal-session

Create a Stripe Customer Portal session for managing subscription.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "return_url": "https://yourapp.com/dashboard"
}
```

**Response:**
```json
{
  "portal_url": "https://billing.stripe.com/session/..."
}
```

### Webhook Handler

#### POST /api/stripe/webhook

Handle Stripe webhook events. **Called by Stripe, not by clients.**

**Headers:**
```
Stripe-Signature: <stripe-signature>
```

**Request Body:** (Raw Stripe webhook payload)

**Response:**
```json
{
  "success": true
}
```

**Handled Events:**
- `checkout.session.completed` - Subscription created
- `customer.subscription.updated` - Subscription status changed
- `customer.subscription.deleted` - Subscription cancelled

### Get Subscription Status

#### GET /api/stripe/subscription-status

Get current user's subscription status.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "has_subscription": true,
  "subscription": {
    "id": 1,
    "status": "active",
    "is_active": true,
    "current_period_start": "2024-01-01T00:00:00",
    "current_period_end": "2024-02-01T00:00:00",
    "stripe_customer_id": "cus_..."
  }
}
```

---

## Error Responses

All endpoints may return these error responses:

### 400 Bad Request
```json
{
  "error": "Invalid request parameters"
}
```

### 401 Unauthorized
```json
{
  "error": "Token is missing"
}
```

```json
{
  "error": "Token is invalid or expired"
}
```

### 403 Forbidden
```json
{
  "error": "Active subscription required"
}
```

### 404 Not Found
```json
{
  "error": "Shop not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Failed to sync shop data"
}
```

---

## Rate Limiting

Currently no rate limiting is implemented. Consider adding rate limiting in production using Flask-Limiter.

## CORS

CORS is configured to allow requests from the frontend URL specified in `FRONTEND_URL` environment variable.

## Security

- All endpoints use HTTPS in production
- JWT tokens expire after 24 hours
- Stripe webhook signatures are verified
- SQL injection prevention via SQLAlchemy ORM
- Input validation on all endpoints

## Testing

Use these tools to test the API:

1. **cURL**:
```bash
curl -X GET http://localhost:5000/health
```

2. **Postman**: Import endpoints and save token in environment variables

3. **Thunder Client** (VS Code extension): Lightweight API testing

4. **Python requests**:
```python
import requests

response = requests.get('http://localhost:5000/health')
print(response.json())
```

---

For more information, see the [README.md](README.md) and [DEPLOYMENT.md](DEPLOYMENT.md).

