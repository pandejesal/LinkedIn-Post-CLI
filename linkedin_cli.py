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

def generate_ai_post(openai_key, prompt):
    """Generate a LinkedIn post using the OpenAI API."""
    print("Generating post with AI...")
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {openai_key}",
        "Content-Type": "application/json"
    }
    
    system_prompt = "You are a professional LinkedIn ghostwriter. Write an engaging, well-formatted LinkedIn post based on the user's prompt. Do not include a title like 'Here is your post', just the raw post text ready to be published."
    
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        post_text = response.json()["choices"][0]["message"]["content"].strip()
        print("\n--- AI Generated Post ---")
        print(post_text)
        print("-------------------------\n")
        return post_text
    else:
        print(f"\n❌ Error generating AI post: {response.status_code}")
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
    parser = argparse.ArgumentParser(description="LinkedIn CLI Tool - Post to LinkedIn from your terminal, with optional AI generation.")
    parser.add_argument("-t", "--token", required=True, help="Your LinkedIn OAuth Access Token")
    
    # Mutually exclusive group: Either provide direct text or an AI prompt
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-p", "--post", help="The direct text content of your post. Use quotes for multiple words.")
    group.add_argument("--prompt", help="A prompt for the AI to generate your post.")
    
    parser.add_argument("--openai-key", help="Your OpenAI API Key (Required if using --prompt)")
    
    args = parser.parse_args()
    
    if args.prompt and not args.openai_key:
        parser.error("--openai-key is required when using --prompt")
    
    print("Authenticating with LinkedIn...")
    author_urn = get_person_urn(args.token)
    print(f"Authenticated as: {author_urn}")
    
    post_text = args.post
    
    if args.prompt:
        post_text = generate_ai_post(args.openai_key, args.prompt)
        
        # Optional: Ask for confirmation before posting when using AI
        confirm = input("Do you want to publish this AI-generated post to LinkedIn? (y/n): ")
        if confirm.lower() != 'y':
            print("Post cancelled.")
            sys.exit(0)
    
    print(f"Publishing post...")
    create_post(args.token, author_urn, post_text)

if __name__ == "__main__":
    main()
