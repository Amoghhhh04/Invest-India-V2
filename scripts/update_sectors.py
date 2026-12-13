import datetime
import json
import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field


class SectorScores(BaseModel):
    cagr: float = Field(description="1.0 to 10.0 score for Growth / CAGR")
    five_yr: float = Field(description="1.0 to 10.0 score for 5-Year Performance")
    market_size: float = Field(description="1.0 to 10.0 score for Addressable Market Size")
    govt_support: float = Field(description="1.0 to 10.0 score for Policy & Govt Support")
    funding_ease: float = Field(description="1.0 to 10.0 score for Capital & Funding Ease")
    overall: float = Field(description="Weighted overall score from 1.0 to 10.0")


class SectorEntry(BaseModel):
    slug: str
    name: str
    category: str
    tagline: str
    summary: str
    investor_thesis: str
    builder_opportunity: str
    scores: SectorScores
    rationale: str
    schemes: list[str]
    funding_channels: list[str]


class IndiaSectorAtlas(BaseModel):
    sectors: list[SectorEntry]


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable")

    with open("data.json", "r", encoding="utf-8") as f:
        current_data = json.load(f)

    sector_list = [
        {"slug": s["slug"], "name": s["name"], "category": s["category"]}
        for s in current_data.get("sectors", [])
    ]

    today = datetime.date.today().isoformat()
    model_id = "gemini-3.8-flash"

    prompt = f"""
    Today's date is {today}. Update the Indian economy sector attractiveness ratings for ALL {len(sector_list)} sectors listed below:
    {json.dumps(sector_list, indent=2)}

    Rules:
    1. Keep the exact slugs, names, and categories ("Primary Sector", "Secondary Sector", "Tertiary Sector").
    2. Rate every sector realistically on a 1.0 to 10.0 scale across cagr, five_yr, market_size, govt_support, funding_ease, and overall.
    3. Differentiate strictly across the full Indian economy—do NOT inflate every sector above 7. High-growth policy priorities (e.g., Semiconductors/ESDM, Defense/Aerospace, Renewables/Storage) belong in 7.8–9.0; solid/mixed sectors belong in 5.8–7.7; structurally constrained or low-margin sectors (e.g., Legacy Coal Equipment, Mining, Agriculture, Utilities) belong in 3.0–5.5.
    4. Provide crisp, concrete Indian schemes, policy levers, and funding channels for each sector.
    """

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_id,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=IndiaSectorAtlas,
            temperature=0.3,
        ),
    )

    parsed = IndiaSectorAtlas.model_validate_json(response.text)
    output = {
        "last_updated": today,
        "model": model_id,
        "sectors": [s.model_dump() for s in parsed.sectors],
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Updated {len(output['sectors'])} sectors on {today}")


if __name__ == "__main__":
    main()
