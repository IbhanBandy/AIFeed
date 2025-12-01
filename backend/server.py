from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import base64

from models import (
    UserSignup, UserLogin, User, Token, CreateContentRequest, 
    Creation, CreationResponse, ContentType
)
from auth import (
    get_password_hash, verify_password, create_access_token, 
    get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
)
from emergentintegrations.llm.chat import LlmChat, UserMessage
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get API key
EMERGENT_LLM_KEY = os.getenv("EMERGENT_LLM_KEY")

# ============= AUTH ENDPOINTS =============

@api_router.post("/auth/signup", response_model=Token)
async def signup(user_data: UserSignup):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    existing_username = await db.users.find_one({"username": user_data.username})
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create user
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user_data.password)
    
    user_doc = {
        "_id": user_id,
        "username": user_data.username,
        "email": user_data.email,
        "password_hash": hashed_password,
        "created_at": datetime.utcnow()
    }
    
    await db.users.insert_one(user_doc)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_id}, expires_delta=access_token_expires
    )
    
    user = User(
        id=user_id,
        username=user_data.username,
        email=user_data.email,
        created_at=user_doc["created_at"]
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user)

@api_router.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    # Find user
    user = await db.users.find_one({"email": user_data.email})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Verify password
    if not verify_password(user_data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["_id"]}, expires_delta=access_token_expires
    )
    
    user_obj = User(
        id=user["_id"],
        username=user["username"],
        email=user["email"],
        created_at=user["created_at"]
    )
    
    return Token(access_token=access_token, token_type="bearer", user=user_obj)

# ============= CREATION ENDPOINTS =============

async def generate_story(prompt: str, theme: str) -> str:
    """Generate a story using AI"""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=str(uuid.uuid4()),
            system_message=f"You are a creative storyteller. Generate engaging, imaginative stories based on themes and prompts. Keep stories concise (200-300 words) and entertaining."
        ).with_model("openai", "gpt-4o")
        
        user_message = UserMessage(
            text=f"Write a creative {theme} story based on this prompt: {prompt}"
        )
        
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        logger.error(f"Error generating story: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate story: {str(e)}")

async def generate_poem(prompt: str, theme: str) -> str:
    """Generate a poem using AI"""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=str(uuid.uuid4()),
            system_message=f"You are a talented poet. Generate beautiful, creative poems with rhythm and emotion. Keep poems concise (50-100 words)."
        ).with_model("openai", "gpt-4o")
        
        user_message = UserMessage(
            text=f"Write a {theme} poem based on this prompt: {prompt}"
        )
        
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        logger.error(f"Error generating poem: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate poem: {str(e)}")

