import argparse
import requests
import sys

def get_person_urn(access_token):
    """Fetch the user's URN using the userinfo endpoint (OIDC)."""
    url = "https://api.linkedin.com/v2/userinfo"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        user_id = response.json().get('sub')
        if not user_id:
            return get_person_urn_legacy(access_token)
        return f"urn:li:person:{user_id}"
    elif response.status_code in (401, 403):
        # Fallback to /v2/me for older token scopes
        return get_person_urn_legacy(access_token)
    else:
        print(f"Error fetching user profile: {response.status_code}")
        print(response.text)
        sys.exit(1)

def get_person_urn_legacy(access_token):
    """Fetch the user's URN using the legacy /v2/me endpoint."""
    url = "https://api.linkedin.com/v2/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        user_id = response.json().get('id')
        return f"urn:li:person:{user_id}"
    else:
        print(f"Error fetching user profile from /v2/me: {response.status_code}")
        print("Make sure your access token is valid and has the correct permissions (openid, profile, w_member_social).")
        print(response.text)
        sys.exit(1)

def create_post(access_token, author_urn, text):
    """Create a text post on LinkedIn."""
    url = "https://api.linkedin.com/v2/ugcPosts"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json"
    }
    
    payload = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {
                    "text": text
                },
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 201:
        print("\n✅ Successfully published post to LinkedIn!")
        post_id = response.headers.get("X-RestLi-Id", "Unknown ID")
        print(f"Post URN: {post_id}")
    else:
        print(f"\n❌ Error creating post: {response.status_code}")
        print(response.text)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="LinkedIn CLI Tool - Post to LinkedIn from your terminal.")
    parser.add_argument("-t", "--token", required=True, help="Your LinkedIn OAuth Access Token")
    parser.add_argument("-p", "--post", required=True, help="The text content of your post. Use quotes for multiple words.")
    
    args = parser.parse_args()
    
    print("Authenticating with LinkedIn...")
    author_urn = get_person_urn(args.token)
    print(f"Authenticated as: {author_urn}")
    
    print(f"Publishing post: '{args.post}'")
    create_post(args.token, author_urn, args.post)

if __name__ == "__main__":
    main()
