export interface Profile {
  id: string
  email: string
  role: string
  email_verified: boolean
  status: string
}

export interface TokenPair {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}
