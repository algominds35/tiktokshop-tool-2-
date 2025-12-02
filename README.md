# TikTok Shop Profit Tracker SaaS

A production-ready SaaS application that helps TikTok Shop sellers calculate their real profit after ALL fees (platform fees, payment processing, shipping, creator commissions, refunds).

## 🎯 Problem It Solves

TikTok Shop sellers get a net payout every 2 weeks but don't know their real revenue, total fees, or profit. They spend 4+ hours in Excel trying to figure it out. This app does it in 30 seconds.

## ✨ Features

- **TikTok Shop OAuth Integration** - Secure OAuth 2.0 connection
- **Real Profit Calculation** - Accurate profit after all fees
- **Dashboard Analytics** - 4 key metric cards (revenue, fees, profit, commissions)
- **Fee Breakdown** - Complete breakdown of all fee types
- **Product Profitability** - Sortable table showing which products are actually profitable
- **Stripe Subscriptions** - $29/month recurring billing
- **Production Ready** - Secure, scalable, follows best practices

## 🛠 Tech Stack

### Backend
- **Python Flask** - Web framework
- **PostgreSQL** (Supabase) - Database
- **SQLAlchemy** - ORM
- **Flask-Migrate** - Database migrations
- **JWT** - Authentication
- **Stripe** - Payment processing
- **TikTok Shop Open API** - Order and settlement data

### Frontend
- **React 18** - UI framework
- **React Router** - Navigation
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **Stripe.js** - Payment integration

### Deployment
- **Railway.app** - Backend hosting
- **Supabase** - PostgreSQL database
- **Vercel/Netlify** (recommended) - Frontend hosting

## 📁 Project Structure

```
tiktok/
├── backend/                   # Flask API
│   ├── app/
│   │   ├── models/           # Database models
│   │   │   ├── user.py
│   │   │   ├── shop.py
│   │   │   ├── order.py
│   │   │   └── subscription.py
│   │   ├── routes/           # API endpoints
│   │   │   ├── auth.py
│   │   │   ├── tiktok.py
│   │   │   ├── dashboard.py
│   │   │   └── stripe_routes.py
│   │   ├── services/         # Business logic
│   │   │   ├── tiktok_auth.py
│   │   │   ├── tiktok_api.py
│   │   │   ├── profit_calculator.py
│   │   │   └── stripe_service.py
│   │   └── utils/            # Utilities
│   │       └── jwt_utils.py
│   ├── config.py             # Configuration
│   ├── run.py                # Entry point
│   └── requirements.txt      # Python dependencies
│
├── frontend/                 # React app
│   ├── src/
│   │   ├── components/       # Reusable components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API services
│   │   ├── context/          # React context
│   │   └── App.js
│   ├── public/
│   └── package.json
│
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (Supabase account)
- TikTok Shop Developer Account
- Stripe Account

### 1. Clone Repository

```bash
git clone <your-repo-url>
cd tiktok
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from .env.example)
cp .env.example .env

# Edit .env with your credentials:
# - DATABASE_URL (from Supabase)
# - TIKTOK_APP_SECRET (from TikTok Developer Portal)
# - STRIPE_SECRET_KEY, STRIPE_PUBLISHABLE_KEY, STRIPE_WEBHOOK_SECRET, STRIPE_PRICE_ID
# - SECRET_KEY and JWT_SECRET_KEY (generate random strings)

# Initialize database
python
>>> from app import create_app, db
>>> app = create_app()
>>> with app.app_context():
...     db.create_all()
>>> exit()

# Run development server
python run.py
```

Backend will run on `http://localhost:5000`

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Edit .env with:
# REACT_APP_API_URL=http://localhost:5000
# REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_...

# Run development server
npm start
```

Frontend will run on `http://localhost:3000`

## 🔑 API Credentials Setup

### TikTok Shop API

