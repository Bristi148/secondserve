# SecondServe Organization Onboarding, Security, and Pricing

## 1. Target Organizations
SecondServe is built for:
- Food banks operating in Dhaka
- NGOs involved in surplus food collection and community distribution
- Community centers, orphanages, and shelters coordinating regular meal support
- Volunteer-led food rescue networks

## 2. Subscription Model
SecondServe uses a monthly SaaS subscription model for partner organizations:
- **Basic / Trial Plan:** Free onboarding tier for small community groups to log and track donations and test AI-assisted coordination.
- **Organization Plan:** Fixed monthly subscription for active NGOs and food banks needing multi-role team access, expiry monitoring, AI chat assistant with live database tools, and SOP knowledge search.

## 3. Account Security Policy
- Passwords are stored using **bcrypt** salting and hashing.
- API access uses signed **JWT** bearer tokens with configurable expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`).
- **Account Lockout:** After **3 consecutive failed login attempts**, the account is automatically locked (`is_active = false`) and requires an Admin to reactivate it.
