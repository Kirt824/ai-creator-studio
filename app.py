import os
from flask import Flask, render_template, request
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

app = Flask(__name__)

# Render પર Environment Variable માંથી API Key લેશે
API_KEY = os.environ.get("GEMINI_API_KEY", "")
client = genai.Client(api_key=API_KEY)

# ૩ અલગ-અલગ Hook નો સ્ટ્રક્ચર (Hook A/B Tester)
class HookOptions(BaseModel):
    suspense_hook: str = Field(description="સસ્પેન્સ અથવા પ્રશ્ન વાળો વાયરલ Hook (પહેલી 3 સેકન્ડ માટે)")
    comedy_hook: str = Field(description="કોમેડી અથવા રિલેટેબલ વાયરલ Hook")
    bold_hook: str = Field(description="શોકિંગ અથવા બોલ્ડ સ્ટેટમેન્ટ વાળો Hook")

# એડિટિંગ સ્ટેપનું સ્ટ્રક્ચર
class EditingStep(BaseModel):
    timestamp: str = Field(description="સમયગાળો, દા.ત. 0:00 - 0:03")
    visual_cut: str = Field(description="કેમેરા કટ અથવા ઝૂમ ઇફેક્ટ, દા.ત. Fast Zoom In + Shake")
    on_screen_text: str = Field(description="સ્ક્રીન પર લખવાનું ટેક્સ્ટ")
    sfx_or_meme: str = Field(description="આ સમયે વાપરવાનો Sound Effect અથવા Meme")

# સાઉન્ડ અને મીમ ડાઉનલોડ આઈટમનું સ્ટ્રક્ચર
class MediaAsset(BaseModel):
    name: str = Field(description="સાઉન્ડ અથવા મીમનું નામ, દા.ત. Vine Boom Sound Effect અથવા Hera Pheri Meme")
    usage_tip: str = Field(description="વિડિયોમાં ક્યારે અને કેમ વાપરવું તેની ટિપ (પસંદ કરેલી ભાષામાં)")
    search_keyword: str = Field(description="ડાઉનલોડ કરવા માટેનું ચોક્કસ અંગ્રેજી સર્ચ નામ")

# અપલોડ ચેકલિસ્ટ અને બેસ્ટ ટાઈમ
class UploadStrategy(BaseModel):
    best_time: str = Field(description="આ વિડિયો પોસ્ટ કરવાનો શ્રેષ્ઠ સમય અને કારણ, દા.ત. સાંજે 7:30 થી 9:00")
    cover_idea: str = Field(description="Reels/Shorts કવર ફોટો કેવો રાખવો તેની ટિપ")
    pinned_comment: str = Field(description="એન્ગેજમેન્ટ વધારવા કમેન્ટમાં શું પિન કરવું તે વાક્ય")
    checklist: list[str] = Field(description="અપલોડ કરતા પહેલા ચેક કરવાના 4 મહત્વના મુદ્દા")

# સંપૂર્ણ કન્ટેન્ટ કિટનું સ્ટ્રક્ચર
class MegaCreatorKit(BaseModel):
    hooks: HookOptions = Field(description="એક જ ટોપિક માટે 3 અલગ સ્ટાઈલના Hooks")
    script_body: str = Field(description="સીન, એક્શન અને ડાયલોગ સાથે સંપૂર્ણ સ્ક્રિપ્ટ")
    editing_guide: list[EditingStep] = Field(description="સેકન્ડ-બાય-સેકન્ડ વિડિયો એડિટિંગ ગાઈડ (4 થી 6 સ્ટેપ્સ)")
    recommended_sounds: list[MediaAsset] = Field(description="આ સ્ક્રિપ્ટ માટે 4 બેસ્ટ Sound Effects (SFX)")
    recommended_memes: list[MediaAsset] = Field(description="આ સ્ક્રિપ્ટ માટે 3 બેસ્ટ Video Memes")
    thumbnail_text: str = Field(description="થમ્બનેલ પર લખવા માટે 3-5 શબ્દોનું ટેક્સ્ટ")
    thumbnail_concept: str = Field(description="થમ્બનેલ ડિઝાઇન કેવી હોવી જોઈએ તેની સમજૂતી")
    ai_image_prompt: str = Field(description="AI Image Generator માટેનો અંગ્રેજી Prompt")
    captions: list[str] = Field(description="3 આકર્ષક કૅપ્શન (Emojis સાથે)")
    hashtags: list[str] = Field(description="15 ટ્રેન્ડિંગ હેશટેગ્સ (# સાથે)")
    upload_strategy: UploadStrategy = Field(description="વિડિયો અપલોડ કરવાનો બેસ્ટ ટાઈમ અને ચેકલિસ્ટ")

@app.route("/", methods=["GET", "POST"])
def index():
    result_data = None
    result_dict = None
    error_message = None
    form_data = {}

    if request.method == "POST":
        topic = request.form.get("topic")
        platform = request.form.get("platform")
        duration = request.form.get("duration")
        language = request.form.get("language")
        tone = request.form.get("tone")
        characters = request.form.get("characters")
        remix_instruction = request.form.get("remix_instruction", "").strip()

        form_data = {
            "topic": topic,
            "platform": platform,
            "duration": duration,
            "language": language,
            "tone": tone,
            "characters": characters
        }

        if topic:
            extra_rule = f"\n- ખાસ સૂચના (Remix): {remix_instruction}" if remix_instruction else ""
            prompt = f"""
            તમે એક પ્રોફેશનલ સોશિયલ મીડિયા કન્ટેન્ટ ક્રિએટર, વિડિયો એડિટર અને મીમ એક્સપર્ટ છો.
            નીચેની વિગતો મુજબ સંપૂર્ણ કન્ટેન્ટ અને એડિટિંગ કિટ તૈયાર કરો:

            - પ્લેટફોર્મ: {platform}
            - વિડિયોની લંબાઈ: {duration}
            - વિડિયોનો ટોપિક: {topic}
            - ભાષા: {language} (નોંધ: ai_image_prompt અને search_keyword હંમેશા અંગ્રેજીમાં જ લખવા, બાકીનું બધું પસંદ કરેલી ભાષામાં લખવું)
            - અંદાજ (Tone): {tone}
            - પાત્રો: {characters}{extra_rule}
            """

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=MegaCreatorKit,
                    ),
                )
                result_data = MegaCreatorKit.model_validate_json(response.text)
                result_dict = result_data.model_dump()
            except Exception as e:
                error_message = f"કંઈક ભૂલ આવી છે: {str(e)}"
        else:
            error_message = "કૃપા કરીને વિડિયોનો ટોપિક લખો."

    return render_template(
        "index.html",
        data=result_data,
        data_json=result_dict,
        error=error_message,
        form_data=form_data
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