async def generate_art(prompt: str, theme: str) -> str:
    """Generate AI art and return as base64"""
    try:
        image_gen = OpenAIImageGeneration(api_key=EMERGENT_LLM_KEY)
        
        # Enhance prompt with theme
        enhanced_prompt = f"{theme} themed: {prompt}. High quality, detailed, artistic"
        
        images = await image_gen.generate_images(
            prompt=enhanced_prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            image_base64 = base64.b64encode(images[0]).decode('utf-8')
            return f"data:image/png;base64,{image_base64}"
        else:
            raise HTTPException(status_code=500, detail="No image was generated")
            
    except Exception as e:
        logger.error(f"Error generating art: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate art: {str(e)}")

@api_router.post("/create", response_model=CreationResponse)
async def create_content(
    request: CreateContentRequest,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())
):
    # Get current user
    user = await get_current_user(credentials, db)
    
    try:
        # Generate content based on type
        if request.content_type == ContentType.STORY:
            content = await generate_story(request.prompt, request.theme)
        elif request.content_type == ContentType.POEM:
            content = await generate_poem(request.prompt, request.theme)
        elif request.content_type == ContentType.ART:
            content = await generate_art(request.prompt, request.theme)
        else:
            raise HTTPException(status_code=400, detail="Invalid content type")
        
        # Save creation to database
        creation_id = str(uuid.uuid4())
        creation_doc = {
            "_id": creation_id,
            "user_id": user["_id"],
            "username": user["username"],
            "type": request.content_type.value,
            "prompt": request.prompt,
            "theme": request.theme,
            "content": content,
            "likes": [],
            "like_count": 0,
            "created_at": datetime.utcnow()
        }
        
        await db.creations.insert_one(creation_doc)
        
        creation = Creation(
            id=creation_id,
            user_id=user["_id"],
            username=user["username"],
            type=request.content_type,
            prompt=request.prompt,
            theme=request.theme,
            content=content,
            likes=[],
            like_count=0,
            created_at=creation_doc["created_at"]
        )
        
        return CreationResponse(success=True, creation=creation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating content: {str(e)}")
        return CreationResponse(success=False, message=str(e))

# ============= FEED ENDPOINTS =============

@api_router.get("/feed", response_model=List[Creation])
async def get_feed(skip: int = 0, limit: int = 20):
    """Get all creations for the feed"""
    try:
        creations = await db.creations.find().sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
        
        return [Creation(
            id=c["_id"],
            user_id=c["user_id"],
            username=c["username"],
            type=ContentType(c["type"]),
            prompt=c["prompt"],
            theme=c["theme"],
            content=c["content"],
            likes=c.get("likes", []),
            like_count=c.get("like_count", 0),
            created_at=c["created_at"]
        ) for c in creations]
    except Exception as e:
        logger.error(f"Error fetching feed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch feed: {str(e)}")

@api_router.get("/creations/user/{user_id}", response_model=List[Creation])
async def get_user_creations(user_id: str):
    """Get all creations by a specific user"""
    try:
        creations = await db.creations.find({"user_id": user_id}).sort("created_at", -1).to_list(1000)
        
        return [Creation(
            id=c["_id"],
            user_id=c["user_id"],
            username=c["username"],
            type=ContentType(c["type"]),
            prompt=c["prompt"],
            theme=c["theme"],
            content=c["content"],
            likes=c.get("likes", []),
            like_count=c.get("like_count", 0),
            created_at=c["created_at"]
        ) for c in creations]
    except Exception as e:
        logger.error(f"Error fetching user creations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch user creations: {str(e)}")

# ============= INTERACTION ENDPOINTS =============

@api_router.post("/creations/{creation_id}/like")
async def like_creation(
    creation_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())
):
    """Like a creation"""
    user = await get_current_user(credentials, db)
    user_id = user["_id"]
    
    creation = await db.creations.find_one({"_id": creation_id})
    if not creation:
        raise HTTPException(status_code=404, detail="Creation not found")
    
    likes = creation.get("likes", [])
    
    if user_id in likes:
        raise HTTPException(status_code=400, detail="Already liked")
    
    # Add like
    likes.append(user_id)
    await db.creations.update_one(
        {"_id": creation_id},
        {"$set": {"likes": likes, "like_count": len(likes)}}
    )
    
    return {"success": True, "message": "Liked successfully"}

@api_router.delete("/creations/{creation_id}/like")
async def unlike_creation(
    creation_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())
):
    """Unlike a creation"""
    user = await get_current_user(credentials, db)
    user_id = user["_id"]
    
    creation = await db.creations.find_one({"_id": creation_id})
    if not creation:
        raise HTTPException(status_code=404, detail="Creation not found")
    
    likes = creation.get("likes", [])
    
    if user_id not in likes:
        raise HTTPException(status_code=400, detail="Not liked yet")
    
    # Remove like
    likes.remove(user_id)
    await db.creations.update_one(
        {"_id": creation_id},
        {"$set": {"likes": likes, "like_count": len(likes)}}
    )
    
    return {"success": True, "message": "Unliked successfully"}

@api_router.get("/")
async def root():
    return {"message": "CreativeAI API - AI-Powered Digital Creator Platform"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
