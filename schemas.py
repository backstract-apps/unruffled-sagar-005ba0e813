from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    auth_provider: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    auth_provider: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RoastSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    image_thumbnail_url: Optional[str]=None
    selected_tone: Optional[str]=None
    ai_analysis_raw: Optional[str]=None
    roast_text: Optional[str]=None
    fix_it_tips: Optional[str]=None
    color_palette: Optional[str]=None
    room_style_detected: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRoastSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    image_thumbnail_url: Optional[str]=None
    selected_tone: Optional[str]=None
    ai_analysis_raw: Optional[str]=None
    roast_text: Optional[str]=None
    fix_it_tips: Optional[str]=None
    color_palette: Optional[str]=None
    room_style_detected: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SharedCards(BaseModel):
    roast_session_id: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSharedCards(BaseModel):
    roast_session_id: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ToneVariants(BaseModel):
    roast_session_id: Optional[Union[int, float]]=None
    tone: Optional[str]=None
    roast_text: Optional[str]=None
    generated_at_dt: Optional[Any]=None


class ReadToneVariants(BaseModel):
    roast_session_id: Optional[Union[int, float]]=None
    tone: Optional[str]=None
    roast_text: Optional[str]=None
    generated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostRoastSessions(BaseModel):
    user_id: Optional[int]=None
    image_url: Optional[str]=None
    image_thumbnail_url: Optional[str]=None
    selected_tone: Optional[str]=None
    ai_analysis_raw: Optional[str]=None
    roast_text: Optional[str]=None
    fix_it_tips: Optional[str]=None
    color_palette: Optional[str]=None
    room_style_detected: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoastSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    image_url: Optional[str]=None
    image_thumbnail_url: Optional[str]=None
    selected_tone: Optional[str]=None
    ai_analysis_raw: Optional[str]=None
    roast_text: Optional[str]=None
    fix_it_tips: Optional[str]=None
    color_palette: Optional[str]=None
    room_style_detected: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostToneVariants(BaseModel):
    roast_session_id: Optional[int]=None
    tone: Optional[str]=None
    roast_text: Optional[str]=None
    generated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutToneVariantsId(BaseModel):
    id: str = Field(..., max_length=100)
    roast_session_id: Optional[int]=None
    tone: Optional[str]=None
    roast_text: Optional[str]=None
    generated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    auth_provider: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    auth_provider: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSharedCards(BaseModel):
    roast_session_id: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSharedCardsId(BaseModel):
    id: str = Field(..., max_length=100)
    roast_session_id: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoastSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_roast_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetToneVariantsIdQueryParams(BaseModel):
    """Query parameter validation for get_tone_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteToneVariantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tone_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSharedCardsIdQueryParams(BaseModel):
    """Query parameter validation for get_shared_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSharedCardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shared_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoastSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_roast_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
