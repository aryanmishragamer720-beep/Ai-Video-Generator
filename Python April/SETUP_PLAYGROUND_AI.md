# Setup Playground AI for Unlimited Free Images

## Why Playground AI? 🔥
- ✅ **UNLIMITED free images per day** (#1 most generous free tier)
- ✅ **Playground v2** model: Best quality free AI images
- ✅ **Instant generation**: Create unlimited variations
- ✅ **No watermarks** on free tier
- ✅ **Commercial use** allowed on free tier

---

## Quick Setup (2 minutes)

### Step 1: Sign Up (Free)
- Go to: https://playgroundai.com/
- Click "Sign Up" and create account (email or Google)

### Step 2: Get API Credentials
1. After signup, go to: https://playgroundai.com/settings/api
2. Copy your **API Key**
3. Copy your **Secret Key**

### Step 3: Add to .env File
Open `.env` in your project root and add:

```
PLAYGROUND_API_KEY=your_api_key_here
PLAYGROUND_SECRET_KEY=your_secret_key_here
```

### Step 4: Restart Flask
Stop the Flask server (Ctrl+C) and start again:
```bash
python frontend.py
```

### Step 5: Generate Images!
1. Open http://localhost:5000 in your browser
2. Go to **Image Generator** panel
3. Enter a prompt (e.g., "mountain landscape at sunset")
4. Click **Generate Image**
5. Unlimited free images! 🎉

---

## Example Prompts

Try these to see quality:

**Landscapes:**
- "breathtaking mountain landscape with lake, sunset, golden hour"
- "tropical beach with palm trees, crystal clear water, digital art"
- "autumn forest with golden leaves, peaceful, highly detailed"

**Abstract:**
- "colorful abstract technology background, neon lights, digital"
- "cosmic galaxy with stars and nebula, space, vibrant colors"
- "cyberpunk city at night with neon signs, rain, moody"

**People & Art:**
- "portrait of a woman, beautiful face, soft lighting, digital art"
- "steampunk robot, intricate details, brass and gears, cinematic"
- "anime girl, colorful, vibrant, studio ghibli style"

---

## Pricing (Stay Free!)
- Free tier: **Unlimited images per day**
- Pro tier: Faster generation, more options
- **Stick with free tier** - it's plenty!

---

## Troubleshooting

### Error: "Credentials not configured"
- Make sure you added `PLAYGROUND_API_KEY` and `PLAYGROUND_SECRET_KEY` to `.env`
- Restart Flask server
- Check That credentials are copied correctly (no extra spaces)

### Error: "Invalid credentials"
- Go back to https://playgroundai.com/settings/api
- Make sure you're using the **API Key** (not your user key)
- Copy the exact strings without extra spaces

### Image generation is slow
- First generation can take 10-30 seconds
- Playground AI might be busy - try again
- Free tier generation is slower than paid

### Error: 401 Unauthorized
- Your credentials are wrong
- Double-check at: https://playgroundai.com/settings/api
- Make sure keys don't have extra spaces

---

## Generating Many Images?

Free tier: **Unlimited per day!**

For video generation workflow:
1. Generate AI script (Ollama - local, free)
2. Generate image (Playground AI - free)
3. Create video (MoviePy - local, free)
4. Download video (local, free)

**Everything completely FREE!** 🚀

---

## Get Help
- Playground AI Docs: https://playground.com/docs
- API Reference: https://playground.com/api/docs

That's it! You're ready to generate unlimited images! 🎨
