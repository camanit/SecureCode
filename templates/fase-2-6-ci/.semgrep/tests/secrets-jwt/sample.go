package samples

import "github.com/golang-jwt/jwt/v5"

// ruleid: hardcoded-api-key-or-token
const apiKey = "custom_token_9876543210abcdef987654"

// ok: hardcoded-api-key-or-token
const exampleApiKey = "your_api_key_placeholder"

// ruleid: hardcoded-jwt-token
const leakedJWT = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"

// ruleid: jwt-weak-hardcoded-hmac-secret
const jwtSecret = "supersecret"

func parseDemo(tokenStr string) {
	// ruleid: jwt-decode-without-verification-go
	_, _, _ = jwt.NewParser().ParseUnverified(tokenStr, jwt.MapClaims{})

	// ruleid: jwt-decode-without-verification-go
	_, _, _ = new(jwt.Parser).ParseUnverified(tokenStr, jwt.MapClaims{})
}
