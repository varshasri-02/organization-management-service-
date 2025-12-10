from pydantic import BaseModel, EmailStr

class CreateOrgRequest(BaseModel):
    organization_name: str
    email: EmailStr
    password: str

class OrgResponse(BaseModel):
    organization_name: str
    collection_name: str
    admin_email: str

class GetOrgRequest(BaseModel):
    organization_name: str

class UpdateOrgRequest(BaseModel):
    organization_name: str
    email: EmailStr
    password: str

class DeleteOrgRequest(BaseModel):
    organization_name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    admin_id: str
    org_id: str