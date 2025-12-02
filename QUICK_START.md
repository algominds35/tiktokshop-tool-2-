# Quick Start Guide

Get your TikTok Shop Profit Tracker running locally in 5 minutes!

## Prerequisites

- Python 3.11+
- Node.js 18+
- Git

## 1. Get API Credentials

Before starting, gather these credentials:

### Supabase (Free)
1. Sign up at [supabase.com](https://supabase.com)
2. Create new project
3. Copy connection string from Settings > Database

### TikTok Shop API
- App Key: `6i9mmliq7f4dn` (already configured)
- App Secret: Get from [TikTok Developer Portal](https://partner.tiktokshop.com/dev)
- Configure redirect URI: `http://localhost:3000/auth/callback`

### Stripe (Test Mode)
1. Sign up at [stripe.com](https://stripe.com)
2. Get test keys from Dashboard > Developers > API keys
3. Create test product for $29/month
4. Copy Price ID

## 2. Clone and Setup

```bash
# Clone repository
git clone <your-repo-url>
cd tiktok

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
FLASK_ENV=development
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
DATABASE_URL=your-supabase-connection-string
TIKTOK_APP_KEY=6i9mmliq7f4dn
TIKTOK_APP_SECRET=your-tiktok-secret
TIKTOK_REDIRECT_URI=http://localhost:3000/auth/callback
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PRICE_ID=price_...
FRONTEND_URL=http://localhost:3000
JWT_SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
EOF

# Initialize database
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"

# Start backend
python run.py
```

Backend runs on `http://localhost:5000`

## 3. Setup Frontend (New Terminal)

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cat > .env << EOF
REACT_APP_API_URL=http://localhost:5000
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_...
EOF

# Start frontend
npm start
```

Frontend runs on `http://localhost:3000`

## 4. Test the App

1. Open `http://localhost:3000`
2. Click "Connect TikTok Shop"
3. Authorize with your TikTok Shop account
4. You'll be redirected to dashboard
5. Click "Subscribe" to test Stripe (use test card: `4242 4242 4242 4242`)
6. Click "Sync Data" to fetch orders

## 5. Test Stripe Webhooks Locally

In a third terminal:

```bash
# Install Stripe CLI
brew install stripe/stripe-cli/stripe  # macOS
# or download from: https://stripe.com/docs/stripe-cli

# Login
stripe login

# Forward webhooks
stripe listen --forward-to localhost:5000/api/stripe/webhook
```

Copy the webhook signing secret to your backend `.env` file.

## Troubleshooting

### Backend won't start
- Check if port 5000 is available
- Verify DATABASE_URL is correct
- Ensure all dependencies installed

### Frontend won't start
- Check if port 3000 is available
- Run `npm install` again
- Clear `node_modules` and reinstall

### OAuth redirect fails
- Verify redirect URI in TikTok Developer Portal matches exactly
- Check TikTok App Secret is correct

### Database connection error
- Verify Supabase connection string format
- Check if IP is allowed in Supabase settings

## Next Steps

- Read full [README.md](README.md) for detailed documentation
- See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- Review code in `backend/app/` and `frontend/src/`

## Useful Commands

```bash
# Backend
python run.py                    # Start server
flask db migrate -m "message"    # Create migration
flask db upgrade                 # Apply migrations

# Frontend
npm start                        # Development server
npm run build                    # Production build
npm test                         # Run tests

# Database
# Access Python shell with app context
python
>>> from app import create_app, db
>>> app = create_app()
>>> app.app_context().push()
>>> from app.models import User, Shop, Order
>>> User.query.all()  # Query users
```

## Development Tips

1. **Hot Reload**: Both backend and frontend auto-reload on code changes
2. **Debug Mode**: Flask runs in debug mode locally (shows detailed errors)
3. **React DevTools**: Install browser extension for React debugging
4. **Database GUI**: Use TablePlus or pgAdmin to view Supabase data
5. **API Testing**: Use Postman or Thunder Client for API testing

## Test Cards (Stripe Test Mode)

- Success: `4242 4242 4242 4242`
- Decline: `4000 0000 0000 0002`
- Requires Auth: `4000 0025 0000 3155`

Any future expiry date and CVC will work.

---

Need help? Check the [README.md](README.md) or [DEPLOYMENT.md](DEPLOYMENT.md) for more details!

