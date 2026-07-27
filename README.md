# LinkedIn CLI Poster

A lightweight command-line tool to make text posts to LinkedIn directly from your terminal.

## Prerequisites

1. **Python 3**: Ensure you have Python installed on your machine.
2. **LinkedIn Developer Account**: You will need to create an app on LinkedIn to get API credentials.

## Step 1: Create a LinkedIn Developer Application

1. Go to the [LinkedIn Developer Portal](https://developer.linkedin.com/).
2. Click **Create app**.
3. Fill in the required details (App Name, Company Page, Privacy Policy URL, App Logo).
4. Under **Auth** -> **OAuth 2.0 settings**, add a redirect URL. You can use `http://localhost:8080/callback` (this is needed to generate a token later).
5. Go to the **Products** tab and request access to **Share on LinkedIn** and **Sign In with LinkedIn using OpenID Connect**.

## Step 2: Generate an OAuth Access Token

To post on your behalf, you need a User Access Token with the following permissions (scopes):
* `openid`
* `profile`
* `w_member_social` (allows posting)

You can generate a token quickly using the **OAuth 2.0 Tools** in the LinkedIn Developer portal, or by following the OAuth flow manually.

1. In your App settings, go to **Auth** -> **OAuth 2.0 Tools** -> **Token Inspector**.
2. Alternatively, use a tool like Postman to follow the Authorization Code Flow to get a token with the scopes mentioned above.

*Note: LinkedIn tokens typically expire after 60 days. You will need to generate a new one when it expires.*

## Step 3: Install Dependencies

Clone this repository to your computer and navigate to the directory. Install the required Python dependencies:

```bash
# Create a virtual environment (optional but recommended)
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install the requests library
pip install -r requirements.txt
```

## Step 4: Run the Tool!

Now you can run the script to post to LinkedIn. Replace `<YOUR_TOKEN>` with your actual token, and put your post content inside quotes.

```bash
python3 linkedin_cli.py --token "<YOUR_TOKEN>" --post "Hello world! This is my first post from my custom CLI tool!"
```

### Options

* `-t` or `--token`: Your LinkedIn OAuth Access Token.
* `-p` or `--post`: The text you want to post.
* `-h` or `--help`: Show the help menu.
