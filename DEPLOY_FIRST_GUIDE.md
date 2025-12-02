# Deploy First Guide - Skip Local Setup

Deploy your TikTok Shop Profit Tracker directly to production without local setup!

## Why Deploy First?

✅ No Python/Node.js setup needed locally
✅ No database configuration on your machine  
✅ Environment variables managed in cloud dashboards
✅ Test with real URLs immediately
✅ Easier for Windows users (no chmod, bash scripts, etc.)

---

## 🎯 Step-by-Step Deployment

### 1️⃣ Setup Supabase Database (5 minutes)

#### Create Database
1. Go to [supabase.com](https://supabase.com)
2. Sign up → Create new project
3. Project details:
   - **Name**: `tiktok-profit-tracker`
   - **Database Password**: Create strong password (SAVE THIS!)
   - **Region**: Choose closest to you
4. Wait 2 minutes for provisioning

#### Get Connection String
1. Go to **Settings** (gear icon) → **Database**
2. Find **Connection String** section
3. Select **URI** tab
4. Copy the string (looks like):
   ```
   postgresql://postgres:[YOUR-PASSWORD]@db.abcdefg.supabase.co:5432/postgres
   ```
5. Replace `[YOUR-PASSWORD]` with your actual password
6. **Save this** - you'll need it for Railway

---

### 2️⃣ Deploy Backend to Railway (10 minutes)

#### Setup Railway Account
1. Go to [railway.app](https://railway.app)
2. Click "Login" → Sign in with GitHub
3. Authorize Railway to access your repositories

#### Push Code to GitHub (if not already)
```bash
cd C:\Users\mrjoj\tiktok
git init
git add .
git commit -m "Initial commit - TikTok Profit Tracker"

# Create new GitHub repo at github.com/new
# Then:
git remote add origin https://github.com/YOUR-USERNAME/tiktok-profit-tracker.git
git branch -M main
git push -u origin main
```

#### Deploy to Railway
1. In Railway dashboard, click **"New Project"**
2. Select **"Deploy from GitHub repo"**
3. Choose your `tiktok-profit-tracker` repository
4. Railway will auto-detect it's a Python app
5. Click **"Deploy Now"**

#### Configure Environment Variables

1. In your Railway project, click **"Variables"** tab
2. Click **"Raw Editor"**
3. Paste this (fill in your actual values):

```env
FLASK_ENV=production
SECRET_KEY=<generate-random-32-char-string>
DATABASE_URL=postgresql://postgres:YOUR-PASSWORD@db.xyz.supabase.co:5432/postgres
TIKTOK_APP_KEY=6i9mmliq7f4dn
TIKTOK_APP_SECRET=<your-tiktok-app-secret>
TIKTOK_REDIRECT_URI=https://your-app.vercel.app/auth/callback
STRIPE_SECRET_KEY=sk_test_<your-stripe-secret>
STRIPE_PUBLISHABLE_KEY=pk_test_<your-stripe-publishable>
STRIPE_WEBHOOK_SECRET=whsec_placeholder
STRIPE_PRICE_ID=price_<your-price-id>
FRONTEND_URL=https://your-app.vercel.app
JWT_SECRET_KEY=<generate-random-32-char-string>
```

**To generate SECRET_KEY and JWT_SECRET_KEY:**
- Go to [randomkeygen.com](https://randomkeygen.com/)
- Copy two "CodeIgniter Encryption Keys"
- Or use: `openssl rand -base64 32` in terminal

4. Click **"Update Variables"**
5. Railway will automatically redeploy

#### Get Your Backend URL
1. Go to **"Settings"** tab
2. Under **"Domains"**, click **"Generate Domain"**
3. Copy the URL (like `https://tiktok-profit-tracker-production.up.railway.app`)
4. **Save this** - you'll need it for frontend

#### Initialize Database
1. In Railway, click **"Deployments"** tab
2. Click the latest deployment
3. Click **"View Logs"**
4. Once deployment succeeds, the database tables will be created automatically

---

### 3️⃣ Deploy Frontend to Vercel (5 minutes)

#### Setup Vercel Account
1. Go to [vercel.com](https://vercel.com)
2. Sign up with GitHub
3. Authorize Vercel

#### Deploy Project
1. Click **"Add New..."** → **"Project"**
2. Import your `tiktok-profit-tracker` repository
3. Configure:
   - **Framework Preset**: Create React App
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `build`

#### Add Environment Variables
Before deploying, click **"Environment Variables"**:

```env
REACT_APP_API_URL=https://your-backend-url.railway.app
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_key
```

(Use your actual Railway backend URL from step 2)

4. Click **"Deploy"**
5. Wait ~2 minutes for build

#### Get Your Frontend URL
After deployment:
1. Vercel shows your live URL (like `https://tiktok-profit-tracker.vercel.app`)
2. Click it to test!
3. **Copy this URL** - you'll need it

---

### 4️⃣ Update Configuration with Real URLs (5 minutes)

Now that you have real URLs, update them:

#### Update Railway Backend Variables
1. Go back to Railway project
2. Click **"Variables"** tab
3. Update these two:
   ```env
   FRONTEND_URL=https://your-app.vercel.app
   TIKTOK_REDIRECT_URI=https://your-app.vercel.app/auth/callback
   ```
4. Railway will auto-redeploy

#### Configure TikTok Shop App
1. Go to [TikTok Developer Portal](https://partner.tiktokshop.com/dev)
2. Select your app
3. App Settings → **Redirect URI**
4. Add: `https://your-app.vercel.app/auth/callback`
5. Make sure you have these scopes enabled:
   - ✅ `seller.order.info`
   - ✅ `seller.finance.info`
6. Save

#### Setup Stripe Webhook
1. Go to [Stripe Dashboard](https://dashboard.stripe.com)
2. **Developers** → **Webhooks**
3. Click **"Add endpoint"**
4. Endpoint URL: `https://your-backend-url.railway.app/api/stripe/webhook`
5. Select events:
   - `checkout.session.completed`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
6. Click **"Add endpoint"**
7. Copy the **Signing secret** (starts with `whsec_`)

#### Update Railway with Webhook Secret
1. Back to Railway → **Variables**
2. Update:
   ```env
   STRIPE_WEBHOOK_SECRET=whsec_your_actual_secret
   ```
3. Save (auto-redeploys)

---

### 5️⃣ Get Your API Keys

You still need to get these keys. Here's the quick version:

#### Stripe (5 minutes)
1. Go to [stripe.com](https://stripe.com) → Sign up
2. **Developers** → **API keys** → Copy test keys
   - `pk_test_...` (publishable)
   - `sk_test_...` (secret)
3. **Products** → **Add product**
   - Name: "TikTok Profit Tracker Pro"
   - Price: $29.00/month recurring
   - Copy `price_...` ID
4. Add all three to Railway and Vercel environment variables

#### TikTok Shop (5 minutes)
1. Go to [TikTok Seller Center](https://seller-us.tiktok.com/)
2. Partner Center → Developer Portal
3. Create/select app
4. Copy **App Secret**
5. Add to Railway: `TIKTOK_APP_SECRET=your_secret`

---

## ✅ Testing Your Live App

### 1. Test Backend Health
```bash
curl https://your-backend-url.railway.app/health
```

Should return: `{"status":"healthy"}`

### 2. Test Frontend
1. Visit: `https://your-app.vercel.app`
2. Should see beautiful landing page

### 3. Test OAuth Flow
1. Click "Connect TikTok Shop"
2. Should redirect to TikTok authorization
3. Authorize → Should redirect back to dashboard
4. Check Railway logs for any errors

### 4. Test Stripe Subscription
1. Click "Subscribe ($29/mo)"
2. Use test card: `4242 4242 4242 4242`
3. Any future date, any CVC
4. Complete checkout
5. Dashboard should unlock

### 5. Test Data Sync
1. Click "Sync Data"
2. Orders should load from TikTok
3. Metrics should appear

---

## 🐛 Troubleshooting

### Backend Deployment Failed
**Check Railway logs:**
1. Railway → Deployments → Latest → View Logs
2. Common issues:
   - Missing environment variables
   - Wrong `DATABASE_URL` format
   - Module import errors

**Fix:** Verify all environment variables are set correctly

### Frontend Build Failed
**Check Vercel logs:**
1. Vercel → Deployments → Latest → View Function Logs
2. Common issues:
   - Missing `REACT_APP_` prefix on env vars
   - Wrong API URL

**Fix:** Environment variables must start with `REACT_APP_`

### OAuth Redirect Not Working
**Problem:** After TikTok authorization, getting error

**Fix:**
1. Verify redirect URI in TikTok Developer Portal matches **exactly**
2. Should be: `https://your-app.vercel.app/auth/callback`
3. No trailing slash
4. Must be HTTPS in production

### Stripe Webhook Not Receiving Events
**Check Stripe Dashboard:**
1. Developers → Webhooks → Your endpoint
2. Click "Send test webhook"
3. Check "Response" tab

**Fix:**
1. Verify webhook URL is correct
2. Check `STRIPE_WEBHOOK_SECRET` in Railway
3. Review Railway logs when webhook fires

### Database Connection Error
**Problem:** Backend logs show "Connection refused"

**Fix:**
1. Verify `DATABASE_URL` is correct
2. Check Supabase is running (go to supabase.com)
3. Ensure password is correct in URL
4. Format: `postgresql://postgres:password@host:5432/postgres`

---

## 🎨 Customization After Deployment

### Add Custom Domain (Vercel)
1. Vercel → Settings → Domains
2. Add your domain
3. Update DNS records
4. Update TikTok redirect URI to use custom domain

### Add Custom Domain (Railway)
1. Railway → Settings → Custom Domain
2. Add domain
3. Update DNS
4. Update `FRONTEND_URL` and Stripe webhook URL

### Scale Backend
Railway auto-scales, but you can:
1. Settings → Increase memory/CPU
2. Monitor usage in dashboard

---

## 💰 Costs

**Free Tier (Perfect for Testing):**
- Supabase: Free (500MB database, 2GB bandwidth)
- Railway: $5 credit/month (usually enough for development)
- Vercel: Free unlimited
- Stripe: No cost until processing real payments

**After 100 Customers:**
- Revenue: $2,900/month
- Costs: ~$20-50/month
- Net: ~$2,850/month 💰

---

## 🔄 Making Changes

After deployment, to update your app:

```bash
# Make your changes locally
git add .
git commit -m "Update feature"
git push

# Railway and Vercel auto-deploy on push!
```

Both Railway and Vercel automatically deploy when you push to GitHub. No manual redeployment needed!

---

## 📊 Monitoring

### Railway
- View logs: Deployments → Latest → View Logs
- Monitor CPU/Memory: Metrics tab
- Check deployments: Deployments tab

### Vercel  
- View logs: Deployments → Latest → Functions
- Check builds: Deployments tab
- Analytics: Analytics tab

### Stripe
- Dashboard → Payments (see all transactions)
- Webhooks (see webhook delivery status)
- Customers (manage subscriptions)

---

## 🎉 You're Live!

Your app is now running in production! 

**Next Steps:**
1. Test thoroughly with test accounts
2. Invite beta users
3. Switch to Stripe live mode when ready
4. Add custom domain
5. Set up monitoring (Sentry, LogRocket)

**Share your live URL:**
```
🚀 Frontend: https://your-app.vercel.app
🔧 Backend: https://your-backend.railway.app
📊 Database: Supabase
💳 Payments: Stripe
```

---

**Need help?** Check Railway logs, Vercel logs, and the main [DEPLOYMENT.md](DEPLOYMENT.md) guide!

