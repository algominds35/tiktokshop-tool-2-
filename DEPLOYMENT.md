# Deployment Guide - TikTok Shop Profit Tracker

This guide provides step-by-step instructions for deploying your TikTok Shop Profit Tracker to production.

## Overview

- **Backend**: Railway.app (Flask API)
- **Database**: Supabase (PostgreSQL)
- **Frontend**: Vercel or Netlify (React)
- **Payments**: Stripe

## Prerequisites Checklist

- [ ] Supabase account and database created
- [ ] Railway.app account
- [ ] Vercel or Netlify account
- [ ] TikTok Shop Developer account with app configured
- [ ] Stripe account with product/price created
- [ ] Git repository (GitHub, GitLab, or Bitbucket)

## Step 1: Supabase Database Setup

### 1.1 Create Database

1. Go to [supabase.com](https://supabase.com)
2. Click "New Project"
3. Enter project details:
   - Name: `tiktok-profit-tracker`
   - Database Password: (save this securely)
   - Region: Choose closest to your users
4. Wait for database to provision (~2 minutes)

### 1.2 Get Connection String

1. Go to Project Settings > Database
2. Copy the **Connection String** (Transaction mode)
3. Format should be: `postgresql://postgres:[password]@[host]:5432/postgres`
4. Save this for later

### 1.3 Optional: Run Migrations Locally

```bash
cd backend
# Set DATABASE_URL in .env to your Supabase connection string
export DATABASE_URL="your-supabase-connection-string"
python
>>> from app import create_app, db
>>> app = create_app('production')
>>> with app.app_context():
...     db.create_all()
>>> exit()
```

## Step 2: Stripe Setup

### 2.1 Create Product and Price

1. Go to [Stripe Dashboard](https://dashboard.stripe.com)
2. Products > Add Product
   - Name: "TikTok Profit Tracker Pro"
   - Description: "Monthly subscription for profit analytics"
   - Price: $29.00
   - Billing: Recurring monthly
3. Copy the **Price ID** (starts with `price_`)

### 2.2 Get API Keys

1. Developers > API keys
2. Copy:
   - **Publishable key** (pk_live_...)
   - **Secret key** (sk_live_...)

### 2.3 Set Up Webhook (Do this AFTER deploying backend)

We'll come back to this in Step 4.

## Step 3: Backend Deployment (Railway)

### 3.1 Push Code to Git

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo-url>
git push -u origin main
```

### 3.2 Deploy to Railway

#### Option A: Railway CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
cd backend
railway init

# Link to GitHub repo (optional)
railway link

# Deploy
railway up
```

#### Option B: Railway Dashboard

1. Go to [railway.app](https://railway.app)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose your repository
5. Select `backend` as root directory
6. Click "Deploy"

### 3.3 Set Environment Variables

In Railway dashboard, go to your project > Variables:

```
FLASK_ENV=production
SECRET_KEY=<generate-random-32-char-string>
DATABASE_URL=<your-supabase-connection-string>
TIKTOK_APP_KEY=6i9mmliq7f4dn
TIKTOK_APP_SECRET=<your-tiktok-app-secret>
TIKTOK_REDIRECT_URI=https://your-frontend-url.com/auth/callback
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_WEBHOOK_SECRET=<will-get-this-later>
STRIPE_PRICE_ID=price_...
FRONTEND_URL=https://your-frontend-url.com
JWT_SECRET_KEY=<generate-random-32-char-string>
```

**To generate random secrets:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3.4 Get Backend URL

After deployment completes, Railway will provide a URL like:
```
https://your-app.railway.app
```

Save this URL for frontend configuration.

### 3.5 Verify Backend Health

Test your backend:
```bash
curl https://your-app.railway.app/health
# Should return: {"status":"healthy"}
```

## Step 4: Configure Stripe Webhook

### 4.1 Add Webhook Endpoint

1. Go to Stripe Dashboard > Developers > Webhooks
2. Click "Add endpoint"
3. Endpoint URL: `https://your-backend-url.railway.app/api/stripe/webhook`
4. Select events to listen to:
   - `checkout.session.completed`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
5. Click "Add endpoint"

### 4.2 Get Webhook Secret

1. Click on the newly created webhook
2. Copy the **Signing secret** (starts with `whsec_`)
3. Add to Railway environment variables as `STRIPE_WEBHOOK_SECRET`

### 4.3 Trigger Railway Redeploy

After adding webhook secret, redeploy:
- Railway CLI: `railway up`
- Dashboard: Click "Redeploy"

## Step 5: Frontend Deployment (Vercel)

### 5.1 Deploy to Vercel

#### Option A: Vercel CLI

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel

# Follow prompts:
# - Set root directory to "frontend"
# - Override settings: No
```

#### Option B: Vercel Dashboard

1. Go to [vercel.com](https://vercel.com)
2. Click "New Project"
3. Import your Git repository
4. Configure:
   - Framework Preset: Create React App
   - Root Directory: `frontend`
   - Build Command: `npm run build`
   - Output Directory: `build`
5. Click "Deploy"

### 5.2 Set Environment Variables

In Vercel dashboard, go to Project Settings > Environment Variables:

```
REACT_APP_API_URL=https://your-backend-url.railway.app
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_live_...
```

### 5.3 Redeploy

After adding environment variables:
1. Go to Deployments
2. Click "..." on latest deployment
3. Click "Redeploy"

### 5.4 Get Frontend URL

Vercel will provide a URL like:
```
https://your-app.vercel.app
```

## Step 6: Update TikTok App Configuration

1. Go to [TikTok Shop Developer Portal](https://partner.tiktokshop.com/dev)
2. Select your app
3. Go to App Settings
4. Update **Redirect URI** to:
   ```
   https://your-frontend-url.vercel.app/auth/callback
   ```
5. Save changes

## Step 7: Update Backend with Frontend URL

Go back to Railway and update the environment variable:
```
FRONTEND_URL=https://your-frontend-url.vercel.app
TIKTOK_REDIRECT_URI=https://your-frontend-url.vercel.app/auth/callback
```

Redeploy backend.

## Step 8: Testing Production Deployment

### 8.1 Test Landing Page

1. Visit `https://your-frontend-url.vercel.app`
2. Verify page loads correctly
3. Check all styling is correct

### 8.2 Test TikTok OAuth Flow

1. Click "Connect TikTok Shop"
2. Should redirect to TikTok authorization page
3. Authorize the app
4. Should redirect back to your callback page
5. Should create user and redirect to dashboard

### 8.3 Test Subscription Flow

1. On dashboard, click "Subscribe"
2. Complete checkout with test card (if using test mode):
   - Card: 4242 4242 4242 4242
   - Expiry: Any future date
   - CVC: Any 3 digits
3. Verify subscription activates
4. Check dashboard unlocks analytics

### 8.4 Test Data Sync

1. Click "Sync Data" button
2. Verify orders are fetched from TikTok
3. Check metrics display correctly
4. Verify product table populates

## Step 9: Switch to Production Mode

When ready for real customers:

### 9.1 Stripe Production Mode

1. Toggle Stripe dashboard from Test to Live mode
2. Get new API keys (pk_live_..., sk_live_...)
3. Create new product/price in live mode
4. Update Railway environment variables with live keys

### 9.2 TikTok Production App

If you have a separate production TikTok app:
1. Update `TIKTOK_APP_KEY` and `TIKTOK_APP_SECRET`
2. Ensure redirect URI is configured

## Monitoring and Maintenance

### Railway Logs

View logs in Railway dashboard:
- Click on your project
- Go to "Deployments"
- Click "View Logs"

### Database Monitoring

Monitor database in Supabase:
- Database size
- Active connections
- Query performance

### Stripe Dashboard

Monitor in Stripe:
- Successful payments
- Failed payments
- Active subscriptions
- Webhook delivery status

## Troubleshooting

### Backend Not Starting

Check Railway logs for errors:
```bash
railway logs
```

Common issues:
- Missing environment variables
- Database connection error
- Module import errors

### Frontend API Connection Fails

- Verify `REACT_APP_API_URL` is set correctly
- Check CORS configuration in backend
- Test backend health endpoint

### OAuth Redirect Fails

- Verify redirect URI matches exactly in TikTok Developer Portal
- Check for trailing slashes
- Ensure HTTPS is used in production

### Webhook Not Receiving Events

- Verify webhook URL is publicly accessible
- Check Stripe webhook logs
- Ensure `STRIPE_WEBHOOK_SECRET` is correct

## Cost Breakdown

Estimated monthly costs:

- **Railway**: $5-20 (depends on usage)
- **Supabase**: Free tier (sufficient for starting)
- **Vercel**: Free tier (sufficient)
- **Stripe**: 2.9% + $0.30 per transaction

For 100 customers paying $29/month:
- Revenue: $2,900
- Stripe fees: ~$113
- Infrastructure: ~$20
- Net: ~$2,767

## Security Checklist

- [ ] All secrets in environment variables (never in code)
- [ ] HTTPS enabled on all domains
- [ ] CORS configured correctly
- [ ] JWT secret is strong and unique
- [ ] Database connection is encrypted
- [ ] Stripe webhook signature verification enabled
- [ ] API rate limiting configured (if needed)

## Scaling Considerations

As you grow:

1. **Database**: Upgrade Supabase plan for more connections
2. **Backend**: Railway auto-scales, but monitor memory usage
3. **Rate Limiting**: Add rate limiting to API endpoints
4. **Caching**: Consider Redis for session storage
5. **Background Jobs**: Use Celery for async tasks (order syncing)

## Backup Strategy

1. **Database Backups**: 
   - Supabase provides automatic backups
   - Set up additional backup schedule if needed

2. **Code Backups**:
   - Git repository serves as backup
   - Consider GitHub repository mirroring

## Next Steps

After successful deployment:

1. Set up monitoring (Sentry, LogRocket)
2. Configure custom domain
3. Add analytics (Google Analytics, Mixpanel)
4. Set up error tracking
5. Create admin panel (optional)
6. Add email notifications (SendGrid, Mailgun)

---

🎉 Congratulations! Your TikTok Shop Profit Tracker is now live in production!

