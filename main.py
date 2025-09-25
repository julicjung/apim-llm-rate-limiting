import os
from dotenv import load_dotenv
from typing import cast
import datetime
from urllib import response
from azure.identity import ClientSecretCredential
import openai
import jwt  # PyJWT package for JWT token decoding


load_dotenv()

# Load and validate environment variables
_client_id = os.getenv("AZURE_CLIENT_ID")
_client_secret = os.getenv("AZURE_CLIENT_SECRET") 
_tenant_id = os.getenv("AZURE_TENANT_ID")
_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
_api_version = os.getenv("AZURE_OPENAI_API_VERSION")
_token_scope = os.getenv("AZURE_TOKEN_SCOPE")

# Validate that all required environment variables are set
if not all([_client_id, _client_secret, _tenant_id, _endpoint, _api_version, _token_scope]):
    raise ValueError("Missing required environment variables. Please check your .env file.")

# Cast to str after validation
AZURE_CLIENT_ID = cast(str, _client_id)
AZURE_CLIENT_SECRET = cast(str, _client_secret)
AZURE_TENANT_ID = cast(str, _tenant_id)
AZURE_OPENAI_ENDPOINT = cast(str, _endpoint)
AZURE_OPENAI_API_VERSION = cast(str, _api_version)
AZURE_TOKEN_SCOPE = cast(str, _token_scope)

def main():
    
    # Get access token
    credential = ClientSecretCredential(AZURE_TENANT_ID, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET)
    token = credential.get_token(AZURE_TOKEN_SCOPE)
    
    # Decode JWT token and print claims
    try:
        # JWT tokens are in format header.payload.signature
        # We don't verify the token here, just decode it to get claims
        token_claims = jwt.decode(token.token, options={"verify_signature": False})
    #   print(f"All claims: {token_claims}")
        print(f"Roles (roles): {token_claims.get('roles', 'Not found')}")
    except Exception as e:
        print(f"Error decoding JWT token: {e}")

    # Create OpenAI client
    client = openai.AzureOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=token.token,
        api_version=AZURE_OPENAI_API_VERSION,
        # max_retries=0     # Note that SDK retries automatically respecting retry_after header
    )
    
    for i in range(3):
        print(f"\n--- Request {i+1} ---")
        # print current time before starting call, so we can check for blocked/retried calls due to throtteling
        print("Call start:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        # Call OpenAI
        resp = client.chat.completions.with_raw_response.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": "Write me a 1 page success story on using AI in insurance claims."}
            ],
            max_tokens=600
        )
        # print time when call returned
        print("Call end:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        # we expect to see only 200 as 429 will be retried by the SDK and never be returned here
        print("HTTP/Code:", resp.http_response.status_code)

        # This is a custom header set by the APIM policy 
        print("Headers/LLM Rate Limit remaining:", resp.http_response.headers.get("X-Remaining-Tokens"))  
        # This header will be set if we get 429 from the llm-rate-limit policy when rate limiting
        print("Headers/Retry-After:", resp.http_response.headers.get("Retry-After"))

        # Extract the actual response from the raw response
        response = resp.parse()  
        
        # We do not care about the LLM response polluting the terminal as part of this demo
        # print(response.choices[0].message.content)
        
        print("Usage/Prompt tokens:", response.usage.prompt_tokens) # type: ignore
        print("Usage/Completion tokens:", response.usage.completion_tokens) # type: ignore
        print("Usage/Total tokens:", response.usage.total_tokens) # type: ignore

if __name__ == "__main__":
    main()