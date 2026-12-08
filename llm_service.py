import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

class SongItem(BaseModel):
    song_name: str = Field(description="ชื่อเพลง")
    artist: str = Field(description="ชื่อศิลปิน")
    lyric_snippet: str = Field(description="ตัวอย่างเนื้อเพลงสั้นๆ 1 ท่อน (ไม่เกิน 2 บรรทัด) ที่มีคำที่ค้นหาอยู่")

class SongList(BaseModel):
    songs: list[SongItem] = Field(description="รายการเพลงที่ค้นพบจำนวน 3 เพลง")

def find_songs_with_word(keyword: str, api_key: str) -> list[dict]:
    """
    ค้นหาเพลง 3 เพลงที่มีคำที่กำหนด โดยใช้ Google Gemini API
    """
    client = genai.Client(api_key=api_key)

    prompt = (
        f"ช่วยหาเพลงที่มีอยู่จริงจำนวน 3 เพลง ที่มีคำว่า '{keyword}' อยู่ในเนื้อเพลง "
        f"(สามารถเป็นเพลงไทยหรือเพลงสากลก็ได้ตามความเหมาะสมของคำ) "
        f"พร้อมระบุชื่อศิลปิน และยกตัวอย่างเนื้อเพลงสั้น ๆ เพียง 1 ท่อน (1-2 บรรทัด) ที่มีคำว่า '{keyword}' ปรากฏอยู่จริง"
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=SongList,
            temperature=0.4,  
        ),
    )
    
    parsed_result = SongList.model_validate_json(response.text)
    
    results = []
    for song in parsed_result.songs[:3]:  
        results.append({
            "ชื่อเพลง": song.song_name,
            "ศิลปิน": song.artist,
            "ตัวอย่างเนื้อเพลง": song.lyric_snippet
        })
        
    return results
