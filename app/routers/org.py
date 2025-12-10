from fastapi import APIRouter, HTTPException, Depends
from app.models import CreateOrgRequest, OrgResponse, GetOrgRequest, UpdateOrgRequest, DeleteOrgRequest, TokenData
from app.database import master_db, get_org_db, client
from app.auth import hash_password, get_current_user
from bson import ObjectId

router = APIRouter()

@router.post("/create", response_model=OrgResponse)
async def create_org(request: CreateOrgRequest):
    # Check if org exists
    existing = await master_db.organizations.find_one({"name": request.organization_name})
    if existing:
        raise HTTPException(status_code=400, detail="Organization already exists")
    
    # Check if email exists
    existing_admin = await master_db.admins.find_one({"email": request.email})
    if existing_admin:
        raise HTTPException(status_code=400, detail="Email already in use")
    
    # Create admin
    hashed_pw = hash_password(request.password)
    admin_doc = {"email": request.email, "password": hashed_pw}
    admin_result = await master_db.admins.insert_one(admin_doc)
    
    # Create org
    collection_name = f"org_{request.organization_name}"
    org_doc = {
        "name": request.organization_name,
        "collection_name": collection_name,
        "admin_id": str(admin_result.inserted_id)
    }
    org_result = await master_db.organizations.insert_one(org_doc)
    
    # Update admin with org_id
    await master_db.admins.update_one({"_id": admin_result.inserted_id}, {"$set": {"org_id": str(org_result.inserted_id)}})
    
    return OrgResponse(
        organization_name=request.organization_name,
        collection_name=collection_name,
        admin_email=request.email
    )

@router.get("/get", response_model=OrgResponse)
async def get_org(organization_name: str):
    org = await master_db.organizations.find_one({"name": organization_name})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    admin = await master_db.admins.find_one({"_id": ObjectId(org["admin_id"])})
    return OrgResponse(
        organization_name=org["name"],
        collection_name=org["collection_name"],
        admin_email=admin["email"]
    )

@router.put("/update")
async def update_org(request: UpdateOrgRequest, current_user: TokenData = Depends(get_current_user)):
    # Find org by admin
    org = await master_db.organizations.find_one({"admin_id": current_user.admin_id})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Check if new org name exists
    if request.organization_name != org["name"]:
        existing = await master_db.organizations.find_one({"name": request.organization_name})
        if existing:
            raise HTTPException(status_code=400, detail="Organization name already exists")
        
        # Create new collection
        new_collection_name = f"org_{request.organization_name}"
        old_db = get_org_db(org["collection_name"])
        new_db = get_org_db(new_collection_name)
        
        # Copy data
        collections = await old_db.list_collection_names()
        for coll_name in collections:
            old_coll = old_db[coll_name]
            new_coll = new_db[coll_name]
            async for doc in old_coll.find():
                await new_coll.insert_one(doc)
        
        # Update master
        await master_db.organizations.update_one({"_id": org["_id"]}, {"$set": {"name": request.organization_name, "collection_name": new_collection_name}})
        
        # Delete old db
        await client.drop_database(org["collection_name"])
    
    # Update admin
    hashed_pw = hash_password(request.password)
    await master_db.admins.update_one({"_id": ObjectId(current_user.admin_id)}, {"$set": {"email": request.email, "password": hashed_pw}})
    
    return {"message": "Organization updated"}

@router.delete("/delete")
async def delete_org(request: DeleteOrgRequest, current_user: TokenData = Depends(get_current_user)):
    # Verify the org name matches
    org = await master_db.organizations.find_one({"name": request.organization_name, "admin_id": current_user.admin_id})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found or not authorized")
    
    # Delete collection
    await client.drop_database(org["collection_name"])
    
    # Delete from master
    await master_db.organizations.delete_one({"_id": org["_id"]})
    await master_db.admins.delete_one({"_id": ObjectId(current_user.admin_id)})
    
    return {"message": "Organization deleted"}