1. Go to [TikTok Shop Developer Portal](https://partner.tiktokshop.com/dev)
2. Create a new app or use existing one
3. Note your **App Key** (already in code: `6i9mmliq7f4dn`)
4. Copy your **App Secret** to `.env`
5. Set **Redirect URI** to: `http://localhost:3000/auth/callback` (dev) or your production URL
6. Enable scopes: `seller.finance.info`, `seller.order.info`

### Stripe Setup

1. Go to [Stripe Dashboard](https://dashboard.stripe.com)
2. Get your API keys from Developers > API keys
3. Create a product and price for $29/month
4. Copy the **Price ID** (starts with `price_...`)
5. Set up webhook endpoint: `https://your-api-url/api/stripe/webhook`
6. Copy the **Webhook Secret**

### Supabase PostgreSQL

1. Create account at [Supabase](https://supabase.com)
2. Create new project
3. Go to Settings > Database
4. Copy **Connection String** (Transaction Mode)
5. Add to `.env` as `DATABASE_URL`

## 🗄️ Database Migrations

```bash
cd backend

# Initialize migrations (first time only)
flask db init

# Create migration
flask db migrate -m "Initial migration"

# Apply migration
flask db upgrade
```

## 📊 API Endpoints

### Authentication
- `POST /api/auth/session` - Create session after OAuth
- `GET /api/auth/me` - Get current user

### TikTok Shop
- `GET /api/tiktok/auth-url` - Get OAuth authorization URL
- `POST /api/tiktok/callback` - Handle OAuth callback
- `GET /api/tiktok/shops` - Get connected shops
- `POST /api/tiktok/sync/{shop_id}` - Sync shop data
- `POST /api/tiktok/disconnect/{shop_id}` - Disconnect shop

### Dashboard
- `GET /api/dashboard/metrics/{shop_id}` - Get profit metrics
- `GET /api/dashboard/products/{shop_id}` - Get product profitability
- `GET /api/dashboard/overview` - Get overview of all shops

### Stripe
- `POST /api/stripe/create-checkout-session` - Create checkout
- `POST /api/stripe/create-portal-session` - Customer portal
- `POST /api/stripe/webhook` - Webhook handler
- `GET /api/stripe/subscription-status` - Get subscription status

## 🚢 Deployment

### Backend (Railway)

1. Install Railway CLI:
```bash
npm install -g @railway/cli
```

2. Login and deploy:
```bash
cd backend
railway login
railway init
railway up
```

3. Add environment variables in Railway dashboard:
   - All variables from `.env.example`
   - Set `FLASK_ENV=production`
   - Set `FRONTEND_URL` to your frontend URL

4. Set up database:
```bash
railway run flask db upgrade
```

### Frontend (Vercel)

1. Install Vercel CLI:
```bash
npm install -g vercel
```

2. Deploy:
```bash
cd frontend
vercel
```

3. Set environment variables in Vercel dashboard:
   - `REACT_APP_API_URL` - Your Railway backend URL
   - `REACT_APP_STRIPE_PUBLISHABLE_KEY`

### Update TikTok Redirect URI

After deployment, update your TikTok App's redirect URI to:
```
https://your-frontend-domain.com/auth/callback
```

### Set Up Stripe Webhook

Update Stripe webhook endpoint to:
```
https://your-backend-domain.com/api/stripe/webhook
```

## 🔒 Security Features

- JWT-based authentication
- OAuth 2.0 for TikTok Shop (never stores passwords)
- Environment variables for secrets
- CORS configuration
- Input validation
- SQL injection prevention (SQLAlchemy ORM)
- Stripe webhook signature verification
- Token expiration handling

## 💰 Profit Calculation Logic

The app calculates net profit using:

```
Net Profit = Gross Revenue 
           - Platform Fees 
           - Payment Processing Fees 
           - Shipping Fees 
           - Creator Commissions 
           - Refunds 
           - Other Fees

Profit Margin = (Net Profit / Gross Revenue) × 100
```

All amounts are stored in cents to avoid floating-point precision issues.

## 📝 User Flow

1. User lands on homepage
2. Clicks "Connect TikTok Shop"
3. Redirected to TikTok OAuth
4. Authorizes app
5. Redirected back to app with auth code
6. Backend exchanges code for access token
7. Creates user and saves shop connection
8. User sees dashboard with "Subscribe" prompt
9. Subscribes via Stripe ($29/month)
10. Full dashboard unlocked with metrics and product table
11. Can sync data anytime
12. Manage subscription via Stripe Customer Portal

## 🧪 Testing

### Test TikTok OAuth Flow
1. Start both backend and frontend
2. Click "Connect TikTok Shop"
3. Complete OAuth authorization
4. Verify redirect to dashboard

### Test Stripe Subscription
Use Stripe test cards:
- Success: `4242 4242 4242 4242`
- Decline: `4000 0000 0000 0002`

### Test Webhook Locally
Use Stripe CLI:
```bash
stripe listen --forward-to localhost:5000/api/stripe/webhook
```

## 🐛 Troubleshooting

### Database Connection Issues
- Verify `DATABASE_URL` format: `postgresql://user:pass@host:port/db`
- Check Supabase connection pooler settings
- Ensure database allows connections from your IP

### TikTok API Errors
- Verify App Key and App Secret
- Check redirect URI matches exactly
- Ensure scopes are enabled in TikTok Developer Portal
- Check API signature generation

### Stripe Webhook Failures
- Verify webhook secret matches
- Check webhook endpoint is publicly accessible
- Review Stripe webhook logs in dashboard

## 📚 Additional Resources

- [TikTok Shop API Documentation](https://partner.tiktokshop.com/doc)
- [Stripe API Documentation](https://stripe.com/docs/api)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [React Documentation](https://react.dev/)
- [Railway Documentation](https://docs.railway.app/)

## 🤝 Support

For issues or questions:
- Check troubleshooting section above
- Review API logs in Railway dashboard
- Check browser console for frontend errors
- Verify all environment variables are set correctly

## 📄 License

Proprietary - All rights reserved

## 🎉 Success Metrics

After setup, you should be able to:
- ✅ Connect TikTok Shop via OAuth
- ✅ Sync order data automatically
- ✅ See real-time profit calculations
- ✅ View product profitability breakdown
- ✅ Process $29/month subscriptions
- ✅ Scale to multiple users

---

Built with ❤️ for TikTok Shop sellers who want to know their real profit.

